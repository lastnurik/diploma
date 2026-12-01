import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from threading import RLock
from uuid import uuid4

from .contracts import SPEC_VERSION
from .problems import ApiProblem, problem
from .validation import VerifiedGame

MAX_ACTIVE_JOBS = 32

_SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
    job_id TEXT PRIMARY KEY,
    story_id TEXT NOT NULL,
    version INTEGER NOT NULL CHECK (version BETWEEN 1 AND 2147483647),
    spec_version TEXT NOT NULL,
    idempotency_key TEXT UNIQUE,
    story TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('QUEUED', 'PROCESSING', 'READY', 'FAILED', 'UNVERIFIED')),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    failure TEXT,
    artifact_id TEXT UNIQUE,
    sha256 TEXT,
    source TEXT,
    spec BLOB,
    UNIQUE (story_id, version),
    CHECK ((status = 'READY' AND artifact_id IS NOT NULL AND sha256 IS NOT NULL
        AND source IS NOT NULL AND spec IS NOT NULL)
        OR (status <> 'READY' AND artifact_id IS NULL AND sha256 IS NULL AND source IS NULL AND spec IS NULL)),
    CHECK ((status IN ('FAILED', 'UNVERIFIED') AND failure IS NOT NULL)
        OR (status NOT IN ('FAILED', 'UNVERIFIED') AND failure IS NULL))
)
"""

_JOB_COLUMNS = "job_id, story_id, version, spec_version, story, status, created_at, updated_at, failure, artifact_id, sha256, source"


def _now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class Job:
    job_id: str
    story_id: str
    version: int
    spec_version: str
    story: str
    status: str
    created_at: str
    updated_at: str
    failure: str | None = None
    artifact_id: str | None = None
    sha256: str | None = None
    source: str | None = None

    def view(self) -> dict:
        payload = {
            "jobId": self.job_id,
            "storyId": self.story_id,
            "version": self.version,
            "specVersion": self.spec_version,
            "status": self.status.lower(),
            "createdAt": self.created_at,
            "updatedAt": self.updated_at,
        }
        if self.failure:
            payload["error"] = problem(self.failure)
        if self.artifact_id:
            payload["artifact"] = {
                "artifactId": self.artifact_id,
                "sha256": self.sha256,
                "source": self.source,
                "gameUrl": f"/api/v1/artifacts/{self.artifact_id}/game",
            }
        return payload


class JobStore:
    def __init__(self, database: Path):
        database = database.expanduser().resolve()
        database.parent.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()
        self._db = sqlite3.connect(database, timeout=0.25, isolation_level=None, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        try:
            # One backend process owns this local workspace and its recovery on startup.
            self._db.execute("PRAGMA locking_mode=EXCLUSIVE").close()
            # Installation/upgrade and recovery are atomic. The same exclusive lock prevents
            # a second instance from treating this process's work as interrupted.
            self._db.execute("BEGIN EXCLUSIVE").close()
            self._db.execute(_SCHEMA).close()
            columns = self._db.execute("PRAGMA table_info(jobs)").fetchall()
            if not any(column["name"] == "spec_version" for column in columns):
                # Preserve workspaces created before this column was introduced.
                self._db.execute("ALTER TABLE jobs ADD COLUMN spec_version TEXT NOT NULL DEFAULT '0.1.0'").close()
            self._db.execute("CREATE INDEX IF NOT EXISTS jobs_queue ON jobs(status)").close()
            self._db.execute(
                "UPDATE jobs SET status = 'FAILED', failure = 'JOB_INTERRUPTED', updated_at = ? WHERE status = 'PROCESSING'",
                (_now(),),
            ).close()
            self._db.commit()
        except BaseException:
            self._db.close()
            raise

    def close(self) -> None:
        with self._lock:
            self._db.close()

    def enqueue(self, story: str, story_id: str | None, key: str | None, *, enabled: bool) -> tuple[Job, bool]:
        with self._lock:
            existing = self._find_by("idempotency_key", key) if key else None
            if existing:
                expected_story_id = None if existing.version == 1 else existing.story_id
                if story_id != expected_story_id or story != existing.story:
                    raise ApiProblem(409, "IDEMPOTENCY_CONFLICT", "This idempotency key belongs to a different submission.")
                return existing, True
            if not enabled:
                raise ApiProblem(503, "GENERATION_DISABLED", "Generation is disabled.")
            if self._db.execute("SELECT count(*) FROM jobs WHERE status IN ('QUEUED', 'PROCESSING')").fetchone()[0] >= MAX_ACTIVE_JOBS:
                raise ApiProblem(429, "QUEUE_FULL", "The generation queue is full. Try again later.")

            version = self._next_version(story_id) if story_id is not None else 1
            story_id = story_id or str(uuid4())
            job_id = str(uuid4())
            now = _now()
            self._db.execute(
                """INSERT INTO jobs (job_id, story_id, version, spec_version, idempotency_key, story,
                                     status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, 'QUEUED', ?, ?)""",
                (job_id, story_id, version, SPEC_VERSION, key, story, now, now),
            ).close()
            return Job(job_id, story_id, version, SPEC_VERSION, story, "QUEUED", now, now), False

    def _next_version(self, story_id: str) -> int:
        latest = self._db.execute("SELECT max(version) FROM jobs WHERE story_id = ?", (story_id,)).fetchone()[0]
        if latest is None:
            raise ApiProblem(404, "NOT_FOUND", "Story not found.")
        if latest == 2_147_483_647:
            raise ApiProblem(409, "VERSION_LIMIT", "This story cannot have another version.")
        return latest + 1

    def find(self, job_id: str) -> Job | None:
        with self._lock:
            return self._find_by("job_id", job_id)

    def _find_by(self, column: str, value: str) -> Job | None:
        row = self._db.execute(f"SELECT {_JOB_COLUMNS} FROM jobs WHERE {column} = ?", (value,)).fetchone()
        return self._job(row) if row else None

    @staticmethod
    def _job(row: sqlite3.Row) -> Job:
        values = dict(row)
        if values["source"] in {"DEMO_FIXTURE", "WORKER"}:
            # Local workspaces from the prior implementation stored the source as an enum name.
            values["source"] = values["source"].lower().replace("_", "-")
        return Job(**values)

    def claim_next(self) -> Job | None:
        with self._lock:
            row = self._db.execute(
                "SELECT job_id FROM jobs WHERE status = 'QUEUED' ORDER BY rowid LIMIT 1",
            ).fetchone()
            if row is None:
                return None
            job_id = row["job_id"]
            self._db.execute(
                "UPDATE jobs SET status = 'PROCESSING', updated_at = ? WHERE job_id = ? AND status = 'QUEUED'",
                (_now(), job_id),
            ).close()
            return self._find_by("job_id", job_id)

    def publish(self, job_id: str, game: VerifiedGame, source: str) -> bool:
        with self._lock:
            cursor = self._db.execute(
                """UPDATE jobs SET status = 'READY', updated_at = ?, artifact_id = ?, sha256 = ?, source = ?, spec = ?
                   WHERE job_id = ? AND status = 'PROCESSING'""",
                (_now(), str(uuid4()), game.sha256, source, game.content, job_id),
            )
            return cursor.rowcount == 1

    def fail(self, job_id: str, code: str) -> bool:
        with self._lock:
            status = "UNVERIFIED" if code == "ENDING_UNVERIFIED" else "FAILED"
            cursor = self._db.execute(
                """UPDATE jobs SET status = ?, updated_at = ?, failure = ? WHERE job_id = ? AND status = 'PROCESSING'""",
                (status, _now(), code, job_id),
            )
            return cursor.rowcount == 1

    def artifact(self, artifact_id: str) -> tuple[str, bytes] | None:
        with self._lock:
            row = self._db.execute(
                "SELECT sha256, spec FROM jobs WHERE artifact_id = ? AND status = 'READY'", (artifact_id,),
            ).fetchone()
        if row is None:
            return None
        if sha256(row["spec"]).hexdigest() != row["sha256"]:
            raise sqlite3.DatabaseError("Stored artifact integrity check failed")
        return row["sha256"], row["spec"]

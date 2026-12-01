import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit


@dataclass(frozen=True)
class Settings:
    database: Path = Path("backend/.gamegen/workspace.sqlite")
    worker_mode: str = "disabled"
    worker_url: str = ""
    worker_token: str = field(default="", repr=False)
    worker_timeout_seconds: float = 60
    search_limit: int = 131_072
    poll_seconds: float = 0.2

    def __post_init__(self) -> None:
        if self.worker_mode not in {"disabled", "stub", "http"}:
            raise ValueError("GAMEGEN_WORKER_MODE must be disabled, stub or http.")
        if not 0 < self.worker_timeout_seconds <= 180:
            raise ValueError("GAMEGEN_WORKER_TIMEOUT_SECONDS must be greater than 0 and at most 180.")
        if not 1 <= self.search_limit <= 131_072:
            raise ValueError("GAMEGEN_SEARCH_LIMIT must be between 1 and 131072.")
        if not 0 < self.poll_seconds <= 60:
            raise ValueError("GAMEGEN_POLL_SECONDS must be greater than 0 and at most 60.")
        if self.worker_token and not all(33 <= ord(char) <= 126 for char in self.worker_token):
            raise ValueError("GAMEGEN_WORKER_TOKEN must contain printable non-space ASCII characters.")
        if self.worker_mode == "http":
            self._validate_worker_url()

    def _validate_worker_url(self) -> None:
        try:
            url = urlsplit(self.worker_url)
            port = url.port
        except ValueError:
            raise ValueError("Set an HTTPS worker URL or a loopback HTTP URL.") from None
        loopback = url.hostname in {"127.0.0.1", "localhost", "::1"}
        if (
            not url.hostname or url.username is not None or url.password is not None
            or "?" in self.worker_url or "#" in self.worker_url or port == 0
            or any(ord(char) <= 32 for char in self.worker_url)
            or not (url.scheme == "https" or (loopback and url.scheme == "http"))
        ):
            raise ValueError("Set an HTTPS worker URL or a loopback HTTP URL.")

    @classmethod
    def from_environment(cls) -> "Settings":
        defaults = cls()
        return cls(
            database=Path(os.getenv("GAMEGEN_DATABASE", str(defaults.database))),
            worker_mode=os.getenv("GAMEGEN_WORKER_MODE", defaults.worker_mode).lower(),
            worker_url=os.getenv("GAMEGEN_WORKER_URL", defaults.worker_url),
            worker_token=os.getenv("GAMEGEN_WORKER_TOKEN", defaults.worker_token),
            worker_timeout_seconds=float(os.getenv("GAMEGEN_WORKER_TIMEOUT_SECONDS", str(defaults.worker_timeout_seconds))),
            search_limit=int(os.getenv("GAMEGEN_SEARCH_LIMIT", str(defaults.search_limit))),
            poll_seconds=float(os.getenv("GAMEGEN_POLL_SECONDS", str(defaults.poll_seconds))),
        )

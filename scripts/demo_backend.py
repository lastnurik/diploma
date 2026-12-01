"""Exercise a running GameGen backend and print a JSON trace without story text or secrets."""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from uuid import UUID, uuid4


def request(base_url, path, payload=None, key=None):
    # Artifact links are server-provided. Resolve only the expected same-origin API path.
    if not path.startswith(("/api/v1/", "/openapi/")):
        raise ValueError(f"Unexpected API path {path!r}")
    headers = {"Accept": "application/json"}
    body = None
    if payload is not None:
        headers.update({"Content-Type": "application/json", "Idempotency-Key": key})
        body = json.dumps(payload).encode("utf-8")
    with urlopen(Request(base_url + path, data=body, headers=headers), timeout=5) as response:
        return response.status, response.headers, response.read()


def run(args):
    base_url = args.base_url.rstrip("/")
    url = urlsplit(base_url)
    if url.scheme != "http" or url.hostname not in {"127.0.0.1", "localhost", "::1"} or url.path or url.query or url.fragment or url.username:
        raise ValueError("Use a loopback HTTP origin such as http://127.0.0.1:8080.")
    trace = {"states": []}
    submitted = None
    if args.job_id is None:
        openapi = json.loads(request(base_url, "/openapi/v1.json")[2])
        name = "LighthouseKey" if args.case == "C01" else "MuseumClue"
        payload = openapi["paths"]["/api/v1/stories"]["post"]["requestBody"]["content"]["application/json"]["examples"][name]["value"]
        code, headers, body = request(base_url, "/api/v1/stories", payload, str(uuid4()))
        submitted = json.loads(body)
        job_id = UUID(submitted["jobId"])
        path = f"/api/v1/jobs/{job_id}"
        if code != 202 or headers["Location"] != path or submitted["status"] != "queued":
            raise ValueError("The story submission did not return the expected queued job.")
        trace.update(case=args.case, promptSha256=hashlib.sha256(payload["story"].encode("utf-8")).hexdigest())
        trace["states"].append(submitted["status"])
    else:
        job_id = args.job_id
        path = f"/api/v1/jobs/{job_id}"

    deadline = time.monotonic() + args.wait_seconds
    while time.monotonic() < deadline:
        _, _, body = request(base_url, path)
        job = json.loads(body)
        if job["jobId"] != str(job_id):
            raise ValueError("The status response belongs to a different job.")
        if submitted and any(job[field] != submitted[field] for field in ("storyId", "version", "specVersion")):
            raise ValueError("The status response belongs to a different story or spec version.")
        status = job["status"]
        if not trace["states"] or trace["states"][-1] != status:
            trace["states"].append(status)
        if status in {"ready", "failed", "unverified"}:
            break
        time.sleep(0.2)
    else:
        raise ValueError("Waiting for the generation job timed out.")

    trace["job"] = job
    if args.expect_error:
        if job["status"] not in {"failed", "unverified"} or job.get("error", {}).get("code") != args.expect_error or "artifact" in job:
            raise ValueError(f"Expected {args.expect_error} without an artifact, got {job!r}.")
        try:
            request(base_url, f"/api/v1/artifacts/{job['jobId']}/game")
        except HTTPError as error:
            if error.code != 404:
                raise
        else:
            raise ValueError("An artifact URL unexpectedly resolved for a failed job.")
        trace["artifactDownload"] = "unavailable"
        return trace

    if job["status"] != "ready":
        raise ValueError(f"Expected ready, got {job.get('status')} with {job.get('error')}.")
    artifact = job["artifact"]
    if args.expect_source and artifact["source"] != args.expect_source:
        raise ValueError(f"Expected artifact source {args.expect_source}, got {artifact['source']}.")
    game_path = f"/api/v1/artifacts/{UUID(artifact['artifactId'])}/game"
    if artifact["gameUrl"] != game_path:
        raise ValueError("The artifact link and id do not agree.")
    if args.browser_game_path is not None:
        if args.browser_game_path != game_path:
            raise ValueError("The browser requested a different artifact from the selected job.")
        trace["providedBrowserGamePath"] = args.browser_game_path
    _, headers, game = request(base_url, game_path)
    digest = hashlib.sha256(game).hexdigest()
    if digest != artifact["sha256"] or headers["ETag"] != f'"{digest}"':
        raise ValueError("The downloaded game bytes do not match the recorded artifact hash.")
    if json.loads(game)["schemaVersion"] != job["specVersion"]:
        raise ValueError("The downloaded game has a different Game Spec version.")
    if args.artifact:
        with args.artifact.open("xb") as target:
            target.write(game)
    trace["artifactDownload"] = {"bytes": len(game), "sha256": digest}
    return trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cases = parser.add_mutually_exclusive_group(required=True)
    cases.add_argument("--case", choices=("C01", "C02"))
    cases.add_argument("--job-id", type=UUID, help="Check a job submitted from the browser.")
    expected = parser.add_mutually_exclusive_group()
    expected.add_argument("--expect-source", choices=("demo-fixture", "worker"))
    expected.add_argument("--expect-error")
    parser.add_argument("--base-url", default="http://127.0.0.1:8080")
    parser.add_argument("--wait-seconds", type=int, default=185)
    parser.add_argument("--artifact", type=Path, help="Save verified bytes to a new file.")
    parser.add_argument("--browser-game-path", help="Check the artifact path observed in the browser Network panel.")
    try:
        args = parser.parse_args()
        if args.wait_seconds < 1:
            parser.error("--wait-seconds must be positive")
        if args.expect_error and args.artifact:
            parser.error("--artifact requires a successful job")
        if args.browser_game_path is not None and (args.job_id is None or args.expect_error):
            parser.error("--browser-game-path requires --job-id and a successful job")
        print(json.dumps(run(args), indent=2))
    except (ValueError, KeyError, OSError, URLError) as error:
        sys.exit(f"Demo check failed: {error}")


if __name__ == "__main__":
    main()

---
type: module
summary: "Configuration connects execution mode, queue timing and validation budgets; open for deployment or operational behavior changes."
source:
  - "backend/gamegen_backend/config.py: Settings, Settings.from_environment, Settings._validate_worker_url"
  - "backend/gamegen_backend/api.py: create_app.lifespan"
  - "backend/gamegen_backend/worker.py: WorkerGateway._call, JobRunner.run"
  - "contracts/ai-worker/README.md: AI Worker HTTP Contract v1"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Configuration

Settings choose which work can enter the backend and which time/resource bounds apply. These cross-module defaults matter (`config.py: Settings, Settings.from_environment`):

| Setting | Default | Cross-module effect |
| --- | --- | --- |
| `GAMEGEN_WORKER_MODE` | `disabled` | No runner and no new submissions; accepted replays still work. |
| `GAMEGEN_DATABASE` | `backend/.gamegen/workspace.sqlite` | Selects the exclusive durable workspace; relative paths depend on launch directory. |
| `GAMEGEN_WORKER_TIMEOUT_SECONDS` | 60 seconds | Full HTTP-call deadline; does not bound platform validation or prove remote cancellation. |
| `GAMEGEN_SEARCH_LIMIT` | 131,072 examined states | Bounds platform reachability and can produce unverified. |
| `GAMEGEN_POLL_SECONDS` | 0.2 seconds | Idle/queue-error delay, not frontend polling or generation backoff. |

## Gotchas

HTTP mode validates its endpoint at startup; plain HTTP is accepted only for recognized loopback hosts, with HTTPS required elsewhere. Optional worker authentication is server-side; provider credentials belong in the separate generation service (verified for endpoint/token handling: `config.py: Settings._validate_worker_url`, `worker.py: WorkerGateway._call`; credential placement proposed: `contracts/ai-worker/README.md: AI Worker HTTP Contract v1`).

Invalid settings stop initialization rather than creating failed jobs (`config.py: Settings.__post_init__, Settings.from_environment`; `api.py: create_app.lifespan`). Inspect the live validation code for allowed ranges instead of copying them here.

There is no retry-limit setting or persisted attempt count. The MVP's platform retry bound is zero ([[Decisions#MVP decisions (2026-12-08)]]); a post-MVP limit needs [[Job Store]] migration and the [[Job Runner]] retry design. [[Architecture]] explains why launch location and process count affect recovery.

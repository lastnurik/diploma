# Server Platform and Generation Job Execution

**Decision status:** The first local increment uses [FastAPI, SQLite and a separate HTTP worker](../../backend/README.md). The platform must store stories and versions, expose an API to the browser, start generation without holding an HTTP request open, report progress and errors, and publish only validated game artifacts. The October 2026 comparison below considers deployment alternatives for the wider platform.

## Decision criteria

1. **Project API and data:** typed request/response handling, PostgreSQL persistence of project/version/generation records, and integration testing.
2. **Long-running jobs:** a durable handoff to a worker, explicit queued/running/succeeded/failed states, bounded retries and timeouts, and a way to recover from worker failure.
3. **Module boundary:** stable message or HTTP contract between the platform and the Python AI generation component; jobs should be idempotent for the same generation ID.
4. **Delivery and safety:** store validated artifacts separately from untrusted input; the API should serve only published versions through controlled routes.
5. **Team and delivery effort:** fit with the agreed Python stack and clear ownership between Aldiyar’s platform module and Nurgeldi’s AI worker, plus the number of services the team must run and document by later implementation milestones.

## Alternatives

| Alternative | API and AI integration | Jobs, status and failures | Team fit and deployment tradeoff |
| --- | --- | --- | --- |
| **A. Spring Boot API + PostgreSQL + RabbitMQ; Python AI worker** | Java owns projects, versions, API, publication and authoritative status; Python consumes a versioned generation request and publishes a result event for the platform to validate and record. Spring Boot has documented RabbitMQ/AMQP support through its starter.[1] | RabbitMQ acknowledgements support redelivery, which means a worker may see a request more than once; use generation ID and idempotent writes.[2] Configure a small retry budget, dead-letter routing, timeout supervision and a terminal failure state. Spring’s listener retries are disabled by default, and exhausted messages may be dropped unless a dead-letter exchange/recoverer is configured.[1] | Clear service separation, but it conflicts with the agreed single-language Python stack. It also requires API, Python worker, PostgreSQL and RabbitMQ in Compose; cross-language messages, publisher failure and duplicate processing need explicit integration tests. |
| **B. FastAPI + PostgreSQL + Celery workers with Redis** | Python API and AI worker can share validation tooling while remaining separate processes. This shortens language integration but risks blurring platform versus generation ownership unless modules and contracts stay explicit. | Celery supports retries, result states/backends and separate workers.[3] Keep project-visible state in PostgreSQL, because broker/result state is not a substitute for the versioned project record. Configure retry limits, worker timeouts and idempotent publication. FastAPI’s own documentation recommends a larger queue such as Celery for heavy work rather than its in-process `BackgroundTasks` feature.[4] | Matches the agreed Python stack and minimizes language transitions. Redis, API, worker and DB would still require deployment and monitoring beyond the local SQLite increment. |
| **C. Go/Gin API + PostgreSQL + Asynq workers with Redis; Python AI service** | A Go API stores the platform records and calls a Python AI service from jobs using a versioned HTTP contract. Gin provides Go HTTP routing/binding; the Python boundary remains explicit.[5] | Asynq provides Redis-backed task queues, retries, deadlines/timeouts and observable pending/active/retry/archived states.[6] Its default retry count is high for costly model calls, so configure a much lower limit and record canonical progress in PostgreSQL. Idempotency and recovery still need application logic. | Compact Go services, but the platform owner would take on a third technology while the frontend owner’s Go experience does not transfer automatically to this role. The extra Go-to-Python service integration gives no demonstrated benefit for the first version. |

## Recommendation and implementation conditions

The local increment uses FastAPI and keeps a versioned HTTP boundary with the generation worker. The first API stores the queue and artifacts in SQLite. Use the deployment criteria above to revisit the database and job transport when wider-platform requirements enter scope.

The local increment publishes an [OpenAPI story contract](../../contracts/story-api/v1.openapi.json) and a [worker HTTP contract](../../contracts/ai-worker/README.md). The browser receives a job ID immediately and polls the status endpoint. The platform binds worker results to the job and version, and publishes only validated artifacts. Preserve these guarantees if the project adopts a database or message broker for wider deployment.

**Risks to verify in the integration spike:** (1) a job is not lost if database creation succeeds but queue publication fails; use an outbox or another tested reconciliation mechanism if needed, (2) a worker killed mid-job leads to a bounded redelivery without duplicate publication, (3) exhausted retries create a visible failed state and traceable error, and (4) one Docker Compose command starts API, broker, database and Python worker. Record actual timings and behavior later; none have yet been measured.

## Primary technical references

1. Spring Boot, [AMQP reference](https://docs.spring.io/spring-boot/reference/messaging/amqp.html), accessed 22 October 2026. Documents RabbitMQ starter/listeners, retry defaults and dead-letter behavior.
2. RabbitMQ, [Reliability Guide](https://www.rabbitmq.com/docs/reliability), accessed 22 October 2026. Documents acknowledgements, redelivery and at-least-once handling.
3. Celery, [Tasks](https://docs.celeryq.dev/en/stable/userguide/tasks.html) and [Configuration and Defaults](https://docs.celeryq.dev/en/stable/userguide/configuration.html), accessed 22 October 2026. Documents task state, retries, idempotency and result behavior.
4. FastAPI, [Background Tasks caveat](https://fastapi.tiangolo.com/tutorial/background-tasks/#caveat), accessed 22 October 2026. Recommends queue/worker tooling for heavier computations.
5. Gin, [official documentation](https://gin-gonic.com/en/docs/), accessed 22 October 2026.
6. Asynq, [Getting Started](https://github.com/hibiken/asynq/wiki/Getting-Started), [Task Retry](https://github.com/hibiken/asynq/wiki/Task-Retry) and [Task Timeout and Cancelation](https://github.com/hibiken/asynq/wiki/Task-Timeout-and-Cancelation), accessed 22 October 2026.

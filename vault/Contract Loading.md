---
type: module
summary: "Contract loading connects repository schemas, installed packages and strict JSON; open for packaging, parser or version changes."
source:
  - "backend/gamegen_backend/contracts.py: contract_bytes, contract_schema, strict_json, _integer, SPEC_VERSION"
  - "pyproject.toml: tool.hatch.build.targets.wheel.force-include, tool.hatch.build.targets.sdist"
  - "backend/gamegen_backend/api.py: create_app"
  - "backend/gamegen_backend/worker.py: _CONTRACT_VERSION"
  - "backend/gamegen_backend/store.py: JobStore.__init__"
  - "contracts/story-api/v1.openapi.json: /components/schemas/Job"
  - "contracts/ai-worker/v1.request.schema.json: /properties/specVersion"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.__init__"
  - "contracts/ai-worker/v1.result.schema.json: /properties/specVersion"
  - "contracts/story-api/v1.openapi.json: /paths/~1api~1v1~1artifacts~1{artifactId}~1game/get/responses/200"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Contract Loading

The same canonical contracts supply backend parsing, worker validation, Swagger examples and development fixtures. The loader prefers packaged resources and falls back to repository contracts for editable use. Wheel inclusion is therefore part of application behavior, not just distribution housekeeping (`contracts.py: contract_bytes, contract_schema`; `pyproject.toml: tool.hatch.build.targets.wheel.force-include`). [[Story API]] and [[Worker Gateway]] consume those boundaries.

## Gotchas

- Updating a repository schema alone does not demonstrate installed-package behavior; confirm its packaged copy and API documentation still agree (`contracts.py: contract_bytes`; `api.py: create_app`). [[Backend Tests]] identifies canonical-contract checks.
- Strict JSON rejects duplicate keys, nonfinite/overlong numbers, invalid UTF-8 strings and excessive nesting. Schema validation alone does not reproduce this accepted-input boundary (`contracts.py: strict_json`).
- Decimal parsing and the custom integer checker preserve exact numeric meaning. A tiny fraction must not become an accepted cell coordinate through float rounding (`contracts.py: strict_json, _integer`). [[Game Validation]] depends on that guarantee.
- Game version lives in constants, schema references and API schema-serving routes as well as persisted jobs. Worker protocol version is separate (`contracts.py: SPEC_VERSION, GAME_SPEC`; `api.py: create_app.read_game_schema`; `worker.py: _CONTRACT_VERSION`). [[Game Spec]] and [[Generation Job]] explain which identities must stay distinct.
- A version upgrade also affects the artifact response `$ref` in OpenAPI, both strict worker schemas, all envelope/examples and calibration resources. Stub mode loads `LIGHTHOUSE` bytes without converting their embedded version; the validator is constructed from `GAME_SPEC`, and the runner accepts only `SPEC_VERSION`. A constant-only bump cannot provide old/new dispatch (`api.py: create_app`; `contracts.py: GAME_SPEC, LIGHTHOUSE, SPEC_VERSION`; `worker.py: WorkerGateway.generate, JobRunner._generate`; `validation.py: ArtifactValidator.__init__`; `v1.openapi.json: /paths/~1api~1v1~1artifacts~1{artifactId}~1game/get/responses/200`; `v1.result.schema.json: /properties/specVersion`).
- The legacy `spec_version` migration default describes historical rows. Raising the current supported version must not relabel those rows; public job schema constants and worker schemas also need an explicit compatibility decision (`store.py: JobStore.__init__`; `v1.openapi.json: /components/schemas/Job`; `v1.request.schema.json: /properties/specVersion`). The MVP keeps one version; later versions must not rewrite or revalidate stored artifacts, and unsupported ones fail visibly ([[Decisions#MVP decisions (2026-12-08)]]).

Parsing controls encoding and numeric meaning; schema checks constrain shape; [[Game Spec]] and [[Game Validation]] own semantic relationships and gameplay. None substitutes for another (`contracts.py: strict_json, SchemaValidator`; `validation.py: ArtifactValidator.verify`).

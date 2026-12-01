# AI Worker HTTP Contract v1

The platform posts one generation job over HTTP to the worker URL configured for the workspace. The queue owns the job lifetime. Both endpoints exchange UTF-8 `application/json` with unique object keys. The HTTP request can include a server-side bearer token configured for the worker deployment. It contains the original story and opaque job identifiers. The worker should forward only the story and generation instructions to its model provider.

- [Request schema](v1.request.schema.json) and [C02 request example](examples/c02.request.json).
- [Result schema](v1.result.schema.json), [C01 candidate](examples/c01.candidate.json), [C02 failure](examples/c02.failed.json), and [C02 unverified](examples/c02.unverified.json) examples. These payloads describe the interface and are examples for implementation and tests.

Reply with HTTP `200` and the result envelope for any handled generation outcome. Echo `contractVersion`, `jobId`, `storyId`, `version`, and `specVersion` exactly. The platform checks the envelope against the original request. The worker receives no database access or publication credentials.

- `candidate` includes `specJson` and `sha256`. Put one [Game Spec v0.1.0](../game-spec/README.md) JSON document in the `specJson` string. Compute SHA-256 over that string encoded as UTF-8, including its whitespace. Return the hash as 64 lowercase hexadecimal characters. The backend verifies and publishes these exact bytes. The Game Spec limit is 65,536 bytes, and the HTTP result envelope limit is 400,000 bytes.
- `failed` includes one permitted `errorCode`, for example `GENERATION_FAILED`, `UNSUPPORTED_STORY` or `UNSAFE_CONTENT`. The API maps that code to its own public message. Omit provider messages, credentials, game data and hashes from failures.
- `unverified` includes `errorCode: ENDING_UNVERIFIED` with no candidate fields. Use this for search-limit exhaustion. The API will withhold Play.

Before responding with a candidate, the generation owner checks the story mapping, supported mechanics, safe content and the worker validation results. The platform independently checks the Game Spec schema, supported gameplay references and rules, winning-ending reachability, and byte hash before publication. The trusted runtime displays generated strings as text.

Return promptly within the configured backend timeout, 60 seconds by default. A timed-out HTTP request terminates the platform job. Use the job ID for any worker-side deduplication, and use a new job and version for a deliberately retried generation. HTTP transport failures, malformed payloads and mismatched results do not create playable artifacts.

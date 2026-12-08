---
type: module
summary: "Game Validation gates publication with schema, rule and bounded reachability checks; open for mechanics, proof limits or unverified outcomes."
source:
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify, ArtifactValidator._check_reachability, VerifiedGame"
  - "backend/gamegen_backend/worker.py: JobRunner._generate, WorkerGateway.generate"
  - "backend/gamegen_backend/config.py: Settings.search_limit"
  - "contracts/game-spec/README.md: Coordinates, state and rules"
  - "backend/gamegen_backend/store.py: JobStore.fail"
  - "backend/gamegen_backend/contracts.py: strict_json, _integer"
  - "backend/tests/test_backend.py: test_validation_of_schema_references_rules_and_lose_precedence, test_validation_keeps_exact_bytes_and_strict_json_without_rounding_coordinates, test_platform_search_exhaustion_and_disconnected_worker_are_fail_closed"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Game Validation

The platform checks candidate bytes independently of the worker and returns those same bytes plus their digest for publication. It checks structure, references, collection rules and existence of a winning path containing a state-changing action. [[Job Runner]] applies this gate to both fixture and HTTP candidates (`validation.py: ArtifactValidator.verify, ArtifactValidator._check_reachability`; `worker.py: JobRunner._generate`).

The proof is existential in the implemented finite model. It does not show every choice remains completable, preserve a winning trace, check the source narrative, moderate text or run browser controls (`validation.py: ArtifactValidator._check_reachability`). [[Evaluation]] separates those missing forms of evidence; [[Game Spec]] owns the rule agreement.

## Gotchas

- Search states include position, flag bits and whether a state-changing action occurred. The extra boolean doubles the coarse cell/flag upper bound; do not copy the older contract prose's bound as the implemented state count (`validation.py: ArtifactValidator._check_reachability`).
- A no-op action creates no search transition. Losing states stop expanding and loss takes precedence over win. Runtime changes that give no-ops or terminal states new behavior must revisit the proof (`validation.py: ArtifactValidator._check_reachability`).
- `ENDING_UNREACHABLE` means the explored graph exhausted without a qualifying win. `ENDING_UNVERIFIED` means the examined-state budget stopped the check; it is not evidence of impossibility (`validation.py: ArtifactValidator._check_reachability`).
- `ENDING_UNVERIFIED` can also arrive from the worker with no candidate. [[Generation Job]] stores the same terminal outcome for both origins (`worker.py: WorkerGateway.generate`, `store.py: JobStore.fail`).
- The search budget is not a whole-job wall-clock deadline. [[Configuration]] connects that budget to HTTP timing without treating them as equivalent (`config.py: Settings`; `worker.py: WorkerGateway._call`).
- [[Contract Loading]] rejects ambiguous JSON before schema validation and preserves exact numeric values. Replacing its parser can change accepted coordinates (`contracts.py: strict_json, _integer`).

[[Backend Tests]] identifies mutation and fail-closed checks. The MVP will return the winning action sequence as evaluation data so the browser can replay it; not yet implemented ([[Decisions#MVP decisions (2026-12-08)]]).

## Status evidence

The finite-model validator is implemented and exercised by semantic mutations, loss precedence, exact-number/byte checks and search exhaustion (`test_backend.py: test_validation_of_schema_references_rules_and_lose_precedence, test_validation_keeps_exact_bytes_and_strict_json_without_rounding_coordinates, test_platform_search_exhaustion_and_disconnected_worker_are_fail_closed`). This supports the built gate in [[Index#Status]], with the proof limits above.

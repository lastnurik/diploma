---
type: concept
summary: "Backend verification map; open to choose checks for lifecycle, protocol, migrations, artifacts or game-rule changes."
source:
  - "backend/tests/test_backend.py: worker_server, check_artifact, test_negative_http_worker_results_never_publish, test_store_reopens_a_workspace_from_before_the_stack_change"
  - "tests/test_game_spec.py: GameSpecTest"
  - "scripts/demo_backend.py: run"
  - "pyproject.toml: tool.pytest.ini_options"
  - "requirements-dev.txt: jsonschema"
  - "pyproject.toml: project.dependencies, project.requires-python"
  - "contracts/game-spec/README.md: Try the example and verify the contract"
status: verified
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Backend Tests

The test source exercises local HTTP behavior and store/validator invariants. Coverage in source is not a claim that tests passed on the current environment (`test_backend.py: serve, worker_server`; `test_game_spec.py: GameSpecTest`).

## Choose by change hazard

- [[Story API]] and [[Idempotency]] — invalid inputs, canonical contracts, concurrent replay, disabled mode and versioned submissions (`test_backend.py: test_invalid_input_creates_no_job_and_does_not_claim_idempotency, test_store_deduplicates_concurrent_submissions_and_limits_active_jobs`).
- [[Worker Gateway]] and [[Error Handling]] — negative envelopes, identity/hash mismatch, transport failures and both unverified origins (`test_backend.py: test_negative_http_worker_results_never_publish, test_platform_search_exhaustion_and_disconnected_worker_are_fail_closed`).
- [[Job Store]] and [[Generation Job]] — competing owners, restart recovery, duplicate publication and legacy schema/source loading (`test_backend.py: test_store_recovers_processing_and_rejects_duplicate_publication_and_competing_backend, test_store_reopens_a_workspace_from_before_the_stack_change`).
- [[Game Validation]] and [[Artifact]] — semantic mutation, loss precedence, exact bytes and numeric parsing (`test_backend.py: test_validation_of_schema_references_rules_and_lose_precedence, test_validation_keeps_exact_bytes_and_strict_json_without_rounding_coordinates`).

The standalone fixture walkthrough implements test-local actions; it is not the browser interpreter (`test_game_spec.py: GameSpecTest.test_lighthouse_walkthrough`). The HTTP worker here is a test server, not a model (`test_backend.py: worker_server`). [[Evaluation]] records the separate integrated evidence still required.

The demo script can verify bytes, selected-job identity and an externally supplied browser artifact path, but it does not control or observe browser gameplay (`demo_backend.py: run`). [[Vault Walkthroughs]] records documentation checks separately from runtime tests.

## Environment boundaries

The standalone setup pins `jsonschema==4.25.1`, while the backend package pins `4.26.0` and requires Python ≥3.11 (verified; `requirements-dev.txt: jsonschema`; `pyproject.toml: project.dependencies, project.requires-python`). The contract README's Python ≥3.9 instruction applies only to the narrower standalone suite. Record the environment used; success in one does not establish compatibility in both (`contracts/game-spec/README.md: Try the example and verify the contract`).

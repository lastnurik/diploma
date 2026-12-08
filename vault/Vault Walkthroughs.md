---
type: concept
summary: "Vault maintenance evidence; open to see which change tasks exposed missing hazards and what was repaired."
source:
  - "backend/gamegen_backend/store.py: JobStore.__init__, JobStore.claim_next, _JOB_COLUMNS"
  - "backend/gamegen_backend/worker.py: JobRunner, WorkerGateway"
  - "vault/AGENTS.md: Working with notes"
  - "contracts/story-api/v1.openapi.json: /components/schemas/Job"
  - "backend/gamegen_backend/api.py: create_app"
  - "contracts/game-spec/v0.1.0.schema.json: /properties/simplifications"
  - "tools/create-google-survey.gs: createCreatorSurvey"
  - "diagrams/component.mmd: flowchart LR"
  - "scripts/check_vault.py: check, symbol_exists, main"
  - "backend/gamegen_backend/contracts.py: SPEC_VERSION, GAME_SPEC, LIGHTHOUSE, contract_bytes"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.__init__"
  - "contracts/story-api/v1.openapi.json: /paths, /components/schemas/StoryInput"
  - "contracts/ai-worker/v1.request.schema.json: /properties/specVersion"
  - "contracts/ai-worker/v1.result.schema.json: /properties/specVersion"
  - "pyproject.toml: tool.hatch.build.targets.wheel.force-include, tool.hatch.build.targets.sdist"
  - "backend/tests/test_check_vault.py: VaultCheckerTest"
  - ".githooks/pre-commit: checker"
  - "backend/README.md: Run the local demo"
  - "AGENTS.md: Start every new chat here, Keep project memory reliable"
status: inferred
reviewed: 2026-12-08
revision: b48584db0a02fed930500fe230e3d13dd2eebc52
---

# Vault Walkthroughs

These are notes-first plans compared with source, not delivered features or browser demonstrations. Assessment of task coverage is inferred; cited implementation behavior is verified. [[Index]] routes product work and [[Open Questions]] retains policy/evidence gaps. All current comparisons below used aaf45e40f1e2ef63e9d251637e5bd9883d000ba1 on 2026-12-08.

## Earlier findings retained

The 2026-12-07 batches identified: non-atomic claim/read-back and attempt reservation ([[Job Store]]); historical migration defaults and digest-only old downloads ([[Contract Loading]], [[Artifact]]); absent saved-input reads and artifact-based simplifications ([[Story API]], [[Authoring Interface]]); unpublished survey creation without a response destination ([[Survey Creation]]); and proposed authorization versus ready/digest-only delivery ([[Architecture]]). Those hazards remain in their owning notes. Prior hand-checked counts are superseded by the reproducible checker below.

## Retry limit walkthrough

Notes-only route: [[Generation Job]], [[Story Version]] and [[Idempotency]] distinguish retry/repair/replay/regeneration; [[Job Store]], [[Job Runner]] and [[Configuration]] locate counters, migration, claim/reservation, scheduling and shutdown; [[Worker Gateway]], [[Error Handling]], [[Story API]] and [[Backend Tests]] locate protocol identity, failure eligibility, public shape and checks. Read [[Open Questions]] before choosing policy.

**Round 1 comparison:** `store.py: _SCHEMA, JobStore.enqueue, JobStore.claim_next, JobStore.fail, JobStore.publish`, `worker.py: JobRunner._generate, JobRunner._flush_failure` confirmed the route but exposed an omission: same-job requeue must clear `failure` atomically to satisfy CHECK constraints; failed rows currently occupy no active slot. Repair: Job Store now records failure clearing, guards and admission; Open Questions retains atomic reservation, history and capacity policy. No retry design was selected.

**Round 2:** repeated the notes-only plan with these constraints before rereading the store, runner, config, safe error vocabulary and strict worker/public schemas. The plan covers projection/dataclass/view changes, old-workspace migration, durable counting/recovery, capacity, worker dedup/attempt identity, remote timeout, thread drain, pending failure persistence and exhaustion policy. **No new omission found.**

## Game-spec upgrade walkthrough

Notes-only route: [[Contract Loading]], [[Game Spec]], [[Worker Gateway]], [[Generation Job]] and [[Artifact]] locate constants/resources, three version identities, strict envelopes, saved identity and exact historical bytes; [[Game Validation]], [[Browser Runtime]], [[Story API]], [[Backend Tests]] and [[Open Questions]] locate version dispatch and evidence.

**Round 1 comparison:** `contracts.py: SPEC_VERSION, GAME_SPEC, LIGHTHOUSE, contract_bytes`, `api.py: create_app.read_game_schema`, `worker.py: WorkerGateway.generate, JobRunner._generate`, `validation.py: ArtifactValidator.__init__`, OpenAPI artifact-response `$ref` and both worker `specVersion` pins exposed an incomplete resource checklist. Repair: Contract Loading now names response references, both schemas, fixtures/examples, stub bytes and validator selection alongside packaging. Old migration defaults and digest-only historical reads were already covered. Compatibility policy remains open.

**Round 2:** rebuilt the plan from repaired notes, then compared constants, resource loading, routes, request/result/game schemas and examples, persisted version/default, runner gate, validator selection, historical download and wheel/sdist declarations. The plan preserves old bytes/labels and requires explicit old/new generator/validator/runtime dispatch. **No new omission found.**

## Authoring version-selection walkthrough

Notes-only route: [[Authoring Interface]], [[Story API]], [[Story Version]], [[Idempotency]] and [[Artifact]] locate selected identities, read gaps and regeneration; [[Prototype]], [[Requirements]], [[Browser Runtime]] and [[Open Questions]] locate design intent, accessibility and unsupported UI/API promises.

**Round 1 comparison:** `api.py: create_app`, `store.py: Job.view, JobStore._next_version, _SCHEMA`, `v1.openapi.json: /paths, /components/schemas/StoryInput` confirmed missing saved-input reads and exposed an omission: no list or `(storyId, version)` read exists, and selecting older input still allocates `max(version)+1` without base/parent identity. Repair: Authoring Interface and Story Version now name these constraints; Open Questions retains discovery, ancestry and concurrent-edit decisions.

**Round 2:** derived the known-ID-only selection plan, then compared routes, input/job/artifact shapes, version allocation and replay matching against proposed FE-08/09, UC-06/07 and static screen identities. The plan retains the exact selected artifact and separates source input restoration, new generation and transport recovery. **No new omission found.**

## Verification record — 2026-12-08

Phase 0 copied all 64 original vault files outside the repository before edits. Initial checker output was 1 error and 22 warnings; refining comma/quoted-heading and TOML handling left the unreachable template note plus 3 advisory symbol warnings. Navigation and citation corrections resolved them. The trim removed 25 notes, retaining 38 topics plus instructions. A snapshot-based manual audit accounts for 142 distinct fact/disposition rows; only two temporary authoring observations were dropped, with original text retained in the snapshot. The detailed review report/audit and checker logs were delivered outside the repository so retired-note paths do not remain in shared memory.

The handoff count was stale: the snapshot contains 63 topics plus instructions, including the extra template proposal outside the removal table. Exactly the 25 listed notes were removed; no extra topic was deleted to force the expected count.

Every surviving topic was compared with its cited current repository sources; `reviewed` is 2026-12-08 and `revision` is aaf45e4. Proposed/inferred claims remain distinguished from implementation. The architecture/PRD HTML was read as a secondary summary, with discrepancies retained in Open Questions; no external publications/products were freshly audited. Untracked source content is working-tree evidence, which a HEAD revision alone cannot pin.

`python scripts/check_vault.py` and `--stale` completed with 0 errors and 0 warnings. The checker was exercised with 15 temporary fixture cases for links/aliases/headings, metadata, Gotchas, source files/symbols, escaped JSON pointers and stale/invalid revisions (`scripts/check_vault.py: check, symbol_exists, main`). It checks references and tracked-file history, not truth of claims or uncommitted source changes.

The existing suite completed with **26 passed and 16 subtests passed** using `.venv/bin/python -m pytest -q -p no:cacheprovider` (Python 3.12.15; jsonschema 4.26.0). An initial sandbox run passed 19 tests/16 subtests but seven HTTP tests could not create sockets; rerunning with local socket access produced the full pass. This is a dated local backend observation: no real provider, browser runtime, fresh wheel installation, standalone jsonschema-4.25.1 environment, user study, live tracker/form state or diagram rendering was tested.

A repository scan found no wikilink or `vault/<name>.md` path targeting a removed note. The temporary trim plan was removed after checks. Product code/contracts/docs were unchanged; no project commit, push or branch was created.


## Team readiness — frontend role walkthrough

Task: build the play screen against a ready job. Notes-only route: root `AGENTS.md` → [[Index#Start by role]] → [[Authoring Interface]], [[Browser Runtime]], [[Prototype]] and [[Story API]] (one hop). Their links reach [[Artifact]], [[Game Spec]], [[Game Validation]], [[Generation Job]], [[Idempotency]], [[Story Version]], [[Story Fidelity]], [[Evaluation]], [[Open Questions]] and [[Backend Tests]] within two hops from Index using only the role entries. These notes point to canonical OpenAPI, game-spec schema/rules/examples and frontend/use-case intent.

Round 1 plan: poll the selected job’s real states; Play only its ready artifact; preserve exact identity/bytes and obtain disclosures from the artifact; reject bad/unsupported input, render plain text, implement matching state/actions/ending/restart and accessible controls, distinguish connection uncertainty, and test fixtures separately from real browser completion. Source comparison used `api.py: create_app.read_job, create_app.read_artifact`, `store.py: Job.view, JobStore.artifact`, OpenAPI `/components/schemas/Job`, game rules and the integration runbook. It exposed a missing integration hazard: the app configures no cross-origin middleware, while the runbook expects a same-origin frontend proxy for `/api/v1` (`backend/README.md: Run the local demo`; `api.py: create_app`). Repair: added that constraint to Story API’s Gotchas.

Round 2: rebuilt the same notes-only plan with the proxy constraint, then reread the routes, saved artifact/view, OpenAPI and runbook. The route still reaches selection, state, byte identity, strict version/rules, safe text, accessibility and separate evidence hazards within two hops. **No new omission found.** This walkthrough implements no client or proxy.

## Team readiness — backend role walkthrough

Task: add a retry limit. Notes-only route: root `AGENTS.md` → [[Index#Start by role]] → [[Story API]], [[Job Store]], [[Job Runner]], [[Generation Job]] and [[Error Handling]] (one hop). Their links reach [[Idempotency]], [[Story Version]], [[Artifact]], [[Worker Gateway]], [[Game Validation]], [[Configuration]], [[Open Questions]] and [[Backend Tests]] within two hops from Index using only the role entries.

The plan identified explicit decisions for count/eligibility/attempt identity/scheduling/exhaustion; persisted field/projection/dataclass/view and old-workspace migration; atomic reservation/claim and read-back/crash hazards; failure clearing/history/capacity on requeue; immutable ready artifacts; worker dedup, timeout and thread drain; and safe code/schema/test alignment. Replay, regeneration, automatic retry, repair and failure-persistence retry stay distinct. Source comparison reread `store.py: _SCHEMA, JobStore.enqueue, JobStore.claim_next, JobStore.fail, JobStore.publish, JobStore.__init__`, `worker.py: JobRunner.run, JobRunner._generate, JobRunner._flush_failure, WorkerGateway.generate`, `config.py: Settings`, `problems.py: FAILURE_MESSAGES` and the public/worker schemas. **No new omission found on round 1**, meeting the loop’s stopping condition; no retry policy or feature was implemented.

## Team readiness verification — 2026-12-08

Starting state: checker `0 error(s), 0 warning(s)`, HEAD aaf45e4, vault/instructions/checker and the HTML summary uncommitted. Source inspection, not copying note labels, determined the ten Status rows. Built rows refer to the implemented local API, HTTP adapter, finite validator and executable game contract covered by backend tests. The real producer/client/runtime remain proposed; persistence/retry and evaluation/research evidence name their partial gaps.

Open Questions changed from 35 bullets to 32: one known HTML-summary conflict moved to Architecture; the already-defined recovery distinctions and a duplicate input-restoration question were removed; all 32 remaining questions retain basis and an owner. The former walkthrough-policy section contained product questions, so they were regrouped under Retry design and Authoring rather than converted into vault-process rules. Word count fell from 1,201 to 941 including frontmatter. Known template attribution moved beside its proposal.

Executed checks: normal, `--stale`, `--changed --strict` and `--changed HEAD --strict` each returned `Vault check: 0 error(s), 0 warning(s)`. New stdlib tests ran as `python3 -m unittest discover -s backend/tests -p test_check_vault.py`: **Ran 19 tests in 0.601s; OK**. The configured pytest collection also ran that file: **19 passed in 0.64s**. Fixtures use Git trees without commits. The product suite was not rerun for this checker/instruction change; its earlier dated observation above remains separate.

A full scratch copy’s hook rejected a staged `config.py` edit with exit 1, naming Architecture, Configuration and Game Validation as unreviewed; staging their simulated reviews cleared it with exit 0. No real product file was edited. POSIX shell syntax passed. PyYAML parsed the workflow, and its actual embedded Python passed PR-body/base, push-before-SHA and first-push dispatch checks; body text stayed data. Current GitHub Actions docs were consulted through Context7 before authoring, including full-history checkout and safe event-payload handling. Hosted Actions has not run.

The local hook remains opt-in until each developer runs the setup command in root instructions. It checks working-tree review state, so stage reviewed notes together with sources; CI checks the final branch diff. Historical stale checking remains independent of change-coupling trailers. Newly committed cited files need a note-revision follow-up after their source commit exists; the review handoff supplies exact bootstrap commands. The unchanged untracked HTML is a cited dependency and must also be tracked for CI source resolution. No project commits, pushes, branches or hook-configuration changes were made.


The bootstrap was also exercised with two scratch Git trees (no commits): the first tracked snapshot returned **11 stale errors, 0 warnings**, reflecting newly tracked/changed cited files; recording that snapshot in topic revisions and taking a metadata-only follow-up returned **0 errors, 0 warnings**. This predicts the initial CI requirement rather than claiming a hosted run. The real checkout’s normal, stale and strict changed checks all pass before the user commits.

## Project-state walkthrough — 2026-12-08

Task: "what should the frontend work on next?" Notes-only route: root `AGENTS.md` step 2 → [[Index#Status]] (authoring interface and browser runtime proposed) → [[Index#Decided, not built]] (Phaser fixture proof of concept, runtime safety policy, hint-field form, version-list consumer) → [[Browser Runtime]] and [[Authoring Interface]] for hazards; the tracker for who is already working on it. Source comparison: `api.py: create_app` has no version-list or saved-input route and `v1.openapi.json: /components/schemas/StoryInput` has no hint fields, matching the list. Before this change the decided-but-unbuilt work was only in [[Decisions]] and owning notes, and root instructions did not name the Status table as project state; root `AGENTS.md`, [[Index]] and `vault/AGENTS.md` now do. No new omission found.

The GitHub workflow described in earlier records was removed on 2026-12-08; [[Project Tooling]] records why. Those records remain as history.

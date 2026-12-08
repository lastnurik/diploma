# Project instructions

## Start every new chat here

Before answering a project-specific question or making changes:

1. Read `README.md` for the project purpose and repository entry points.
2. Read `vault/AGENTS.md` for the project memory's evidence and authoring rules, then `vault/Index.md` and `vault/Architecture.md`. The `Status` table and `Decided, not built` list in `vault/Index.md` are the project's current state: what is built, what is next and who owns it. Task assignment and in-progress work live in the YouTrack tracker, not the vault.
3. Check the working tree so existing changes are accounted for in the task, and verify the local hook setup below.
4. Use “Start by role” in `vault/Index.md` for area-specific work, or choose a cross-cutting task route. Read its linked notes, including their `Gotchas`, and inspect the cited source files and symbols before drawing conclusions or editing behavior. Follow additional links when the task crosses a boundary; load the rest of the vault on demand.

Orientation is complete when you can identify the affected subsystem, its source files and contracts, its relevant invariants, and any unresolved assumptions. If a referenced note is missing or stale, inspect the source and state the gap. Repeat the relevant reading when the task moves to another subsystem.

## Project context

This is **AI-Assisted Browser Game Generation**, an Astana IT University diploma project. The intended product turns a user-provided storyline into a short, playable 2D browser game with meaningful actions and a reachable ending.

The documented starting point is a local story/job/artifact backend, shared contracts, and a static UX prototype. Real AI generation and the browser runtime are separate integration work. Confirm the current implementation before reporting delivery status; proposals, demo fixtures, and static screens establish different kinds of evidence.

## Find the right context

- `vault/Index.md` routes tasks to subsystem notes. Use `vault/Architecture.md` for implementation boundaries, `vault/Data Models.md` for identity and persistence, and `vault/Decisions.md` plus `vault/Open Questions.md` before changing an architectural choice.
- `backend/` contains the local platform implementation and backend tests. Read `backend/README.md` for setup, execution modes, verification commands, and demonstration evidence. Consult `pyproject.toml` and `uv.lock` for dependency and test configuration.
- `contracts/` contains the story API, worker exchange, and game-data contracts. Read the relevant contract and its examples when changing a producer, validator, or consumer; inspect both sides of the affected boundary.
- `prototype/README.md` explains the static interface's scope. Use the vault's interface and runtime notes when working toward interactive behavior.
- `docs/` contains proposal, requirements, research, and design intent. Use the vault's scope, requirements, and evaluation notes to distinguish intended outcomes from implementation and validation evidence.
- `scripts/`, `tools/`, `planning/`, `diagrams/`, and `submission/` support project tooling and academic deliverables. Start with the corresponding vault notes before changing these artifacts.

## Keep project memory reliable

Treat current source and executable contracts as the authority for implemented behavior. Use the vault to recover rationale, relationships, hazards, and unresolved decisions, then verify relevant claims against that authority. Check a note's `status`, `reviewed`, and `revision`; `verified` records source inspection and does not establish a successful test or end-to-end demonstration.

After changes that affect documented behavior, boundaries, invariants, or decisions, update the affected vault notes under `vault/AGENTS.md`. Keep detailed subsystem knowledge there and use this file as the entry point. Run `python3 scripts/check_vault.py`, `python3 scripts/check_vault.py --stale` and `python3 scripts/check_vault.py --changed --strict` before committing. For committed branch work, `--changed BASE` checks `BASE...HEAD`; `--trailers-from FILE` reads explicit `Vault-Reviewed: Note, Other Note` acknowledgements. These do not override historical stale findings. Enable the local hook once per checkout with `git config core.hooksPath .githooks`; stage the reviewed notes with their source changes. See the vault’s automatic-check rules for revision bootstrap and review scope. When your change moves a component's state or lands a `Decided, not built` item, update `vault/Index.md` in the same change: adjust the Status row and remove the finished item. When you record a new decision that is not yet built, add it to that list. Report the validation actually performed and any remaining evidence gaps.

## Local hook setup

Agents must verify `git config --get core.hooksPath` returns `.githooks` before repository edits or commits. If it does not, run `git config core.hooksPath .githooks`, then verify the value. This setting is local to each checkout and is not installed by cloning or pulling; every developer’s agent must perform the setup in its own checkout. Follow an explicit user override if one is provided. Keep `.githooks/pre-commit` executable and stage reviewed notes together with their cited source changes.

---
type: concept
summary: "Project-tooling map; open for backlog, research-survey or tracker work rather than product request processing."
source:
  - "scripts/generate_project_backlog.py: build"
  - "tools/create-google-survey.gs: createCreatorSurvey"
  - "README.md: Supporting sections"
  - "pyproject.toml: project.dependencies"
  - "scripts/check_vault.py: check, changed_paths, check_changes, reviewed_notes, main"
  - ".githooks/pre-commit: checker"
  - ".github/workflows/vault.yml: jobs:"
  - "backend/tests/test_check_vault.py: VaultCheckerTest"
  - "AGENTS.md: Local hook setup"
status: verified
reviewed: 2026-12-08
revision: aaf45e40f1e2ef63e9d251637e5bd9883d000ba1
---

# Project Tooling

The repository has separate authoring tools for a planning workbook and a research questionnaire. They are not dependencies of the running platform (`generate_project_backlog.py: build`; `create-google-survey.gs: createCreatorSurvey`; `pyproject.toml: project.dependencies`).

- [[Backlog Generation]] — regenerate the workbook and distinguish local task/migration labels from live tracker evidence.
- [[Survey Creation]] — construct an unpublished questionnaire; deployed settings, response linkage and publication are separate.
- [[Questionnaire Evidence]] — interpret the reported export within its provenance limits.

[[Project Scope]] owns sequencing and contribution areas. [[User Research]] separates direct evidence from instrument creation. [[Index]] routes product work back to architecture and data invariants.

## Vault maintenance checks

The stdlib checker runs structural/source checks and couples changed non-vault sources to unchanged citing notes; strict mode makes missing reviews errors (`scripts/check_vault.py: check, changed_paths, check_changes, reviewed_notes, main`). [[Index]] supplies Status and owner routes, while [[AGENTS]] defines authoring/review rules. The local hook runs `--changed --strict` when staged paths touch the vault or cited files; other staged work exits without structural checking (`.githooks/pre-commit: checker`). It reviews the working tree, so stage note edits together with sources.

Every developer’s agent verifies `core.hooksPath` and sets it to `.githooks` before edits or commits, following the canonical root instruction imported by Claude (`AGENTS.md: Local hook setup`). The local Git setting is per checkout; tracking the hook alone does not enable it on another developer’s machine.

The workflow checks full history on PRs and pushes to the recorded default branch `pre-defense-draft`. PR comparisons use `origin/<base>` and read review trailers from the event’s body as data; push comparisons use the previous SHA, falling back to working-tree coupling on a first push with no predecessor (`.github/workflows/vault.yml: jobs:`). Checkout v4 and setup-python v5 are pinned as requested; Python 3.11 runs the checker and stdlib tests. Local YAML/script validation does not establish a successful hosted run.

Historical `--stale` compares each note’s recorded revision to HEAD. The first commit adding the checker and other currently untracked cited files will make their older note revisions stale; after verifying that committed snapshot, record its hash in the affected notes and make a metadata follow-up before pushing. A `Vault-Reviewed` acknowledgement satisfies coupling only, not historical staleness. In future source-change PRs, the same source-commit then note-revision follow-up avoids a self-referential hash. [[Vault Walkthroughs]] records tests and these remaining operating limits.

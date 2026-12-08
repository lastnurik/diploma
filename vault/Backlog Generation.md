---
type: module
summary: "Backlog workbook generator; open before changing tasks, dependencies or regenerated planning output."
source:
  - "scripts/generate_project_backlog.py: build, TASKS, EDGES, MIGRATION, OUTPUT"
  - "docs/project-plan.md: Part 4 \u2014 Integration"
  - "README.md: Supporting sections"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Backlog Generation

The script builds a local workbook from task, dependency and migration constants. It separates contract, semantic validation, reachability, runtime, real generation and final integration work so modules can develop against fixtures rather than wait for a model (`generate_project_backlog.py: TASKS, EDGES, build`). [[Project Scope]] provides the shorter intended increment; [[Project Tooling]] places this outside the product runtime.

## Gotchas

- Regeneration creates a new workbook and overwrites the fixed output path; it does not merge manual workbook edits. Change the script's source data deliberately (`generate_project_backlog.py: OUTPUT, build`).
- Task text, edge rows, role totals, summary formulas and assertions encode the same plan in several places. Adding a task requires checking those cross-sheet assumptions, not just appending a tuple (`generate_project_backlog.py: TASKS, EDGES, build`).
- Reopening the saved workbook checks structure and formula text. It does not calculate formula results; the script requests recalculation on load (`generate_project_backlog.py: build`).
- Migration labels such as Created and intended YouTrack actions are local snapshot text, not network mutations or current issue evidence (`generate_project_backlog.py: MIGRATION, build`). The tracker section below owns that distinction.

The workbook's stated source-of-truth workflow and definition of done are planning intent, not a recorded team agreement (proposed; `generate_project_backlog.py: build`, How to Use sheet). [[Project Scope]] records ownership for shared-plan discussion; The live tracker is the authority for task state; the workbook is a planning snapshot ([[Decisions#MVP decisions (2026-12-08)]]).

## Tracker relationship

The [workspace reference](https://aitu-gamegen.youtrack.cloud/) and workbook task-key/issue-ID mapping are planning references, not live issue reads (`README.md: Supporting sections`; `generate_project_backlog.py: TASKS, MIGRATION`). The generator writes a local workbook and makes no tracker API calls (`generate_project_backlog.py: build`). A local `Created` label proves neither remote existence nor assignment/status.

The workbook says to update it before corresponding tracker changes and preserve historical/sprint context. That workflow is replaced: the tracker leads and the workbook is regenerated only when the plan changes ([[Decisions#MVP decisions (2026-12-08)]]). [[Project Scope]] owns sequencing.

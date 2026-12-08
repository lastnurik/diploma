---
type: concept
summary: "Static UX storyboard; open to understand proposed screens without confusing navigation with executed product behavior."
source:
  - "prototype/index.html: #story, #progress, #result, #play, #catalogue, #retry"
  - "prototype/styles.css: :root"
  - "prototype/README.md: Screen and requirement mapping, Walkthroughs"
  - "backend/gamegen_backend/store.py: Job.view"
  - "contracts/game-spec/README.md: Coordinates, state and rules"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Prototype

The prototype is static HTML/CSS: request fields are read-only, navigation links select illustrative screens, and there is no generation or gameplay implementation (`prototype/index.html: #story, #play`; `prototype/styles.css: .screen`). [[Authoring Interface]] describes the proposed live client; [[Browser Runtime]] describes the missing interpreter.

Its intended review value is the distinction between one selected ready version, a later failed version and a separate regenerated version (proposed; `prototype/README.md: Walkthroughs`). Switching screens does not mutate a job. Dates, IDs and story outcomes are illustrative rather than operational evidence (`prototype/index.html: #catalogue, #retry`).

The progress screens use the older generating/validating design, so copy and navigation cannot be adopted as an API contract (`prototype/index.html: #progress`; `store.py: Job.view`). [[Generation Job]] supplies actual states; [[Authoring Interface]] records intended behavior and accessibility checks.

[[Architecture]] separates proposed diagram views from the current code map. [[Evaluation]] separates storyboard review from usability or browser-play evidence.

## Control alignment

The storyboard proposes WASD/arrows plus E and keyboard dialogue selection, while the game contract requires cardinal movement via arrows and labeled object-action buttons (`prototype/index.html: #play`; `contracts/game-spec/README.md: Coordinates, state and rules`). Copying the storyboard controls directly would not establish a matching interpreter. [[Browser Runtime]] owns rule/control implementation; The MVP keeps the contract's controls and allows only one-to-one keyboard aliases; dialogue selection is out ([[Decisions#MVP decisions (2026-12-08)]]).

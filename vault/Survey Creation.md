---
type: module
summary: "Survey creation script; open before creating another form or changing instrument questions, consent or collection defaults."
source:
  - "tools/create-google-survey.gs: createCreatorSurvey, addChoice, addCheckbox"
  - "docs/evidence/questionnaire.md: Form title and introduction, Collection and analysis"
  - "docs/evidence/questionnaire.md: Questions and intended use"
status: verified
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Survey Creation

The Apps Script constructs the proposed creator questionnaire as a new unpublished form, logs edit/responder URLs and returns the edit URL. It encodes the instrument and collection defaults; it does not establish that respondents completed a specific deployed revision (`create-google-survey.gs: createCreatorSurvey`). The collection section below explains deployed-state limits; [[Questionnaire Evidence]] explains why a recorded export needs its own provenance.

## Gotchas

- Running the creator again makes another form, not an update to an existing form. Capture identity and instrument revision before interpreting later responses (`create-google-survey.gs: createCreatorSurvey`).
- The script requests no email collection and does not enforce one response per user. Those defaults cannot prove consent settings or distinct participants for an unrelated export (`create-google-survey.gs: createCreatorSurvey`).
- A required agreement checkbox and selection-count validation define instrument behavior, not an auditable recruitment/consent record (`create-google-survey.gs: createCreatorSurvey, addCheckbox`).
- The script creates no linked spreadsheet or response destination, performs no publication step and analyzes no export (`create-google-survey.gs: createCreatorSurvey`). A logged responder URL alone is not evidence of a published collection.

[[User Research]] identifies the intended questions about needs and acceptable simplifications; [[Evaluation#Evidence to collect]] lists the recruitment, deployed-settings and export-identity records still needed. Creating the instrument is separate from conducting or validating research.

## Collection evidence

The source constructs an instrument; it is not a connected record of a live form. Interpretation needs deployed form identity, instrument revision, actual settings and linkage to the export (inferred; `docs/evidence/questionnaire.md: Collection and analysis`). [[Questionnaire Evidence]] and [[Evaluation#Evidence to collect]] retain that gap.

The instrument asks about barriers, useful outcomes, indispensable actions and simplification/failure expectations. Stated willingness to try a future prototype is not adoption or an observed usability result (`docs/evidence/questionnaire.md: Questions and intended use`). [[User Research]] routes direct discussions; [[Project Scope]] keeps demand provisional. [[Project Tooling]] separates research collection from the product runtime.

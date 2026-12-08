---
type: concept
summary: "Research-reading map and evidence limits; open for rationale or claims that need primary-source rechecking."
source:
  - "docs/literature.md: What the research suggests, Evidence limits, Structured analysis of publications"
  - "docs/literature/ai-generation.md: Critical synthesis"
  - "docs/technology/ai-generation.md: Evidence and decision limits"
  - "docs/literature/runtime-and-safety.md: Synthesis for the architecture and evaluation plan"
  - "docs/technology/browser-runtime.md: Recommendation and implementation boundary"
  - "backend/gamegen_backend/validation.py: ArtifactValidator.verify"
  - "docs/literature/ux-and-evaluation.md: Synthesis and proposed checks"
  - "docs/requirements/frontend.md: Non-functional requirements for the client"
status: inferred
reviewed: 2026-12-08
revision: 7779c1daf7c06083bf2d374e251ea8e522eb6904
---

# Literature

The repository's purposive review covers adjacent generation, mechanics, browser safety and human–AI work, not a systematic search or an experiment on this project. L01/L05 are preprints; L03 and L14 have abstract/record access limits, and L14's review status is unverified (`docs/literature.md: Evidence limits, Structured analysis of publications`). This note preserves the source review rather than independently rechecking external publications. [[Evaluation#Evidence to collect]] lists the source recheck.

## Generation methods

The synthesis separates running output, intended action effects and whole-game completion, motivating explicit rules, bounded repair and separate acceptance criteria. Text/educational games and desktop Pygame with different models, corpora and success definitions do not predict this browser project's rates (inferred; `docs/literature/ai-generation.md: Critical synthesis`; `docs/technology/ai-generation.md: Evidence and decision limits`). [[Constrained Game Data]] owns the provisional representation choice, [[AI Generation]] the producer and [[Game Validation]] the finite-model proof. Candidate repair, processing retry, transport replay and version regeneration remain different operations. [[Evaluation]] owns denominators and project-specific comparison.

## Runtime rules and safety

The synthesis motivates explicit state transitions, bounded mechanics and completion independently of rendering. Ceptre/authored rules and limited tile/turn or match-3 cases do not solve automatic story interpretation or general physics/timing games (inferred; `docs/literature/runtime-and-safety.md: Synthesis for the architecture and evaluation plan`; `docs/literature.md: Structured analysis of publications`). Browser-permission studies and binary-format analysis do not audit this application's deployed origin/capability policy. A successful validator does not inspect DOM rendering or narrative safety (verified; `validation.py: ArtifactValidator.verify`). [[Browser Runtime]] owns safe rendering; permitting generated scripts/assets/binaries would require a separate scope and execution-policy decision (`docs/technology/browser-runtime.md: Recommendation and implementation boundary`). The MVP safety policy is decided in [[Decisions#MVP decisions (2026-12-08)]]; its browser checks remain untested.

## Authoring and playtest hypotheses

Guided genre/goal/action choices alongside editable narrative, visible limitations, substitutions and recoverable failures are design hypotheses from other prompting domains and general HCI/game-UX work. Small chatbot/image studies and an abstract-limited methods chapter do not validate this interface or its categories (inferred; `docs/literature/ux-and-evaluation.md: Synthesis and proposed checks`; `docs/literature.md: Structured analysis of publications`). [[Authoring Interface]] owns proposed workflow/accessibility and [[Prototype]] represents its states without usability evidence.

Proposed observations separate task completion, control confusion, recognition of substitutions and reported story fidelity (`docs/literature/ux-and-evaluation.md: Synthesis and proposed checks`). [[Evaluation]] owns those outcomes; [[User Research]] owns prospective participants; [[Evaluation#Evidence to collect]] lists the playtest of whether guidance and recovery explanations help. Keep detailed publication claims in the source review rather than duplicating its bibliography or percentages.

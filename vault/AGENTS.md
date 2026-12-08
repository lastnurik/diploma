---
type: instructions
summary: "Vault authoring rules; read before adding, reviewing or changing project memory."
---

# Vault instructions

The vault records what code cannot show quickly: purpose, rationale, built-versus-planned status, cross-file invariants and change hazards.

## Rules

- Code is truth; design docs establish intent only.
- Status per claim: verified / proposed / inferred.
- Never claim approvals, test runs or agreements without a record.
- Cite file + symbol, not line numbers.
- Record purpose, rationale, invariants and gotchas; skip details readable directly from code.
- For settings, record name, default and units only if they affect behavior across modules.
- Distinguish replay, regeneration, retry and repair whenever jobs are discussed.
- Say what validation proves and what it doesn't.
- Summaries name the subsystem and which tasks should open the note.
- Every link says why; one responsibility per note.
- Inferences and open decisions go to Open Questions.

## Working with notes

Start at [[Index]] to choose the subsystem, then read its linked notes and cited source symbols before changing behavior. Search the vault before creating a topic so one responsibility has one home. Update affected notes after the source changes.

Use `type`, `summary`, `source`, `status`, `reviewed` and `revision` in topic frontmatter. `status` describes the note's primary account; mark claims with another status inline. `verified` means confirmed in the cited code, not executed or proven end to end. `proposed` means documented intent that is not built. `inferred` means reasoning; place the inference or its unresolved question in [[Open Questions]] so it can be revisited.

Put evidence beside the claim or coherent paragraph. Quote repository-relative `file: symbol` entries in `source`; use a section heading for documents, a JSON pointer for schemas, and a key for configuration. Cite implementation and the relevant contract together when an invariant crosses them. The revision records the source snapshot, not feature approval.

Module and model notes require `## Gotchas`. Put non-obvious ordering, failure, cancellation, migration and identity hazards there. Link to another note with a short explanation of the relationship; planned links can remain during construction. Before delivery, every wikilink must resolve and every topic must be reachable from Index.

After structural changes or subsystem rewrites, choose a concrete change task, derive its files and hazards from the notes, then compare with source. Repair omissions and repeat until a walkthrough finds no new omission. Record the route, comparison and repairs in [[Vault Walkthroughs]] so agents can audit the check.

Update `reviewed` and `revision` whenever re-verifying a note; `revision` identifies the inspected source snapshot. Run `python scripts/check_vault.py` before committing vault changes, and use `--stale` to find cited tracked files changed since that revision. The checker tests structure/reference resolution, not claim accuracy; its stale check does not detect uncommitted edits or uncited dependencies.

## Team maintenance

- Use [[Index#Start by role]] to locate each area’s producer/consumer boundaries before parallel work. Shared-contract semantic changes require all affected owners to review generator, validator and runtime behavior together; [[Project Scope#Ownership]] maps areas to people. Keep subsystem facts in their owning notes and link them from shared hubs.
- [[Index#Status]] and [[Index#Decided, not built]] are the project's state record; task assignment and in-progress work live in the tracker. Whoever changes a component's delivery state updates its Status row in the same change, with source/test evidence in the owning note. Remove a Decided-not-built item in the change that lands it, and add one whenever [[Decisions]] records a choice the code does not yet contain. These component states differ from claim-level `verified` / `proposed` / `inferred` labels.
- When a component moves to built or partial, remove or narrow its obsolete “not built / does not establish” caveats in the same change. Keep caveats that identify a specific remaining gap; do not remove them merely because a local boundary is built.
- Every [[Open Questions]] bullet must be a real open question, include a source basis, and end with `Owner: frontend`, `Owner: backend`, `Owner: generation` or `Owner: team`. When answered, record a choice in [[Decisions]] or an established fact in the owning note, then delete the question. Keep known conflicts in their owning note rather than in the question queue.

## Automatic checks

Run `python3 scripts/check_vault.py`, `--stale`, and `--changed --strict` before committing. `--changed` checks staged, unstaged and untracked paths; `--changed BASE` compares `BASE...HEAD`. Review every citing note when a non-vault source changes. Change the note, or consciously acknowledge an unchanged note with `Vault-Reviewed: Note, Other Note` in a file passed via `--trailers-from FILE`. Unknown note names fail. This acknowledgement does not waive structural errors or historical `--stale` findings.

The local hook checks relevant staged work against the working tree; stage reviewed notes with their source changes, since unstaged note edits are not part of a commit. A pre-commit hook runs before the new commit message exists; review by editing the note, or pass `Vault-Reviewed:` acknowledgements with `--trailers-from FILE` on a manual run. [[Project Tooling]] records hook operation and revision-bootstrap limits; there is no CI check. Each agent must verify and perform the per-checkout hook setup in root `AGENTS.md` before edits or commits; cloning or pulling does not install the local setting. After committing newly cited sources, re-verify and record the commit that pins them before expecting historical stale checks to pass; no pre-commit note can contain its own future commit hash.

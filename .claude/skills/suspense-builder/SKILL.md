---
name: suspense-builder
description: Builds suspense from verified events: foreshadowing, delayed reveals, ticking clocks. Use in middle chapters.
---

# Suspense Builder

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Builds suspense from verified events: foreshadowing, delayed reveals, ticking clocks. Use in middle chapters. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Keeps viewers watching without inventing events.

## Workflow
1. List verified events that carry uncertainty at the time (what the people did not know).
2. Order information so the viewer waits for the answer.
3. Foreshadow with a real detail, never a false promise.
4. Pay off every promise before the end.

## Inputs
chapter drafts

## Expected outputs
revised chapter lines with foreshadow and payoff markers

## Quality standards
- No suspense from invented events.
- Every foreshadow is paid off.
- No cheap cliffhangers that the facts do not support.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a beat needs a fact the dossier lacks, send it back to fact-checker; never invent a quotation, conversation or eyewitness account; label any reconstruction as a reconstruction; stop and report if the hook or climax is not supported by a claim id.

## Repository integration
Repository anchor: script.json `lines` (one narration line per scene, 12-34 words, each carrying `claims` ids or `style: true`) and `shorts/curiousdoc.py check`.

## Integration with other skills
Works with: `story-hook-creator`, `chapter-architect`, `pacing-optimizer`, `story-continuity-editor`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/documentary-outline.md` as the base document. Output skeleton for this skill:

```
- revised chapter lines with foreshadow and payoff markers: <content>
```

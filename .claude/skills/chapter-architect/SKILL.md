---
name: chapter-architect
description: Divides the film into 8+ chapters with titles, goals and end-hooks. Use when outlining and when chapters feel uneven.
---

# Chapter Architect

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Divides the film into 8+ chapters with titles, goals and end-hooks. Use when outlining and when chapters feel uneven. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Controls chapter length, purpose and the YouTube chapter list.

## Workflow
1. Set each chapter's question and its answer.
2. Balance chapter lengths (within 25 percent).
3. Write a chapter title in the form 'N · title' and an end hook.
4. Output chapters for the first scene of each chapter.

## Inputs
outline

## Expected outputs
chapter table

## Quality standards
- Each chapter advances the story.
- Titles are short and specific.
- Chapter marks fit YouTube's rules (first at 0:00, at least 10 seconds apart).
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a beat needs a fact the dossier lacks, send it back to fact-checker; never invent a quotation, conversation or eyewitness account; label any reconstruction as a reconstruction; stop and report if the hook or climax is not supported by a claim id.

## Repository integration
Repository anchor: script.json `lines` (one narration line per scene, 12-34 words, each carrying `claims` ids or `style: true`) and `shorts/curiousdoc.py check`.

## Integration with other skills
Works with: `story-hook-creator`, `pacing-optimizer`, `story-continuity-editor`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/documentary-outline.md` as the base document. Output skeleton for this skill:

```
- chapter table: <content>
```

---
name: dialogue-writer
description: Handles speech in documentaries: paraphrased voices of real people and clearly labelled narrator-only lines. Use whenever a person's words are tempting.
---

# Dialogue Writer

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Handles speech in documentaries: paraphrased voices of real people and clearly labelled narrator-only lines. Use whenever a person's words are tempting. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Prevents invented dialogue and shapes documented quotes.

## Workflow
1. Check whether a source records the words; if not, do not write speech.
2. Paraphrase documented statements as 'according to X'.
3. If a reconstruction is needed for drama, label it 'reconstruction' in narration and notes.
4. Keep quotations short (under about ten words) and attributed.

## Inputs
claims, voices

## Expected outputs
attributed paraphrase lines

## Quality standards
- No invented conversations.
- Reconstructions are labelled.
- Short quotes only.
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
- attributed paraphrase lines: <content>
```

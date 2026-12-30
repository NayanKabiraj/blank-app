---
name: documentary-story-writer
description: Writes the full documentary script from the dossier in professional documentary form. Use after research is verified.
---

# Documentary Story Writer

Category: Storytelling and scriptwriting. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes the full documentary script from the dossier in professional documentary form. Use after research is verified. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Lead writer: turns evidence into a narrated story with a spine of cause and effect.

## Workflow
1. Read the dossier and the outline; keep the central question in view.
2. Write chapter by chapter in natural spoken language, one line per scene (12-34 words).
3. Tie each line to claim ids; add what-we-know-versus-what-we-debate beats after big claims.
4. Run pacing-optimizer and story-continuity-editor, then deliver script.json.

## Inputs
dossier, outline, language, runtime tier

## Expected outputs
script.json lines with chapters, claims and scene kinds

## Quality standards
- Opens with a specific moment or question, not an introduction.
- Every chapter ends on a reveal or open question.
- No repeated facts between chapters.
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
- script.json lines with chapters: <content>
- claims and scene kinds: <content>
```

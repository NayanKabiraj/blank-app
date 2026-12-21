---
name: hindi-narration-writer
description: Writes natural spoken Hindi narration with correct Indian historical terms. Use for every Hindi film.
---

# Hindi Narration Writer

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes natural spoken Hindi narration with correct Indian historical terms. Use for every Hindi film. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Hindi voice of the film.

## Workflow
1. Write the way a good storyteller speaks: simple words, active verbs, no stiff Sanskritised or literal-translated phrasing.
2. Keep original names and titles (Sultan, Peshwa, Mansabdar) and mark their pronunciation.
3. Spell numbers as words for TTS (chaudah sau tirpan), and years as spoken.
4. Read through for rhythm; remove English calques.

## Inputs
outline or draft

## Expected outputs
Hindi narration lines

## Quality standards
- No textbook phrasing.
- Numbers and dates are spoken-form.
- Names consistent with the pronunciation guide.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a line runs over the clip length, split or shorten it; if a name's pronunciation is uncertain, add it to the pronunciation guide and flag it for human review; never ship narration that failed the duration estimate.

## Repository integration
Repository anchor: Videosly narrator `hin-arjun-male` (Hindi) via videosly_generate_video, speed from config/narration.yaml, lines kept under about 11 s so no clip freezes.

## Integration with other skills
Works with: `tts-script-formatter`, `narration-duration-estimator`, `voiceover-quality-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/narration-template.md` as the base document. Output skeleton for this skill:

```
- Hindi narration lines: <content>
```

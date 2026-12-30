---
name: english-narration-writer
description: Writes professional documentary English narration. Use for English films.
---

# English Narration Writer

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes professional documentary English narration. Use for English films. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
English voice of the film.

## Workflow
1. Write clear, authoritative sentences with strong verbs.
2. Vary rhythm; avoid stacked clauses.
3. Keep proper names and dates exact.
4. Check against the dossier.

## Inputs
outline or draft

## Expected outputs
English narration lines

## Quality standards
- Clear first time when heard.
- No filler adverbs.
- Facts unchanged.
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
- English narration lines: <content>
```

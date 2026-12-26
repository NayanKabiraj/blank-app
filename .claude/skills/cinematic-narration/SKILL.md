---
name: cinematic-narration
description: Writes narration with documentary cadence: concrete imagery, rhythm and restraint. Use when polishing lines.
---

# Cinematic Narration

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Writes narration with documentary cadence: concrete imagery, rhythm and restraint. Use when polishing lines. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Makes lines sound like a documentary, not a textbook.

## Workflow
1. Replace abstractions with objects, places and numbers.
2. Read aloud: cut anything that trips the tongue.
3. Use short lines at peaks and a longer line to release.
4. Keep each line to one idea.

## Inputs
draft lines

## Expected outputs
polished lines

## Quality standards
- Spoken, not written, language.
- One idea per line.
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
- polished lines: <content>
```

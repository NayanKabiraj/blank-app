---
name: voice-emotion-director
description: Maps emotion to each chapter so the voice follows the story. Use before voice generation.
---

# Voice Emotion Director

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Maps emotion to each chapter so the voice follows the story. Use before voice generation. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Emotion map for the narrator.

## Workflow
1. Assign each chapter an emotion band (curious, tense, sorrowful, resolved).
2. Mark the moments of release and silence.
3. Note where the voice should lower or slow.
4. Check the map against the music map.

## Inputs
chapters

## Expected outputs
emotion map

## Quality standards
- No chapter is monotone.
- Emotion matches the facts.
- Intensity builds toward the climax.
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
- emotion map: <content>
```

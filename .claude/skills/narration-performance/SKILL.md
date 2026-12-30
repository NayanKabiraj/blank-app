---
name: narration-performance
description: Adds performance cues to narration: pauses, emphasis, intensity. Use to produce the annotated performance script.
---

# Narration Performance

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Adds performance cues to narration: pauses, emphasis, intensity. Use to produce the annotated performance script. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Turns text into a direction script for the voice.

## Workflow
1. Mark pauses [PAUSE], [LONG PAUSE] and [SILENCE] at breath points and reveals.
2. Mark [EMPHASIS] on the key word, [SLOW] on weighty facts, [LOW VOICE] or [WHISPER] sparingly.
3. Use [BUILD INTENSITY] and [EMOTIONAL] only where the facts carry it.
4. Write the clean TTS file without any tags.

## Inputs
final narration lines

## Expected outputs
narration_clean.txt and narration_annotated.txt

## Quality standards
- Tags are sparse (not on every line).
- Clean file contains no tags.
- Annotated file keeps the same line numbers.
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
- narration_clean.txt and narration_annotated.txt: <content>
```

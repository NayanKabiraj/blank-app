---
name: tts-script-formatter
description: Formats narration for the TTS engine: numbers as words, no tags, line-by-line. Use before voice generation.
---

# Tts Script Formatter

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Formats narration for the TTS engine: numbers as words, no tags, line-by-line. Use before voice generation. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Prepares the voice input.

## Workflow
1. Strip tags and labels.
2. Spell out numbers, dates and units.
3. Keep one line per scene; add punctuation for breath.
4. Split into compositions of under 300 seconds.

## Inputs
narration lines

## Expected outputs
tts-ready composition files

## Quality standards
- Line numbers match scene numbers.
- No symbols the voice will read aloud.
- Each composition under the engine limit.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a line runs over the clip length, split or shorten it; if a name's pronunciation is uncertain, add it to the pronunciation guide and flag it for human review; never ship narration that failed the duration estimate.

## Repository integration
Repository anchor: Videosly narrator `hin-arjun-male` (Hindi) via videosly_generate_video, speed from config/narration.yaml, lines kept under about 11 s so no clip freezes.

## Integration with other skills
Works with: `narration-duration-estimator`, `voiceover-quality-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/narration-template.md` as the base document. Output skeleton for this skill:

```
- tts-ready composition files: <content>
```

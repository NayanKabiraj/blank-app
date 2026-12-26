---
name: narration-pacing-controller
description: Controls words per second and line length for the chosen voice. Use when lines run long on the clip.
---

# Narration Pacing Controller

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Controls words per second and line length for the chosen voice. Use when lines run long on the clip. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Ensures each line fits its scene.

## Workflow
1. Measure non-space characters per line and estimate seconds with the measured rate in config/narration.yaml (Arjun, Hindi: about 8.6 characters per second plus 0.3 s; word counts alone under-estimate long-word lines).
2. Split or tighten lines over 11 seconds (about 92 characters).
3. Pad short lines only when the picture needs time.
4. Write durations.json after the voice render.

## Inputs
lines, durations

## Expected outputs
line-length report

## Quality standards
- Every line 2-15 seconds in the final cut.
- No frozen picture because of a long line.
- Total runtime reported.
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
- line-length report: <content>
```

---
name: narration-duration-estimator
description: Estimates narration runtime from word count and configured speed. Use at outline and again at final script.
---

# Narration Duration Estimator

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Estimates narration runtime from word count and configured speed. Use at outline and again at final script. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Runtime math for planning.

## Workflow
1. Count non-space characters and words per line.
2. Use the measured characters per second in config/narration.yaml (words per minute is only the fallback); pause tags count only for a human narrator, not for the TTS.
3. Re-measure the rate from the first real render and update the config.
4. Compare with the tier target and report the delta.

## Inputs
narration lines, speaking speed

## Expected outputs
runtime estimate

## Quality standards
- Uses real word counts, never guesses.
- States the speaking speed used.
- Flags deltas over 5 percent.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a line runs over the clip length, split or shorten it; if a name's pronunciation is uncertain, add it to the pronunciation guide and flag it for human review; never ship narration that failed the duration estimate.

## Repository integration
Repository anchor: Videosly narrator `hin-arjun-male` (Hindi) via videosly_generate_video, speed from config/narration.yaml, lines kept under about 11 s so no clip freezes.

## Integration with other skills
Works with: `tts-script-formatter`, `voiceover-quality-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/narration-template.md` as the base document. Output skeleton for this skill:

```
- runtime estimate: <content>
```

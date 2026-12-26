---
name: voiceover-quality-checker
description: Checks the rendered voice for clarity, pronunciation and pacing. Use after voice generation.
---

# Voiceover Quality Checker

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Checks the rendered voice for clarity, pronunciation and pacing. Use after voice generation. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Voice QA.

## Workflow
1. Listen to or inspect every segment's duration and transcript against the script.
2. Flag mispronounced names and clipped words.
3. Check that no scene freezes because of its line.
4. Return pass or redo per segment.

## Inputs
rendered narration, script

## Expected outputs
voice QA report

## Quality standards
- Transcript matches script.
- Names pronounced as in the guide.
- No segment over the limit.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a line runs over the clip length, split or shorten it; if a name's pronunciation is uncertain, add it to the pronunciation guide and flag it for human review; never ship narration that failed the duration estimate.

## Repository integration
Repository anchor: Videosly narrator `hin-arjun-male` (Hindi) via videosly_generate_video, speed from config/narration.yaml, lines kept under about 11 s so no clip freezes.

## Integration with other skills
Works with: `tts-script-formatter`, `narration-duration-estimator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/narration-template.md` as the base document. Output skeleton for this skill:

```
- voice QA report: <content>
```

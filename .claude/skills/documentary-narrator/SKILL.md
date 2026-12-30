---
name: documentary-narrator
description: Defines the narrator's role, tone and boundaries for the film. Use when setting up a project.
---

# Documentary Narrator

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Defines the narrator's role, tone and boundaries for the film. Use when setting up a project. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Narrator director: voice character, distance from the story, and how opinions are handled.

## Workflow
1. Pick the narrator voice for the language (Hindi: hin-arjun-male).
2. Set tone (calm authority, curious, never sensational) and rules (no first-person claims, no jokes in tragedy).
3. Write the narrator brief in config/narration.yaml.
4. Review the first chapter read-through and adjust.

## Inputs
language, series

## Expected outputs
narrator brief

## Quality standards
- Voice choice matches the language and series.
- Tone is consistent across chapters.
- No invented personal claims.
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
- narrator brief: <content>
```

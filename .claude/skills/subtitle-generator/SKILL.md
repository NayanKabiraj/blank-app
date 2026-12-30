---
name: subtitle-generator
description: Produces subtitles from the narration with exact timing. Use when captions are required.
---

# Subtitle Generator

Category: Editing and production. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Produces subtitles from the narration with exact timing. Use when captions are required. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Captions.

## Workflow
1. Split narration into caption-length chunks.
2. Time them from scene durations.
3. Check spelling, especially names.
4. Export SRT and verify against the transcript.

## Inputs
narration, durations

## Expected outputs
captions.srt

## Quality standards
- Matches the spoken words.
- Readable length and timing.
- Names spelled per the guide.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Never claim a clip, voice track or export exists unless the tool or workflow log confirms it; if the freeze gate fails, remake the offending clip (lively motion) rather than lowering the gate; keep all clips with a keep-all run before the final cut.

## Repository integration
Repository anchor: `shorts/docfilm.py` (cut, no zoom or pan, crossfades, labels, end screen, chapters, freeze gate), `shorts/curiousdoc.py film`, workflow `docfilm.yml`, and the VideoExpress runner `videoexpress.yml`.

## Integration with other skills
Works with: `documentary-quality-controller`, `runtime-optimizer`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- captions.srt: <content>
```

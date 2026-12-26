---
name: pronunciation-guide-builder
description: Builds a pronunciation guide for names, places and terms. Use when a script contains foreign or uncommon names.
---

# Pronunciation Guide Builder

Category: Narration and voice. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Builds a pronunciation guide for names, places and terms. Use when a script contains foreign or uncommon names. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Prevents mispronounced names.

## Workflow
1. List all proper names and technical terms.
2. Write a spoken-Hindi (Devanagari) form and a Latin respelling.
3. Flag items that the TTS tends to misread and test short samples.
4. Store the guide with the project.

## Inputs
script

## Expected outputs
pronunciation.md

## Quality standards
- Every proper name appears in the guide.
- Uncertain items are flagged for human check.
- Script uses the guide spellings.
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
- pronunciation.md: <content>
```

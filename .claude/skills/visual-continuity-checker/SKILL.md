---
name: visual-continuity-checker
description: Reviews contact sheets for drift, wrong styles and extra characters. Use after clip generation.
---

# Visual Continuity Checker

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Reviews contact sheets for drift, wrong styles and extra characters. Use after clip generation. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Visual QA.

## Workflow
1. Extract one frame per clip into contact sheets and look at them.
2. Flag wrong architecture, text in the picture, extra people or animals, identity drift.
3. List scene numbers to remake.
4. After remake, run a keep-all job so every clip survives on the output branch.

## Inputs
generated clips

## Expected outputs
QA list of scenes to remake

## Quality standards
- Every clip viewed.
- Remakes are listed with the stricter prompt sentence.
- No paid remake without approval.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a generated frame shows wrong architecture, extra or changed characters or writing, mark the scene for a keep_clips remake instead of editing the prompt blindly; never describe a shot that contradicts the research; a prompt that repeats an earlier prompt word for word is rejected.

## Repository integration
Repository anchor: scene kinds in `shorts/curiousdoc.py` (history: war, siege, map, city, court, portrait, artifact, sea, march; wildlife: forest, tiger, tiger-close, village, hunter, river, night, track, artifact), LOCKED camera, no writing inside pictures (labels are added in the cut), no gore.

## Integration with other skills
Works with: `image-prompt-engineer`, `image-to-video-prompt-engineer`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/scene-template.json` as the base document. Output skeleton for this skill:

```
- QA list of scenes to remake: <content>
```

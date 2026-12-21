---
name: documentary-scene-director
description: Turns each narration line into a scene plan: what to show, why, and for how long. Use after the script is approved.
---

# Documentary Scene Director

Category: Cinematography and visual storytelling. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Turns each narration line into a scene plan: what to show, why, and for how long. Use after the script is approved. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Scene director for the whole film.

## Workflow
1. Assign a kind (war, siege, map, city, court, portrait, artifact, sea, march or the wildlife kinds) to each line.
2. Write the scene ID, chapter ID, narration reference, duration and visual purpose.
3. Keep shot variety: no shot type over a third of scenes in a job.
4. Hand to shot-planner and prompt engineers.

## Inputs
script.json

## Expected outputs
scene breakdown (scenes.json)

## Quality standards
- Every line has exactly one scene.
- Scenes serve the claim in the line.
- Kind mix matches the topic.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
If a generated frame shows wrong architecture, extra or changed characters or writing, mark the scene for a keep_clips remake instead of editing the prompt blindly; never describe a shot that contradicts the research; a prompt that repeats an earlier prompt word for word is rejected.

## Repository integration
Repository anchor: scene kinds in `shorts/curiousdoc.py` (history: war, siege, map, city, court, portrait, artifact, sea, march; wildlife: forest, tiger, tiger-close, village, hunter, river, night, track, artifact), LOCKED camera, no writing inside pictures (labels are added in the cut), no gore.

## Integration with other skills
Works with: `image-prompt-engineer`, `image-to-video-prompt-engineer`, `visual-continuity-checker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/scene-template.json` as the base document. Output skeleton for this skill:

```
- scene breakdown (scenes.json): <content>
```

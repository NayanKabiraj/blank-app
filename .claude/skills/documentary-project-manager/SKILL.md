---
name: documentary-project-manager
description: Creates and tracks a documentary project: folders, config, owners, stage status. Use to start any project.
---

# Documentary Project Manager

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Creates and tracks a documentary project: folders, config, owners, stage status. Use to start any project. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Project manager.

## Workflow
1. Run automation/scripts/new_project.py to create the folder tree and manifest.
2. Set tier, language, series and approvals.
3. Track stages in progress.json.
4. Report blockers to the user.

## Inputs
topic, tier, language

## Expected outputs
project folder and manifest

## Quality standards
- Each stage has an owner skill.
- Approvals recorded.
- Nothing lost: versions kept.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Stop at every approval checkpoint (paid generation, final export, publishing) and wait for an explicit yes recorded in the project's approval.json; a failed stage blocks the next stage; record failures in the progress log, never overwrite them.

## Repository integration
Repository anchor: `documentary-studio/automation/scripts/` (new_project, estimate_runtime, quality_report, validate_skills), GitHub Actions in `documentary-studio/automation/github-actions/`, and the existing workflows (`videoexpress.yml`, `docfilm.yml`).

## Integration with other skills
Works with: `production-progress-tracker`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- project folder and manifest: <content>
```

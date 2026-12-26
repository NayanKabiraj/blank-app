---
name: documentary-delivery-validator
description: Validates the final package before approval: video, audio, captions, metadata, files. Use as the last gate.
---

# Documentary Delivery Validator

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Validates the final package before approval: video, audio, captions, metadata, files. Use as the last gate. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
Delivery gate.

## Workflow
1. Check runtime, missing scenes, sync and export integrity against the film log.
2. Check the YouTube package fields.
3. Check the approval file for each paid or publishing action.
4. Write the delivery report.

## Inputs
film, package, approvals

## Expected outputs
delivery_report.md

## Quality standards
- Every item checked from real evidence.
- Missing items listed.
- Publishing requires explicit authorization.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Stop at every approval checkpoint (paid generation, final export, publishing) and wait for an explicit yes recorded in the project's approval.json; a failed stage blocks the next stage; record failures in the progress log, never overwrite them.

## Repository integration
Repository anchor: `documentary-studio/automation/scripts/` (new_project, estimate_runtime, quality_report, validate_skills), GitHub Actions in `documentary-studio/automation/github-actions/`, and the existing workflows (`videoexpress.yml`, `docfilm.yml`).

## Integration with other skills
Works with: `documentary-project-manager`, `production-progress-tracker`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- delivery_report.md: <content>
```

---
name: github-actions-automation
description: Defines and maintains GitHub Actions for validation and project scaffolding. Use when automating checks.
---

# Github Actions Automation

Category: Automation and project management. Part of the documentary studio (`documentary-studio` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
Defines and maintains GitHub Actions for validation and project scaffolding. Use when automating checks. Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
CI maintainer.

## Workflow
1. Keep workflows in documentary-studio/automation/github-actions/ and copy to .github/workflows when approved.
2. Validation runs on pull requests (skills, templates).
3. Paid or publishing jobs are manual dispatch only with an approval input.
4. Never store secrets in files.

## Inputs
workflow needs

## Expected outputs
workflow files

## Quality standards
- No auto-publish.
- Secrets only via repository secrets.
- Workflows are tested by dispatch.
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
Stop at every approval checkpoint (paid generation, final export, publishing) and wait for an explicit yes recorded in the project's approval.json; a failed stage blocks the next stage; record failures in the progress log, never overwrite them.

## Repository integration
Repository anchor: `documentary-studio/automation/scripts/` (new_project, estimate_runtime, quality_report, validate_skills), GitHub Actions in `documentary-studio/automation/github-actions/`, and the existing workflows (`videoexpress.yml`, `docfilm.yml`).

## Integration with other skills
Works with: `documentary-project-manager`, `production-progress-tracker`, `documentary-delivery-validator`, and reports to `documentary-quality-controller` and `documentary-studio`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `templates/production-checklist.md` as the base document. Output skeleton for this skill:

```
- workflow files: <content>
```

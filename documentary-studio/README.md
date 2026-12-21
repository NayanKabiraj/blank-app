# Documentary studio

A reusable, agentic documentary production system for Claude Code: 86 specialist skills, one orchestrator, configuration, templates, automation scripts and GitHub Actions. Built on top of the repository's existing documentary pipeline (`shorts/curiousdoc.py`, `shorts/docfilm.py`, `videoexpress.yml`, `docfilm.yml`); nothing there was duplicated.

## Layout
```
.claude/skills/<86 skills + documentary-studio>/SKILL.md   (repository root, where Claude Code loads skills; documentary-studio/.claude/skills links to it)
documentary-studio/
  config/        production.yaml narration.yaml visual-style.yaml providers.yaml
  templates/     research-template.md documentary-outline.md narration-template.md scene-template.json production-checklist.md youtube-package.md
  projects/      jim-corbett/ indian-history/ world-history/   (one folder per film)
  automation/    scripts/ (generate, validate, new_project, estimate_runtime, quality_report)  github-actions/
  output/        exports (never commit video files)
  MASTER_WORKFLOW.md
```

## Install
Nothing to install beyond Python 3 and PyYAML (`pip install pyyaml`). Skills load automatically from `.claude/skills/` when Claude Code opens this repository. Connected services (VideoExpress sign-in, Videosly, vidIQ) are those already configured for the repository; if one is missing the stage is BLOCKED, not faked.

## Use
1. New project: `python3 documentary-studio/automation/scripts/new_project.py world-history constantinople-15 --tier 15 --lang hi`
2. Ask Claude Code: "Use the documentary-studio skill to run the pipeline for projects/world-history/constantinople-15". It stops at the approval checkpoints.
3. Gates at any time: `python3 documentary-studio/automation/scripts/quality_report.py documentary-studio/projects/world-history/constantinople-15`
4. Runtime: `python3 documentary-studio/automation/scripts/estimate_runtime.py <narration.txt|script.json>`

## Validate
`python3 documentary-studio/automation/scripts/validate_skills.py` (frontmatter, required sections, substance, integration links, the 86-name contract). Tests: `python3 -m pytest tests/test_docstudio.py`.

## Add a specialist skill
1. Add an entry to `automation/scripts/skills_data.py` (`SKILLS[name] = (category, description, role, [workflow steps], inputs, outputs, [standards])`).
2. Add the name to the orchestrator's stage table in `generate_skills.py` (ORCH).
3. Run `python3 documentary-studio/automation/scripts/generate_skills.py` then `validate_skills.py`. Update the expected count in `validate_skills.py` and `tests/test_docstudio.py`.

## Approvals
`approval.json` in each project has `paid_generation`, `final_export`, `publishing`, all null. Only an explicit user yes may fill them. Never publish automatically.

"""Generate .claude/skills/<name>/SKILL.md for the 86 documentary specialist skills and the orchestrator.

    python3 documentary-studio/automation/scripts/generate_skills.py [--check]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from skills_data import CATEGORIES, ORCHESTRATOR, SKILLS  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / ".claude" / "skills"


def bullets(items):
    return "\n".join(f"- {x}" for x in items)


def render(name: str, spec: tuple) -> str:
    cat, desc, role, flow, inputs, outputs, standards = spec
    c = CATEGORIES[cat]
    nxt = [n for n in c["next"] if n != name and n in SKILLS][:4]
    steps = "\n".join(f"{i}. {s}" for i, s in enumerate(flow, 1))
    skeleton = "\n".join(f"- {o.strip()}: <content>" for o in outputs.split(","))
    return f"""---
name: {name}
description: {desc}
---

# {name.replace('-', ' ').title()}

Category: {c['title']}. Part of the documentary studio (`{ORCHESTRATOR}` orchestrates; stages in `documentary-studio/MASTER_WORKFLOW.md`).

## When to use
{desc} Also use it when the orchestrator reaches a stage that lists this skill, or when a quality gate sends work back to it.

## Role and responsibilities
{role}

## Workflow
{steps}

## Inputs
{inputs}

## Expected outputs
{outputs}

## Quality standards
{bullets(standards)}
- Never invent historical facts, quotations, conversations or eyewitness accounts; label reconstructions and dramatic interpretations.

## Error handling
{c['errors']}

## Repository integration
{c['tool']}

## Integration with other skills
Works with: {', '.join(f'`{n}`' for n in nxt)}, and reports to `documentary-quality-controller` and `{ORCHESTRATOR}`. Files it writes go in the project folder under `documentary-studio/projects/<series>/<project>/`.

## Template
Use `{c['template']}` as the base document. Output skeleton for this skill:

```
{skeleton}
```
"""


ORCH = f"""---
name: {ORCHESTRATOR}
description: Master orchestrator of the documentary production system: runs research, fact verification, story, outline, chapters, narration, scenes, cinematography, prompts, voice, sound, editing, quality control and the YouTube package, in order, with quality gates and approval checkpoints. Use for any new documentary project (wildlife, Indian or world history, biography, mystery, science) in Hindi or English, 8 to 60 minutes.
---

# Documentary Studio Orchestrator

## When to use
Any request to plan, write, produce or review a documentary, or to continue a project that has a manifest in `documentary-studio/projects/`. Also use it to choose which specialist skill to run (all 86 are in `.claude/skills/`).

## Role and responsibilities
Single entry point. It reads the project manifest, runs each stage's specialist skills, writes the stage's files, runs the quality gate, and stops at the approval checkpoints. It never publishes and never starts paid generation without an explicit yes recorded in the project's `approval.json`.

## Pipeline (each stage must produce files; do not move on if a mandatory gate fails)
| # | Stage | Specialist skills | Files written |
|---|---|---|---|
| 1 | RESEARCH | documentary-researcher, historical-researcher or wildlife-researcher, character-researcher, context-builder, myth-buster | research/sources.md |
| 2 | FACT VERIFICATION | source-verification, fact-checker, timeline-builder, research-dossier-builder | research/fact_check.md, chronology.md, historical_uncertainties.md |
| 3 | STORY DEVELOPMENT | narrative-arc-designer, story-hook-creator, multi-perspective-storytelling | story/arc.md |
| 4 | DOCUMENTARY OUTLINE | longform-script-architect, chapter-architect | story/outline.md |
| 5 | CHAPTER WRITING | documentary-story-writer, cinematic-storytelling, suspense-builder, emotional-storytelling, narrative-transition-writer, dialogue-writer, documentary-ending-writer | script/script.json |
| 6 | NARRATION REFINEMENT | hindi-narration-writer or english-narration-writer, cinematic-narration, pacing-optimizer, story-continuity-editor, narration-performance, pronunciation-guide-builder, tts-script-formatter, narration-duration-estimator | narration/narration_clean.txt, narration_annotated.txt, pronunciation.md |
| 7 | SCENE BREAKDOWN | documentary-scene-director, visual-storytelling, b-roll-planner, scene-transition-designer | visuals/scenes.json |
| 8 | CINEMATOGRAPHY | cinematic-shot-planner, historical-visual-director or wildlife-visual-director, cinematic-lighting-director, camera-movement-director, character-consistency-manager, environment-consistency-manager | visuals/style_bible.md |
| 9 | IMAGE AND VIDEO PROMPTS | image-prompt-engineer, image-to-video-prompt-engineer, text-to-video-prompt-engineer | visuals/ve_1.json, ve_2.json |
| 10 | VOICE GENERATION | voice-emotion-director, narration-pacing-controller, voiceover-quality-checker | audio/voice_report.md |
| 11 | SOUND DESIGN | documentary-sound-designer, ambient-sound-planner, cinematic-music-director, sound-effects-director, music-emotion-mapper, audio-transition-designer, audio-mixer | audio/audio_plan.md |
| 12 | VIDEO EDITING | videoexpress-workflow, documentary-editor, video-timeline-architect, subtitle-generator, documentary-title-designer, documentary-thumbnail-designer, runtime-optimizer | film/film.json |
| 13 | QUALITY CONTROL | documentary-quality-controller, visual-continuity-checker, audio-quality-checker | quality/quality_report.md |
| 14 | YOUTUBE PUBLISHING PACKAGE | youtube-seo-researcher, youtube-title-optimizer, youtube-description-writer, youtube-thumbnail-optimizer, youtube-chapter-generator, youtube-metadata-generator, documentary-shorts-extractor, documentary-repurposing | youtube/youtube-package.md |

Support skills at any stage: documentary-project-manager, documentary-workflow-orchestrator, script-version-manager, asset-manager, production-progress-tracker, github-actions-automation, batch-documentary-generator, production-cost-optimizer, documentary-delivery-validator, youtube-content-strategist, youtube-analytics-reviewer, documentary-branding, documentary-narrator, cinematic-music-director.

## Workflow
1. Read `documentary-studio/MASTER_WORKFLOW.md`, `config/*.yaml` and the project's `manifest.json` (create it with `python3 documentary-studio/automation/scripts/new_project.py`).
2. Run the stage's skills in order; write the listed files; update `progress.json`.
3. Run the stage gate (`python3 documentary-studio/automation/scripts/quality_report.py <project>` plus `python3 -m shorts.curiousdoc check` for research and script). A mandatory failure stops the pipeline and is reported.
4. Checkpoints (ask the user and wait): before PAID GENERATION (clips, voice), before FINAL EXPORT, before PUBLISHING. Show the cost estimate (`production-cost-optimizer`) and record the answer in `approval.json`. Never publish automatically.
5. Finish with the delivery report (`documentary-delivery-validator`) and the quality report.

## Modes
- Wildlife (Jim Corbett) mode: `wildlife-researcher` + `wildlife-visual-director`; series `jungle`; photorealistic look, one fixed animal identity, no gore, hunters only from behind, paraphrase books, mark UNVERIFIED what was not read. See `documentary-studio/MASTER_WORKFLOW.md`.
- Historical mode: `historical-researcher` + `historical-visual-director`; multiple perspectives; disputes narrated as disputes; no invented dialogue.

## Inputs
Topic, language (hi or en), runtime tier (8-10, 15, 20, 30, 45, 60 min), series, approvals.

## Expected outputs
The project folder with every stage file listed above, `quality/quality_report.md`, `delivery_report.md` and `youtube/youtube-package.md`.

## Quality standards
Research (reliability, verification, citation coverage, timeline); script (hook, coherence, no repetition, word count, spoken language); visuals (character consistency, accuracy, continuity, prompt completeness); audio (pronunciation, clarity, pacing, music balance); final video (runtime, sync, subtitles, missing scenes, export integrity). Never claim completion of a component that was not created and validated.

## Error handling
If a connected service (VideoExpress, Videosly, image or voice provider) is unavailable or refuses, record the stage as BLOCKED with the exact error and the integration interface in `config/providers.yaml`; never pretend a clip or export exists. If VideoExpress reports an active run, wait. If a gate fails, route back to the owning skill.

## Repository integration
Reuses `shorts/curiousdoc.py`, `shorts/videoexpress/`, `shorts/docfilm.py`, `shorts/mixcheck.py`, `seo-research.yml`, `videoexpress.yml`, `docfilm.yml`; do not duplicate them. The standing daily Echoes of Time run keeps its own owner-given rules in CLAUDE.md; this studio's manual approval checkpoints apply to projects created in `documentary-studio/projects/`.

## Integration with other skills
All 86 specialist skills; the table above is the contract.

## Template
Start every project from `documentary-studio/templates/` (research-template.md, documentary-outline.md, narration-template.md, scene-template.json, production-checklist.md, youtube-package.md) via `new_project.py`.
"""


def main() -> int:
    check = "--check" in sys.argv
    names = list(SKILLS) + [ORCHESTRATOR]
    for n in names:
        text = ORCH if n == ORCHESTRATOR else render(n, SKILLS[n])
        p = OUT / n / "SKILL.md"
        if check:
            if not p.exists() or p.read_text(encoding="utf-8") != text:
                print("OUT OF DATE", n)
                return 1
        else:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    print(f"{'checked' if check else 'wrote'} {len(names)} skills ({len(SKILLS)} specialists + orchestrator)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

# Master workflow

One pipeline for every documentary (wildlife, Indian history, world history, biography, mystery, science), Hindi or English, 8-60 minutes. The orchestrator skill is `documentary-studio` (`.claude/skills/documentary-studio/SKILL.md`); the 86 specialist skills are in `.claude/skills/`.

```
RESEARCH -> FACT VERIFICATION -> STORY DEVELOPMENT -> DOCUMENTARY OUTLINE -> CHAPTER WRITING -> NARRATION REFINEMENT -> SCENE BREAKDOWN
 -> CINEMATOGRAPHY -> IMAGE AND VIDEO PROMPTS -> VOICE GENERATION -> SOUND DESIGN -> VIDEO EDITING -> QUALITY CONTROL -> YOUTUBE PUBLISHING PACKAGE
```

Every stage writes files into `projects/<series>/<project>/` and updates `progress.json`. A mandatory gate failure stops the pipeline.

## Approval checkpoints (nothing automatic)
1. Before PAID GENERATION (VideoExpress clips, Videosly voice): show the count and cost estimate, wait for an explicit yes, record it in `approval.json`.
2. Before FINAL EXPORT.
3. Before PUBLISHING. Never publish without explicit authorization.
(The standing daily Echoes of Time run has its own owner-given rules in CLAUDE.md; these checkpoints govern studio projects.)

## Stage table
See the orchestrator skill for the specialist skills and files per stage. Gates: `python3 documentary-studio/automation/scripts/quality_report.py <project>`; research check `python3 -m shorts.curiousdoc check script.json`; prompts `python3 -m shorts.videoexpress validate`; mix `python3 -m shorts.mixcheck comp.json`; cut `python3 -m shorts.docfilm check film.json`.

## Storytelling standards
Opening: a compelling specific moment, mystery or question; conflict established; curiosity in 30 seconds; no generic introduction. Middle: progressive development, foreshadowing, verified suspense, continuity. Climax: the central revelation, supported by evidence. Ending: consequences, legacy, resolve the question, a memorable final thought. Never invent facts, quotations, conversations or eyewitness accounts; label reconstructions.

## Narration engine
Hindi: natural spoken Hindi, original names preserved, no literal translations. English: professional documentary English. Two files per film: `narration_clean.txt` (TTS) and `narration_annotated.txt` (performance tags [PAUSE] [LONG PAUSE] [WHISPER] [LOW VOICE] [EMPHASIS] [SLOW] [BUILD INTENSITY] [EMOTIONAL] [SILENCE]). Runtime = real word count / words per minute in `config/narration.yaml` (`estimate_runtime.py`). Lines stay about 24 Hindi words or fewer so none runs over 11 seconds.

## Visual engine
Per scene: ID, chapter, narration reference, duration, visual description, characters, location, period, camera angle, camera movement (locked), lighting, atmosphere, image prompt, text-to-video prompt, image-to-video prompt, sound effects, music direction, transition (`templates/scene-template.json`). Consistent identity tags and locations; no repeated generic prompts.

## Jim Corbett wildlife mode
Respect the source book; research the real events and places; mark what was not read UNVERIFIED; accurate animal behaviour; consistent tiger/leopard/human/jungle identity (a labelled reconstruction); suspense without invented events; documented facts separated from literary reconstruction; no long passages from copyrighted books (paraphrase with attribution); no gore; hunters only from behind. Series `jungle`, project folder `projects/jim-corbett/`.

## Historical mode
Verify dates and places; several perspectives; political and cultural context; conflicting interpretations shown as such; no fabricated conversations; accurate costume, weapons and architecture without inventing certainty. Project folders `projects/indian-history/` and `projects/world-history/`.

## VideoExpress
Scene-wise image-to-video clips via `videoexpress.yml` (validate, push and verify the branch, one run at a time, `dry_run` false only after approval, `publish` false). Voice and music via Videosly; cut, captions-as-labels, chapters and export via `docfilm.yml`. Never claim a clip or export exists unless a tool or log confirms it. See `config/providers.yaml` for the interfaces and what happens when a service is unavailable.

## Quality control
Research (reliability, verification, citation coverage, timeline); script (hook, coherence, no repetition, word budget, spoken language); visuals (consistency, accuracy, continuity, prompt completeness); audio (pronunciation, clarity, pacing, music balance); final video (runtime, sync, subtitles, missing scenes, export integrity). `quality_report.py` writes `quality/quality_report.md`; checks that need a film log say NOT CHECKED rather than pass.

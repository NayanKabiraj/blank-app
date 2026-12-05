# Instructions for Claude in this repository

This repository makes faceless YouTube explainers (Shorts and documentaries, English + Hindi): whiteboard template videos
(`shorts/explainer/`), Claude-directed dynamic Three.js videos (`shorts/director/`), and real stock-footage videos
(`shorts/stockreel/`: a real Wikimedia Commons photo by default, no API key - or, if `POLLINATIONS_API_KEY`/`HF_TOKEN`
is set, an AI-generated image instead, always uploaded with YouTube's synthetic-content label set automatically),
rendered and uploaded (private) by the GitHub Actions workflow `daily-shorts.yml`. Claude researches and writes;
the workflow renders.

## Always

1. **Follow the `video-strategy` skill** (`.claude/skills/video-strategy/SKILL.md`) for every video and every topic decision: the viewer journey
   (topic, impression, click, first 30 seconds, watch time, satisfaction, next video, returning viewer), research before writing, packaging
   (title + thumbnail) before story, retention design, the quality gate, and the audience growth loop (cluster, follow-ups, "Up next", pinned
   question). Commands: `RESEARCH <topic>`, `BUILD <topic>`, `OPTIMIZE <video>`, `VARIANTS <video>`.
2. **Task files**: `shorts/DAILY_RUN.md` (the token-lean daily run guide, start here), `shorts/WEEKLY_RESEARCH.md` (weekly research run), `shorts/CLAUDE_DAILY_TASK.md` (whiteboard Short, detail), `shorts/CLAUDE_DOCUMENTARY_TASK.md`, `shorts/CLAUDE_DIRECTOR_TASK.md`
   (director manifests), `shorts/CLAUDE_STOCKREEL_TASK.md` (real stock footage, for topics that read better with real footage than a
   coded scene - a third style, never the default). Each starts with the standing strategy checklist.
3. **Start from what is researched**: `python -m shorts.niches recent` shows the researched queue (`strategy/research-queue.json`), open follow-ups
   and recent videos. Never repeat a topic.
4. **Never fabricate** metrics, competitor analytics, sources, commands run, tests run, render success, URLs or API responses. Unavailable data is
   `NOT PUBLICLY VERIFIABLE`; fiction is labelled fiction. Verify facts from reliable sources (status: VERIFIED / PARTIALLY VERIFIED / FICTIONAL
   ASSUMPTION / UNVERIFIED).
5. **Reuse the repository**: search before building; do not rebuild a working pipeline, duplicate a component or touch unrelated files. Never say
   something works unless it was actually tested.
6. **Uploads stay private** unless the owner changes `YT_PRIVACY`. Videos YouTube refuses wait in `videos/unpublished/` and upload first next time.
7. Scheduled tasks commit nothing, with ONE exception the owner explicitly authorised (22 Nov 2026): each run commits that day's animation (rule 10; since 3 Dec 2026 a film, rule 27) - only the new folder
   `anidoodle/films/<id>/` plus that video's additions to `anidoodle/chalklib/` and `anidoodle/LIBRARY.md` (rule 29) (or, for the old vox packs, `generated_animations/scenes/<pack>/`), never edits to existing packs or other code - straight to `main` before dispatching the workflow, because the workflow
   renders from `main`. A second exception (24 Nov 2026): the weekly research run (`shorts/WEEKLY_RESEARCH.md`) may merge ONE pull request that touches only `strategy/research-queue.json` and `strategy/research/`. A third exception (27 Nov 2026): the Videosly horror run (rule 22) may commit `data/videosly/history.json` straight to `main`. Interactive work goes on a branch and a pull request (direct pushes to `main` are allowed by `.claude/settings.json`).

8. **Every video ends with the closing line** "Thanks for watching the video! Please like, share and subscribe to watch more interesting
   videos like this." (Hindi equivalent in `shorts/outro.py`). It is added automatically to every Short, documentary, stock-footage and
   cinematic video (`shorts.outro.with_outro`) and to every `generated_animations` topic (animated outro scene) - plans must NOT write it
   themselves (the word budget already leaves room). Director-manifest videos are the one style not covered yet.
9. **generated_animations** (`generated_animations/`, README there): per-topic Python scene modules written by Claude, rendered by Mode B
   (`python -m generated_animations render <topic>`, workflow `generated-animations.yml`). Voices (all videos, owner choice 4 Dec 2026): Chatterbox "calm" (exaggeration 0.4, cfg_weight 0.5) for BOTH English and Hindi (`shorts/tts.py`, installed on the runner by `daily-shorts.yml`); strict, no fallback voice is ever mixed in; rollback via `TTS_ENGINE=piper` / `EN_VOICE=edge:en-US-AndrewNeural`. Code is approved by a human before scheduled use.

10. **STRICT - Claude authors the animation of every video** (since 3 Dec 2026 as anidoodle films, rules 27 and 29; the pack details below are historical) (`generated_animations/AUTHORING.md`). The picture is not a template: for every Short and
   documentary Claude writes scene-specific motion animation code (orbits, signals travelling, water rising, graphs drawing as things move ...) in
   an animation pack `generated_animations/scenes/<pack>/`, named in `animation_pack` of the plan (each language in the plan). The generic graphic-kind cards
   (`kinds.py`) are only a fallback and the plan validator rejects a plan whose scenes are not all covered by shots. Videos must be dynamic, with a lot of motion.
   Scheduled daily runs follow this rule too: they write the pack, scan it, preview and inspect frames, commit it (rule 7) and only then start the workflow. Voices are strict (rule 9: Chatterbox calm for both languages); if the voice is unavailable the run fails, no other voice is ever mixed in.

11. **English + Hindi again** (owner instruction, 24 Nov 2026; replaces "English only"): every Short and documentary is produced in both languages (`config.LANGS` / `VIDEO_LANGS`, default `en,hi`; the workflow's `langs` input
   defaults to `en,hi`). Plans carry a `hindi` block (same scenes, Devanagari narration, same `animation_pack`); the pack is bilingual (`vox.L(ctx, en, hi)` / `T[ctx.lang]`) and in the vox look. `VIDEO_LANGS=en` makes a run English only.

12. **Every video starts with a channel check, a research template and SEO rules** (owner instruction, 23 Nov 2026; details in the task files): before choosing a topic run
   `python -m shorts.channel_trends summary` (data from `channel-trends.yml`; "NOT AVAILABLE" until the YouTube sign-in has the read-only scopes) and record `Channel check:` in
   `research_summary`; also `Claims:` and `Gap:`. Scene 1 = hook, scene 2 = intro (Shorts 22 words max), `thumbnail_question` required, title <= 65 characters, 5-8 tags,
   2-3 hashtags, a Sources line is added to the description automatically. The validator checks all of it.

13. **RETIRED 4 Dec 2026 (rule 30) - Vox look** (owner instruction, 23 Nov 2026): every new animation pack uses the paper cut-out explainer style (`"look": "vox"` in `shots.json`, helpers in `generated_animations/shared/vox.py`, guide in `AUTHORING.md`);
   the presenter stays as a sticker. The validator requires it; `VIDEO_LOOK=classic` restores the dark theme.

14. **Google/YouTube sign-in is phone-first** (owner instruction, 24 Nov 2026; `docs/oauth-mobile.md`, `shorts/ytauth.py`): when a run reports "Google authorization required" (or `data/oauth_pending.json` on `main`
   has a waiting request), print the output of `python -m shorts.ytauth banner` prominently in the chat (the 🔐 message with the tappable link) - never the token/secret. The owner taps the link, Allow, then
   "Submit new issue"; `oauth-callback.yml` stores the credentials and uploads the queue. Do not ask for terminal commands; quota/scope/rate/5xx errors are NOT authorization problems.

15. **Learnings loop** (owner instruction, 24 Nov 2026; `strategy/learnings.md`): before every topic decision read `strategy/learnings.md`, run `python -m shorts.channel_trends summary` and `... trending`, apply the Rules, record
   `Learning applied:` in `research_summary` and keep the file current with dated, honest evidence. Hindi videos (when produced) follow the same vox look: every on-screen string via `vox.L(ctx, en, hi)` / `T[ctx.lang]`.

16. **6 uploads a day (quota), 10 when the quota is raised** (owner instruction, 24 Nov 2026; the current target is in `strategy/learnings.md` "DECISION", daily steps in `shorts/DAILY_RUN.md`): 3 Short topics x EN+HI per day, the families chosen by the patterns brief (rule 19). **Documentary days** (owner request, 26 Nov 2026):
   Sunday, plus Wednesday from 9 Dec 2026 - each is 2 Short topics + one search-led 6-8 minute long-form (EN+HI) built on a winning Short topic, because only long-form watch time counts toward the hours requirement. **The Horror & Suspense niche was dropped on 26 Nov 2026** (owner decision): no code-made story Shorts (the one horror Short a day is Videosly's, rule 22);
   the third family is Mind & Body (Brain & Psychology / Human Body: why your body or mind does X, concepts only, never medical advice). **Myth Busters** (owner request, 26 Nov 2026) is a standing fourth family (`niche: "Myth Busters"`, family `myth`, `shorts/niches.py`): a popular belief that is wrong, stated in the first seconds and busted with the real mechanism, only settled science/history with two sources, never health/medical/finance/legal advice or religion/community beliefs; until it has 3 videos of data the patterns brief gives it the explore slot, so one Short a day is a myth buster. **Full-screen art** (owner request, 26 Nov 2026): new packs set `"stage": "full"` in `shots.json` and use `Beat.backdrop(...)` (a full-bleed scene backdrop behind the caption and presenter) instead of the paper card; `silent_space_vox` is the example. Quality over quantity: ship fewer rather than rush; leave nothing unmerged or unuploaded (the queue is flushed 3x a day).

17. **The goal is growth and monetization** (owner instruction, 24 Nov 2026; `strategy/monetization.md`): everything Claude generates, publishes or changes must serve the goal of subscribers and watch time that qualify the channel
   for the YouTube Partner Program, safely (no template-like mass-produced videos, no off-putting content, no sensitive-topic personas). Every plan's `research_summary` has a `Growth:` line (lever pulled + policy check), the channel
   check includes the `monetization` scoreboard (`python -m shorts.channel_trends summary`) and the computed Partner Program eligibility (fan-funding and ads tier % met, in `python -m shorts.runbrief` and the weekly report; goals in `strategy/monetization.md`), and when a choice trades quantity for quality or policy safety, choose safety.

18. **Milestones and the weekend progress report** (owner instruction, 24 Nov 2026; `strategy/milestones.json`, `shorts/progress.py`, workflow `weekly-report.yml`): the ladders (subscribers, public watch hours, Shorts views, best video, subscribers per
   1,000 views, Shorts viewed %, upload streak) are tracked automatically; every Sunday 21:00 IST the workflow refreshes the numbers, writes `reports/progress-<date>.md` + `reports/latest.md` and opens a GitHub issue with the report (phone
   notification). The Sunday daily run reads `reports/latest.md`, shows its Milestones and Next-week sections in the final message and applies "Next week" to the following week's plan. Never estimate a number the APIs did not return (n/a).

19. **Growth plan + follow the patterns** (owner request, 24-26 Nov 2026; `strategy/growth-plan.md`, `shorts/patterns.py`): the channel will not be monetized by volume alone. Every day, with NO waiting period, the topic slots follow what is getting views: `python3 -m shorts.runbrief` prints the patterns digest and
   RECOMMENDED SLOTS (family ranking by views per day shrunk by sample size, one explore slot, Part 2 candidates >= 2x the median); the daily run follows them and overrides only with a stated reason. Every video carries the conversion toolkit (series promise in the first 20 s, series name, pinned comment answering `next_video`,
   the one-tap subscribe link the pipeline adds); long-form (the only watch time toward the hours requirement) is built on winning Short topics. Small samples are labelled; one viral video never decides alone.

20. **Free SEO research** (owner request, 24 Nov 2026; `shorts/seo.py`, workflow `seo-research.yml`): for every candidate topic dispatch `seo-research.yml` with the topic phrased as people would search it (up to 6 queries separated by `|`; use `hl=hi gl=IN` for the Hindi phrasing), then read
   `data/seo/latest.json` (autocomplete phrases, outlier videos, title/length patterns). Put the best autocomplete phrase in the title and tags, copy what the outliers do in their first seconds, and record the winning phrase in `Gap:`. The channel check also reads `search_terms` (the searches that
   brought viewers to our videos, from the Analytics API). Public metadata only, low volume; the endpoints are unofficial, so a failure means "SEO data NOT AVAILABLE", never an invented number.

21. **Token-lean runs** (owner request, 25 Nov 2026): each daily run is a fresh session (cost = calls x context size). Start with `python3 -m shorts.runbrief`, follow `shorts/DAILY_RUN.md`, write packs on `generated_animations/shared/packkit.py`, preview with `python3 -m generated_animations.authoring.preview`,
   dispatch the day's plans ONCE with `daily-batch.yml`, batch commands and filter outputs. Quality steps (research, claim checks, frame inspection, bespoke animation) never shrink.

22. **Videosly Shorts: horror "Quiet Dark" + mystery/crime "The Fair Clue", 1 of each a day** (owner requests, 27-28 Nov 2026; `shorts/VIDEOSLY_HORROR_TASK.md`, `shorts/videosly.py`): the only horror content. Since 28 Nov 2026 the Videosly connector accepts only a COMPOSITION, so Claude writes the story (skills `horror-story` / `short-mystery` + `dopamine-storyteller`, check with `python3 -m shorts.videosly check-comp`) and Videosly draws the pictures,
   records the voice (horror: mysterious male voice) and renders; Claude then writes the title/description/tags and posts with `videosly_post_video` (privacy `private` by default, rule 6; `VIDEOSLY_PRIVACY` changes it; `aiGenerated` stays true). Everything invented and labelled fiction: bloodless, no child in danger, no real person, brand or place, never repeated, no real crimes (no `case-file`). History in `data/videosly/history.json`. If the connector is missing or refuses, skip the step and say so; never fake a result. Judge both series on their own numbers after a week. **Channel routing (owner decision, 2 Dec 2026):** these story videos (horror, mystery, crime) are posted to the ScaryStories channel (Videosly channelId `15V08WE42Qqa`), never to CuriousLoop; CuriousLoop keeps explainers, what-if, myth and other topics (details in `shorts/VIDEOSLY_HORROR_TASK.md`).

23. **Dopamine storytelling skill** (owner instruction, 28 Nov 2026; `.claude/skills/dopamine-storyteller/SKILL.md`): every narration (Shorts, documentaries, Myth Busters, Videosly horror topics and stories) is built with its five stages - pattern-interrupt hook, open loop, escalating stakes with micro-loops, reversal, earned payoff - and the plan's `research_summary` records `Hooks:` (3 variations + pick) and `Loops:` (primary loop, reversal, payoff).
24. **Line-art story Shorts** (owner request, 28 Nov 2026; `lineart/AUTHORING.md`, `shorts/lineart/`, `.claude/skills/line-art-animation/`, research `strategy/research/lineart-format.md`): ink-on-paper SVG animation (library by JDhruv14/line-art-animation, MIT) with a scene Claude writes per story in `lineart/scenes/<id>/` (never reuse a scene, rule 10 and YouTube's inauthentic-content rule),
   invented stories labelled as stories, EN+HI, written with the dopamine-storyteller skill. **Channel (2 Dec 2026): line-art stories upload to ScaryStories** (`LINEART_CHANNEL`, own sign-in: `daily-shorts.yml` format `ytauth` with `yt_channel` = `scary`; see `docs/oauth-mobile.md`). Tuesday, Thursday and Saturday the explore slot is a line-art story (workflow `daily-shorts.yml` / `daily-batch.yml` with `format` = `lineart`; `python3 -m shorts.runbrief` says when). Commit only the new scene folder (rule 7). Judge the format after 6 videos on its own numbers; the evidence for it is thin (see the research file), so it is a test.

25. **Curiosity-first format test** (owner request, 28 Nov 2026; `strategy/experiments/curiosity-test.md`, `shorts/experiments.py`): do not raise volume; run a controlled test first. One Short a day (the slot the brief names) sets `"format_test": "curiosity"`: 25-40 s, opens on the most interesting fact or question, a visible change in the first 2 seconds, the answer with no intro scene. The rest stay control. After 6 test videos apply the decision rule (viewed %, views/day) and record it in `strategy/learnings.md`. Every Short, both arms: first sentence = the most interesting fact or question, something changes on screen in the first 2 seconds. **Retention-focused script** (owner request, 29 Nov 2026): the test plan sets `answer_scene`; the MAIN answer ends before second 22 (validator estimate; the render logs the real second as `answer_at`).
26. **Distinct animation for every topic** (owner request, 29 Nov 2026; `generated_animations/AUTHORING.md` "Distinct animation", reference `scenes/grammar_demo/`): no re-skinned skeleton. Each new pack picks its own film grammar from the topic, with at least one continuous camera move (`Shot(...).world(..., keys)`), mixed shot lengths, two or more label devices (tape on at most half the beats), and no beat recipe on more than half the beats. `python3 -m generated_animations.authoring.distinct <pack>` must say OK (the plan validator enforces it for new packs; packs before 29 Nov are grandfathered).

27. **[SUPERSEDED 5 Dec 2026 by rule 32] Anidoodle chalkboard format for ALL explainer videos** (owner request, 3 Dec 2026; `anidoodle/AUTHORING.md`, `shorts/anidoodle/`, `anidoodle/chalklib/chalk.ts`, engine alexgreensh/anidoodle Apache-2.0 pinned in `anidoodle/ENGINE_PIN`): from 4 Dec 2026 every Short and documentary Short of CuriousLoop (tech, space, mind and body, myth busters, what-if) is a CHALKBOARD FILM Claude writes as code in `anidoodle/films/<id>/film.ts`
   (`animation_pack` = `<id>`, both languages; every string via `k.L("English", "हिन्दी")`), instead of a Manim vox pack. Rules 10, 13 and 26 (author the animation of every video, vox look, distinct animation) are now satisfied by the film: each film is its own composition. The plan validator checks films (`python3 -m shorts.plan validate`), `python3 -m shorts.anidoodle.preview plan.json --lang en|hi` makes a contact sheet to inspect, and the batch is dispatched with `daily-batch.yml` `format` = `anidoodle` (workflow `daily-shorts.yml` renders with the pinned engine, then the usual voice, captions, music, closing line, thumbnail and private upload to CuriousLoop). Story formats (line-art, Videosly) are unchanged and go to ScaryStories. The vox look and vox packs are retired (rule 30): there is no fallback to them; if a film cannot be made, ship fewer videos.

28. **Hindi is written natively, not translated** (owner request, 3 Dec 2026; `strategy/story-craft.md` "Hindi is written, not translated"): the `hindi` block of every plan (narration scenes, title, hook, description, tags, pinned comment, on-screen `k.L` strings) is composed fresh for the Hindi viewer from the same facts, scene order and picture - never converted sentence by sentence from the English. Everyday spoken Hindi, short sentences, natural Indian reference points where true, Devanagari only and numbers as words (the Hindi voice glitches on Latin letters and digits); the validator (`shorts.plan._hindi_voice_problems`) flags Latin letters, digits, symbols and sentences over 22 words. Run the Hindi SEO query (`hl=hi gl=IN`) for the Hindi title and tags.

29. **[SUPERSEDED 5 Dec 2026 by rule 32] Every video is new: its own animation, its own figures, a growing library** (owner direction, 3 Dec 2026, refined 4 Dec 2026; `anidoodle/AUTHORING.md` "Variety inside the chalkboard", `anidoodle/LIBRARY.md`): the videos must never look the same twice. For every video Claude designs the animation AND the figures/props from scratch for the topic (code-drawn in chalk, no image generator, no re-skinned skeleton),
   varying composition, layout, characters, props, camera/label devices and the order of reveals - always on the CHALKBOARD (rules 27 and 31). Each film declares `// LOOK: chalkboard` (the validator requires it).
   With every video Claude also BUILDS THE LIBRARY: at least one new reusable chalk element (figure, prop, label device, diagram helper) is added to `anidoodle/chalklib/` (e.g. `chalkfig.ts`) and indexed in `anidoodle/LIBRARY.md`, committed with the film (rule 7). From 4 Dec 2026 all explainers follow this (it extends rule 27); story formats (rule 22, 24) are unchanged.

30. **The vox style is dropped completely** (owner decision, 4 Dec 2026: "not looking good"): no new vox packs and no vox look, ever; rule 13 is retired and the vox-pack fallback is gone. Every explainer is an anidoodle film in its own look (rules 27 and 29); the plan validator rejects any `animation_pack` that is not an anidoodle film. Old packs stay in the repo only as history.

31. **[SUPERSEDED 5 Dec 2026 by rule 32 - Paper UI] Chalkboard is the ONLY look** (owner decisions, 4 Dec 2026): the pixel, stickman-ink, painted and vox looks are dropped completely (no `pixel.ts`, `stick.ts`, `paint.ts`, no custom-look films); every explainer is a plain anidoodle chalkboard film. Variety (rule 29) comes from each film's own composition, figures and props, not from other looks. Old videos made in the dropped looks stay on the channel; their code is gone.

32. **PAPER UI is the look of EVERY explainer, Shorts AND documentaries** (owner choice, 5 Dec 2026; `shorts/paperui/`, `shorts/DAILY_RUN.md` "FORMAT", workflow `daily-shorts.yml` formats `paperui` and `paperui-documentary`, via `daily-batch.yml`): warm cream paper, dark app-window cards, big spring-in headlines and a word-by-word caption pill with the key word in terracotta, drawn in code by
   `shorts/paperui/scene.html` in headless Chromium (patterned on the reference reels the owner shared from Google Drive; the licensed Blizmatt system itself is NOT in this repo and none of its code or styles is copied). It replaces the chalkboard films (rules 27, 29, 31 are history, as are vox packs, rules 10, 13, 26, 30): from 6 Dec 2026 NOTHING is authored per video - plans set `animation_pack` = `paperui` and give every content scene a `graphic` (kinds in `shorts/DAILY_RUN.md`), the plan validator checks it, the daily run commits nothing for the picture
   (rule 7's film commit no longer applies) and dispatches `daily-batch.yml` with `format` = `paperui` (Short) or `paperui-documentary` (documentary plan schema, 1920x1080, chapter chips). Voices stay strict (rule 9), Hindi is written natively (rule 28), the closing line is added automatically (rule 8). Story formats (rules 22, 24) are unchanged. Variety comes from the mix of graphic kinds, props and headlines, not from new code per video; improving the look means editing `shorts/paperui/scene.html` in an interactive branch + PR.

33. **Spaced releases, not a burst** (owner request, 5 Dec 2026; `shorts/schedule.py`): the day's six uploads must not go public in one minute (bulk posting looks like spam and the videos compete in the feed). When `YT_PRIVACY` is `public`, `shorts.upload` uploads each video as private with YouTube's `publishAt` set to the next free slot (`YT_SCHEDULE`: `waking` 08:00 11:00 14:00 17:00 20:00 22:30 IST by default, `even` every 4 hours, `off`),
   tracked in `data/upload_slots.json`. Private and unlisted uploads are NEVER scheduled (rule 6 stays: a private video stays private). Videosly story posts to ScaryStories use `scheduledAt` from `python3 -m shorts.schedule next scary` when their privacy is public.

## Quick commands

```bash
python -m shorts.niches recent                       # researched queue, follow-ups, recent topics
python -m shorts.strategy queue                      # what is open today
python -m shorts.plan validate plan.json             # whiteboard Short plan (also checks the strategy fields)
python -m shorts.plan validate-doc plan.json         # documentary plan
python -m shorts.paperui.run --plan-file plan.json --validate-only   # Paper UI Short (add --documentary for a documentary)
python -m shorts.director.run --manifest-file m.json --validate-only
python -m shorts.director.thumbnail --manifest-file m.json --lang en --out t.jpg
```

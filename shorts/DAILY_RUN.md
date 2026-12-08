# Daily run guide (token-lean; the scheduled task points here)

**ENGLISH ONLY (rule 40, 7 Dec 2026): write the `english` block only, no `hindi` block, no Hindi SEO or hooks; dispatch with `langs` = `en` (the default). Every mention of EN+HI twins below is history unless the owner restores Hindi.**

Goal of everything: subscribers and watch time toward monetization, safely (CLAUDE.md rules 17-19, `strategy/monetization.md`). Details live in the files named below: open one only when you need it, by line range (`sed -n`), never whole.

## 0. One command first
`python3 -m shorts.runbrief` prints the whole morning brief: today's plan, auth banner (show it if present, rule 14), queue, the generated `Channel check:` line, scoreboard, milestones, trending, SEO data age, recent topics, the researched
queue and the learnings rules. Do not run the individual channel/progress/niches commands again, and do not read learnings/monetization/growth files in full (the brief carries what you need).

## 1. Topics: follow what the views say (no waiting period)
The brief's **RECOMMENDED SLOTS TODAY** (from `shorts.patterns`: families tech / space+nature / mind+body / story, ranked by views per day, shrunk by sample size, plus ONE explore slot for the least-sampled family) decide the families of today's three topics. Override one only with a stated
reason in `Growth:` (a timely hook, a series follow-up). **Part 2 candidates** (>= 2x the channel median) get a follow-up topic from their saved follow_ups before anything else. Respect the guards: the day's videos differ in structure and angle (anti-template); no health/medical advice (Mind & Body topics explain mechanisms only); no story/horror Shorts (niche dropped 26 Nov 2026). Documentary days (Sunday, plus Wednesday from 9 Dec): 2 Short topics + one 6-8 min search-led long-form on a winning Short topic (chapters, each paying off a question), each EN+HI; target 6 Short uploads a day otherwise (3 x EN+HI; 10 only if learnings.md says so). Prefer a **researched queue entry** of the chosen family (read its dossier, re-verify only `recheck` items); the timely slot is fresh research. Also read the
language, length and title-shape lines: write the hook and title in the shapes that score, and keep Hindi/English parity (both languages are always produced).

## 2. Research (only what the dossier lacks)
**Viral Shorts first (rule 34):** the brief's "Viral Shorts (last 7 days)" block lists what is getting views right now in English and Hindi (refreshed daily at 02:25 UTC by `viral-research.yml`, free). Choose and package the day's topics with it (title shape, hook type, length, share trigger; `strategy/learnings.md` Rule 9) and record a `Viral:` line in every `research_summary`. If it says NOT AVAILABLE, write `Viral: NOT AVAILABLE (<reason>)`; never invent numbers. To refresh by hand: dispatch `viral-research.yml`. The same block lists the **watched channels** (`strategy/viral-channels.json`: study channels such as StudyIQ, Khan GS Research Centre and Physics Wallah, Hindi and English science channels, explainer channels): their newest videos that are taking off are TOPIC signals for what Indian learners want explained (geography, science, economy, history, how things work). Use the topics, never the titles or scripts; skip anything political or exam-prep-only (current-affairs lists, UPSC tips). Before writing hooks, read the last section of `strategy/research/channel-storytelling-2026-12-05.md` (how these channels write and engage; learnings Rule 10). Add or remove channels by editing that file. Kinds: study, science (Hindi/English), explainer, shorts-viral, wildlife (National Geographic, Nat Geo Wild, BBC Earth ...), podcast (Raj Shamani, Nikhil Kamath ...) and `mythology` (Devdutt Pattanaik, Amish Tripathi): **mythology** follows `strategy/mythology-policy.md` (rule 36): niche `Mythology & Stories`, named source texts, `Mythology:`, `Variants:` and `Sensitivities:` lines in `research_summary`, attribution in the narration, no deity imagery, and the first mythology videos upload PRIVATE for the owner's review (never auto-published). Wildlife and podcast channels feed topics (animal behaviour mechanisms, human-interest questions) the same way as the others.
Web-search the facts; Claims table (two sources per number, status VERIFIED / PARTIALLY VERIFIED / FICTIONAL ASSUMPTION / UNVERIFIED), Gap line. SEO: dispatch `seo-research.yml` (queries separated by `|`, phrased as a viewer types; a second run `hl=hi gl=IN`), `git pull`,
read `data/seo/latest.json` (best autocomplete phrase -> title + first tag; outliers -> copy hooks and length, not wording).

## 3. Plan JSON (one per topic, english + hindi in the same file)
Fields as `shorts/sample_plan.json`. research_summary has Candidates, Titles, Thumbnails, Hooks, `Claims:`, `Gap:`, `Channel check:` (paste the generated line, then what you changed), `Learning applied:`, `Growth:`. Scene 1 hook, scene 2 intro (Shorts <= 22 words),
thumbnail_question, title <= 65, 5-8 tags, 2-3 hashtags, >= 3 question scenes (one in the first two), >= 4 graphic kinds; Short 100-112 words EN (validator 100-142), Hindi 85-125; Hindi headline <= 28 characters; mood one of calm/upbeat/dramatic/inspiring/mysterious.
`python3 -m shorts.plan validate <file>` must be clean.

## FORMAT (owner choice, 5 Dec 2026, CLAUDE.md rule 32): every explainer is a PAPER UI video, Shorts AND documentaries
Nothing is authored per video any more: set `animation_pack` = `paperui` in both language blocks and give EVERY content scene a `graphic` (the picture is drawn from it by `shorts/paperui/scene.html`): `title`/`keyword` = icon card (prop + caption), `stat` = a counting ring (headline = the number, e.g. "33%"),
`steps`/`flow`/`build`/`cycle` = numbered rows (2-4 items), `compare`/`race` = two panels (items + 2 values), `bars` = 2-4 bars (items + values), `chat` = message bubbles, `quiz` = question + options (+ `answer`), `myth` = items [myth, truth]. Documentary-style cards (5 Dec 2026): `timeline` = 3-5 events written 'When|What' drawn along a line, `map` = a schematic world map with the countries in `caption` (English names, comma separated) highlighted and up to 5 markers 'Label|longitude|latitude' joined by a route (`values` = optional view box [west, south, east, north]); every graphic may carry `source` (max 40 characters, shown as a 'Source: ...' tag): put the source on every card that shows a number, a date or a place. Scene 1 may have no graphic (a crowd-of-voices hook card shows `hook_text`; set the scene `keyword` as the callout).
Use a different mix of kinds in each video, a new prop per card, and a visible change every 3-4 s (the validator wants >= 4 kinds). Headlines <= 28 characters (they are shown huge); Hindi headlines natively written (rule 28).
Check: `python3 -m shorts.plan validate plan.json` (clean) and, if you want to see it, `python3 -m shorts.paperui.run --plan-file plan.json --validate-only`. There is NO film to write, no pack to commit and no library to grow: the daily run commits nothing for the picture.
Dispatch the day's plans ONCE with `daily-batch.yml`, `format` = `paperui` (Shorts) or `paperui-documentary` (documentary plan schema, 1920x1080, chapters shown as chips). Story formats (line-art, Videosly) are unchanged and go to ScaryStories.
The chalkboard films (anidoodle) and vox packs are RETIRED history (rules 27-31 superseded by rule 32); do not write new ones. If a topic cannot be drawn with these cards, say why and ship fewer videos.
**HINDI (rule 28): write the `hindi` block natively, not as a translation** (own hook phrasing, spoken Hindi, Devanagari only, numbers as words in the narration, short sentences; see strategy/story-craft.md). Same facts, same scene count, same graphic kinds.

## FORMAT (owner decision, 8 Dec 2026, CLAUDE.md rule 43): EVERY video is made in VideoExpress; claymation is REMOVED
The clay engine (rule 39) no longer exists in the repository and nothing is authored as code per video. Each topic of the day (the 3 educational ones from `python3 -m shorts.edu plan --slots 3`, plus the StorySutra story) becomes a **storyboard job** (6 scenes x 10 s = 1 minute: `image_prompt`, `video_prompt`, `narration`, `upload`, and for explainers `research`): follow `shorts/videoexpress/STORYBOARD.md` completely.
1. Research as usual (steps 0-2 above), then write one job file per topic in `/tmp`, e.g. `job1.json`, validate each with `python3 -m shorts.videoexpress validate job1.json`. Educational jobs: `kind` explainer, `channel` main; the story: `kind` story, `channel` storybook.
2. Commit nothing. Dispatch `videoexpress.yml` ONCE: `jobs_json` = ONE compact JSON ARRAY with the day's jobs (the three educational ones and the story, about 8 KB each), `dry_run` false, `publish` true, `channel` empty (each job's own `channel` decides: main = CuriousLoop, storybook = StorySutra). The run makes them one after another with one sign-in (about 10-20 minutes each, up to ~1.5 hours) and publishes each; wait with ONE Monitor loop. (`python3 -m shorts.videoexpress validate` first, for every job.)
3. Read each run's job log for the `PUBLISH RESULT` line (video id, scheduled slot or why queued), fetch the branch `videoexpress-out`, look at the contact frames of each video and say honestly what is wrong (character drift, duplicated animals, narration missing). The upload record goes to `data/videoexpress/history.json` automatically.
4. If VideoExpress is blocked (sign-in, credits, site change) ship that topic as `paperui` (rule 32 fallback via `daily-batch.yml`) and say so. Documentaries (a fortnightly Sunday) stay `paperui-documentary` until VideoExpress supports long-form (it makes 10 s clips: a 7-minute documentary would be about 40 scenes; not built yet).
Hindi is not produced (rule 40).

## 4. (RETIRED 4 Dec 2026, rule 30) Vox packs are gone: write an anidoodle film (see FORMAT CHANGE and VARIETY + LIBRARY above). The text below is historical and must not be followed.
`generated_animations/scenes/<id>/`: `shots.json` {"topic","look":"vox","shots":[{"module","scenes":[..]}]}, `scene_NNN.py` modules, `__init__.py`. Start every scene module with
`from generated_animations.shared.packkit import *` (Beat helpers, figure/phone/plane..., vox, level/show/window). Wrap each beat in its own function (`def beat0(b): ...; beat0(B[0])`), bilingual text via `vox.L(ctx, "EN", "हिन्दी")`, motion tied to `ctx.elapsed()`
(always `b.live`/`b.mover`), fade with the beat, stage inside about +-3.2 x / -2.6..+2.9 y for Shorts. Patterns: `generated_animations/scenes/phone_prox_vox/`, `bh_fall_vox/`, `last_train_vox/`.
**Distinct animation (rule 26, 29 Nov 2026):** design the pack's own film grammar BEFORE coding (AUTHORING.md "Distinct animation"): at least one
continuous camera move (`Shot(ctx, n).world(make, keys)`), mixed shot lengths (a one-scene punch, a long one-take), two or more label devices
(tape / `callout` / `counter` / text, tape on at most half the beats), no beat recipe on more than half the beats. Reference: `scenes/grammar_demo/`.
`python3 -m generated_animations.authoring.distinct <id>` must say OK (the plan validator runs it too).
Then `python3 -m generated_animations scan <id>`; preview EN **and** HI: `python3 -m generated_animations.authoring.preview <plan.json> --lang en` (and `--lang hi`), open each printed sheet PNG ONCE, fix overlaps/clipping/dead moments, re-render only if you changed something.

## 5. Publish (cheap path)
Nothing to commit for the picture (rule 32). ONE dispatch: `daily-batch.yml` with `plans_json` = a JSON array of the day's plans (compact), `langs` "en,hi" and `format` `paperui` (documentary: `paperui-documentary`). It renders and uploads them one after the
other with no polling by you. Wait with ONE Monitor loop on that run, then read the line starting `BATCH_RESULT` in its job log (uploaded URLs or why queued; quotaExceeded is not an authorization problem).

**Spaced releases (rule 33):** nothing to do in the run: with `YT_PRIVACY=public` the uploader schedules each video at the next slot (`python3 -m shorts.schedule slots` lists them); private uploads stay private. If you post a public Videosly story, pass `scheduledAt` from `python3 -m shorts.schedule next scary`.

## 6. Token discipline (cost = calls x context size)
Batch independent steps into one Bash call; filter every output (`head`, `jq`, `grep`); poll with Monitor, never repeated checks; one image read per contact sheet; do not re-read files already in context; do not paste large JSON back into the chat.
Quality never drops: research depth, claim checks, frame inspection and bespoke animation are not optional.

## 6b. Clean up (rule 41)
As the LAST step after every video generation run `python3 -m shorts.cleanup --outputs` (add `--dry-run` to list first): it removes untracked render leftovers (`output_*`, `work`, `__pycache__`, dry-run copies in `videos/<date>/`) and never touches tracked files. Then `git status --short` must be empty.

## 6c. StorySutra story video (owner request, 8 Dec 2026, CLAUDE.md rule 42): one a day, made in VideoExpress
After the explainers are dispatched, research ONE story for the StorySutra channel and follow `shorts/videoexpress/STORYBOARD.md` ("The daily research -> StorySutra video"): new story, new characters (generated from the prompts), 6 scenes x 10 s with narration, `upload` block, validate (`python3 -m shorts.videoexpress validate job.json`), dispatch `videoexpress.yml` (`job_json`, `dry_run` false, `publish` true, `channel` storybook) once, check the result's frames. It runs about 10-20 minutes and does not use the clay runners. If VideoExpress is blocked (sign-in, credits), skip it and say so in the summary; never fake a result.

## 7. Final summary
Channel check + scoreboard + milestones and what you changed because of them; per topic: niche, score, runner-up, title, pack id, Growth lever, EN/HI uploaded or queued; Sunday: the documentary; how many of the day's uploads happened and why any are missing; any authorization banner.

## Story craft (26 Nov 2026)

Before writing narration read `strategy/story-craft.md` (hook killers, BUT/THEREFORE beats, open loops, specificity, banned AI tells). After writing a plan run `python3 -m shorts.storycheck plan.json` (advisory) and fix what it flags.
Also follow `.claude/skills/dopamine-storyteller/SKILL.md` (28 Nov 2026): 3 hook variations then the pick, a primary open loop, micro-loops every 2-3 scenes, a reversal at the midpoint, an earned payoff; note `Hooks:` and `Loops:` in `research_summary`. Same for the Videosly horror topic and story.

## Prepared topic for 27 Nov 2026 (owner request, 26 Nov)
Slot 1 (space+nature) is READY: plan `strategy/prepared/2026-11-27-silent-space.json` ("Why Is There No Sound in Space?", validated, claims verified, EN+HI) and the committed pack
`generated_animations/scenes/silent_space_vox/` (2D cartoon astronaut from `shared/cartoon.py` in the vox look, previews inspected in EN and HI). Do not rewrite it: re-check the Gap with
`seo-research.yml` (title phrase 'why is there no sound in space'), update `Channel check:` with the morning numbers, then dispatch it with `daily-batch.yml` first, and research slots 2 and 3 as usual. The
`cartoon.astro/ear/eye_icon` helpers are available to every new pack (2D cartoon character look, same render time as other vox packs).

## Myth Busters and full-screen art (26 Nov 2026)
The patterns brief now lists a `myth` family (niche "Myth Busters", examples in `shorts/niches.py`); with no data yet it is the explore slot, so one of the three Shorts each day is a myth buster: hook = the belief
stated as a fact ("You only use 10% of your brain."), turn in scene 3 ("That's false."), the real mechanism in the middle, the reframe at the end. Two sources per claim, status VERIFIED, never health/finance/legal advice.
New packs paint the whole screen: `"stage": "full"` in `shots.json` and `b.backdrop(top, bottom)` per beat (see `silent_space_vox`); art zone is local y -4.8..+4.8, x +-4.4 around `b.C`; keep key art above the caption pill.

Direct pushes to main are allowed by `.claude/settings.json` (owner request, 27 Nov 2026); scheduled runs still commit only new pack folders (rule 7).

## Videosly Shorts: horror + mystery (27-28 Nov 2026, rule 22)
Do this FIRST in every daily run (25-70 minutes to generate and render, so it overlaps with the batch): follow `shorts/VIDEOSLY_HORROR_TASK.md` - write one horror ("Quiet Dark") and one mystery ("The Fair Clue") composition with the dopamine-storyteller skill, `python3 -m shorts.videosly check-comp`, `videosly_generate_video`, then title/description/tags and `videosly_post_video`.
They are on top of the day's Shorts (Videosly posts through its own connection, not our YouTube quota; 2 YouTube posts a day max on Videosly). Report both in the final summary.

## Line-art story Shorts (28 Nov 2026, rule 24)
Tuesday, Thursday and Saturday the explore slot (slot 3) is a line-art story Short instead of a myth buster (the brief prints `LINE-ART STORY TODAY` and a prepared plan if one is waiting). Same upload total: it is one of the day's 3 Short topics, EN+HI.
Prepared plan ready: dispatch it as it is (re-check the title). Otherwise write a NEW invented story with `.claude/skills/dopamine-storyteller` and a NEW scene `lineart/scenes/<id>/` (copy `scenes/ash_lane/`, rewrite place, character and action; never reuse a finished scene), follow `lineart/AUTHORING.md` (typecheck, `--validate-only`, inspect frames at the key beats), commit ONLY the new scene folder (rule 7), then dispatch `daily-batch.yml` with `format` = `lineart`
(one plan per dispatch; the other two Shorts go in their own batch with the usual format). Rendering takes about 7 minutes per language. After 6 line-art videos compare views/day and average viewed % with the channel median and record the verdict in `strategy/learnings.md`.

## Curiosity-first test (28 Nov 2026, rule 25)
Volume stays the same. For the next 6 Short topics the brief names one slot a day as the test arm: that plan sets `"format_test": "curiosity"` (25-40 s, 60-85 EN / 50-78 HI words, 4-7 scenes, scene 1 = the most interesting fact or question in 12 words or fewer, NO intro scene, ends on a question) and its pack puts art on screen from frame 0 (`b.t0 = 0.0` in the first beat) with a VISIBLE change in the first 2 seconds. The test plan also sets `answer_scene` (each language): the 1-based scene that gives the MAIN answer, which must end before second 22 (the validator estimates it; the render logs the real second and stores it in the history as `answer_at`). Everything else is unchanged. Details, metrics and the decision rule: `strategy/experiments/curiosity-test.md`; log each test video there.
For EVERY Short (both arms): the first sentence is the most interesting fact or question (never setup), and something on screen changes in the first 2 seconds.

## Educational mix (rule 38, 6 Dec 2026) - EDUCATION FIRST from 7 Dec 2026: the day's 3 Short topics come from this mix, one slot is always WISDOM (lesson-to-remember takeaway in `edu.wisdom`)
Before choosing topics run `python3 -m shorts.edu plan --date <today> --slots 3` (3 topics x EN+HI is what the upload quota carries; 5 only when the quota is raised), add `--trend-domains` from the viral digest. Every plan carries an `edu` block; `python3 -m shorts.edu check plan.json` must say OK; sensitive domains are review-gated (private). After upload: `python3 -m shorts.edu record plan.json --video-id ID`. Details: skill `edu-studio`.

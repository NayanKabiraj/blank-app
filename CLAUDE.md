# Instructions for Claude in this repository

This repository runs a faceless YouTube channel group (CuriousLoop explainers, StorySutra stories, ScaryStories horror). **Claude researches and writes; every video is made in VideoExpress** (a signed-in
browser session driven by `shorts/videoexpress/`, workflow `videoexpress.yml`); the repository's own narrator voice and music are mixed in, and the workflow publishes. All other video engines (whiteboard, Three.js, stock footage,
Paper UI, chalkboard, line art, claymation, storybook, cinematic 3D, generated animations) were removed on 9 Dec 2026; they stay in git history only.

## Always

1. **Follow the `video-strategy` skill** (`.claude/skills/video-strategy/SKILL.md`) for every video and topic decision: the viewer journey, research before writing, packaging (title + thumbnail) before story, retention design, the quality gate,
   the audience growth loop. Commands: `RESEARCH <topic>`, `BUILD <topic>`, `OPTIMIZE <video>`, `VARIANTS <video>`.
2. **Task files**: `shorts/DAILY_RUN.md` (the daily run, start here), `shorts/videoexpress/STORYBOARD.md` (how every video is made), `shorts/WEEKLY_RESEARCH.md` (weekly research run), `shorts/VIDEOSLY_HORROR_TASK.md` (horror and mystery Shorts).
3. **Start from what is researched**: `python -m shorts.niches recent` shows the researched queue (`strategy/research-queue.json`), open follow-ups and recent videos; `data/videoexpress/history.json` lists what VideoExpress made. Never repeat a topic.
4. **Never fabricate** metrics, competitor analytics, sources, commands run, tests run, render success, URLs or API responses. Unavailable data is `NOT PUBLICLY VERIFIABLE`; fiction is labelled fiction. Verify facts from reliable sources
   (status: VERIFIED / PARTIALLY VERIFIED / FICTIONAL ASSUMPTION / UNVERIFIED; VERIFIED only from pages actually opened).
5. **Reuse the repository**: search before building; do not rebuild a working pipeline, duplicate a component or touch unrelated files. Never say something works unless it was actually tested.
6. **Uploads are PUBLIC** (owner instruction, 5 Dec 2026): the workflows set `YT_PRIVACY: public` and `shorts/config.py` defaults to public; to stop publishing change that line in `videoexpress.yml`, `flush-queue.yml` and `oauth-callback.yml` through a pull request.
   Spaced releases (rule 33) apply. Review-gated topics (rules 36, 38) are private. The Videosly posts keep their own `VIDEOSLY_PRIVACY`. Videos YouTube refuses wait in `videos/unpublished/` and upload first next time (`flush-queue.yml`).
7. **Scheduled tasks commit nothing**, except: the weekly research run may merge ONE pull request touching only `strategy/research-queue.json` and `strategy/research/`; the Videosly run may commit `data/videosly/history.json`; the `videoexpress.yml` and `flush-queue.yml` workflows
   commit their upload records (`data/`, `videos/unpublished/`). Interactive work goes on a branch and a pull request (direct pushes to `main` are allowed by `.claude/settings.json`).
8. **Every video ends with the closing line** (on the Videosly route it is the last narration segment) "Thanks for watching the video! Please like, share and subscribe to watch more interesting videos like this." The VideoExpress runner adds it automatically as a last 10 s clip spoken by the narrator (`"outro": false` disables it); never write it into narration.
9. **Narration** (owner choice 4 Dec 2026; **amended 10 Dec 2026**: from 11 Dec explainers and stories are 2D stick-figure films whose narrator, music and captions come from Videosly, see rule 45 and `shorts/videoexpress/STICK_VIDEOSLY.md`). The repository's own voice stays the fallback and for every video made with the old pipeline: Chatterbox "calm" (`shorts/tts.py`, installed on the runner by `videoexpress.yml`), strict, no other voice is ever mixed in (rollback only via `TTS_ENGINE=piper` / `EN_VOICE=edge:...`). The narration libraries
   (`shorts/tts.py`, `shorts/voicelab_more.py`, `shorts/voicelab_parler.py`, `videos/voicelab_more/`, `shorts/music.py`, `assets/music/`) are kept intact.
12. **Every video starts with a channel check and SEO rules**: `python -m shorts.channel_trends summary` (also in the brief); title <= 65 characters with the best search phrase, 5-8 tags, a description with the lesson; the validator checks the job.
14. **Google/YouTube sign-in is phone-first** (`docs/oauth-mobile.md`, `shorts/ytauth.py`, workflows `ytauth.yml` and `oauth-callback.yml`): when a run reports "Google authorization required" (or `data/oauth_pending.json` has a waiting request), print the output of
    `python -m shorts.ytauth banner` prominently in the chat (never the token/secret). The owner taps the link, Allow, then "Submit new issue"; the workflow stores the credentials. Quota/scope/rate/5xx errors are NOT authorization problems.
15. **Learnings loop** (`strategy/learnings.md`): before every topic decision read the brief's learnings, apply the Rules, record `Learning applied:` and keep the file current with dated, honest evidence.
16. **Uploads a day**: 3 educational videos (CuriousLoop; at most 2 a day through Videosly, a third uses the old pipeline) + 1 StorySutra story + 1 Village Kitchen Short on StorySutra (rule 46) (the YouTube Data API quota carries about 6 uploads: 1,600 units each); more only when `strategy/learnings.md` says so. Quality over quantity: ship fewer rather than rush.
17. **The goal is growth and monetization** (`strategy/monetization.md`): subscribers and watch time that qualify the channel for the YouTube Partner Program, safely (no template-like mass production, no off-putting content, no sensitive-topic personas). When a choice trades quantity for quality or policy safety, choose safety.
18. **Milestones and the weekend report** (`strategy/milestones.json`, `shorts/progress.py`, `weekly-report.yml`): refreshed every Sunday 21:00 IST into `reports/latest.md`; the Sunday run shows its Milestones and Next-week sections and applies "Next week". Never estimate a number the APIs did not return.
19. **Follow the patterns** (`shorts/patterns.py`): the brief's RECOMMENDED SLOTS and Part 2 candidates choose the angle; one viral video never decides alone; small samples are labelled.
20. **Free SEO research** (`shorts/seo.py`, `seo-research.yml`): dispatch it for every candidate topic phrased as people search it, read `data/seo/latest.json`; a failure means "SEO data NOT AVAILABLE", never an invented number.
21. **Token-lean runs**: start with `python3 -m shorts.runbrief`, follow `shorts/DAILY_RUN.md`, dispatch the day's jobs ONCE, batch commands, filter outputs. Quality steps never shrink.
22. **Videosly Shorts: horror "Quiet Dark" + mystery/crime "The Fair Clue"** (`shorts/VIDEOSLY_HORROR_TASK.md`, `shorts/videosly.py`): Claude writes the composition (skills `horror-story` / `short-mystery` + `dopamine-storyteller`, check with `python3 -m shorts.videosly check-comp`), Videosly draws, voices and renders, Claude posts to the
    ScaryStories channel (privacy `private` by default). Invented, bloodless, labelled fiction, never repeated. If the connector is missing or refuses (it needs the owner's authorization), skip and say so.
23. **Dopamine storytelling** (`.claude/skills/dopamine-storyteller/SKILL.md`): every narration has a pattern-interrupt hook, an open loop, escalating stakes, a reversal and an earned payoff.
25. **Curiosity-first test** (`strategy/experiments/curiosity-test.md`, `shorts/experiments.py`): 6 of 6 test videos exist; when each is at least 48 h old apply the decision rule and record it in `strategy/learnings.md`.
33. **Spaced releases, not a burst** (`shorts/schedule.py`): public uploads are made private with YouTube's `publishAt` at the next free slot (`YT_SCHEDULE`: `waking` 08:00 11:00 14:00 17:00 20:00 22:30 IST), tracked in `data/upload_slots.json`; private uploads are never scheduled.
34. **Daily viral research** (`shorts/viral.py`, `viral-research.yml`, `data/viral/latest.json`): shapes titles, hooks, length and a share trigger; record a `Viral:` line; copy the shape, never a title or script. Watched channels are topic signals only.
36. **Mythology policy** (`strategy/mythology-policy.md`, `shorts/mythology.py`): retell with named source texts and "in some tellings"; never judge, compare faiths, claim literal history, give worship or remedy advice, touch politics or show deity imagery; never inside Myth Busters.
    Review gate: mythology uploads PRIVATE until the owner lifts `REVIEW_FIRST` in `shorts/mythology.py` through a pull request.
38. **All-domain educational studio** (`shorts/edu/`, skill `edu-studio`, `tests/test_edu.py`): 30 domains, 15 formats, 4 levels; every video teaches one concept in six stages (the six scenes) and carries `research` (lesson + claims with statuses, two independent sources per fact);
    `python3 -m shorts.edu plan --slots 3` gives the day's mix, one slot is always WISDOM. EDUCATION FIRST: viral and pattern data choose the angle, never replace the lesson. Sensitive domains (health, food, finance, law, civics, religion and culture) get extra verification and upload PRIVATE until the owner approves.
40. **English only** (7 Dec 2026): no Hindi blocks, titles or SEO; `VIDEO_LANGS=en,hi` code paths remain for a future owner request.
41. **Keep the repository clean** (7 and 9 Dec 2026): after EVERY video generation run `python3 -m shorts.cleanup --outputs` (removes untracked render leftovers, `output_*`, `work`, `__pycache__`); render into `/tmp` or `output_*`, never commit scratch.
    **A published video is never kept in the repository** (owner instruction, 9 Dec 2026): `videoexpress.yml` deletes it after the upload and keeps only small QA sheets (`shorts/videoexpress/qa.py`) on `videoexpress-out`; unpublished samples may stay there as MP4 until replaced. If an MP4 is fetched anyway, afterwards `git reflog expire --expire=now --all && git prune --expire=now`. Never delete a whole dated video folder by hand.
42. **StorySutra story videos** (`shorts/videoexpress/STORYBOARD.md`): one story a day for the YouTube channel key `storybook` (StorySutra): a new story (public-domain fable, folk tale or invented, one lesson, never repeated) with NEW characters (1-3, each a fixed identity tag repeated word for word in every prompt; the site draws them from the prompts), written as a storyboard job (`kind` story).
43. **EVERY video is made in VideoExpress** (owner instruction, 8 Dec 2026; engines removed 9 Dec 2026): a storyboard job per video (6 scenes, `image_prompt`, `video_prompt`, `narration` 12-19 words, `label`, `transition`, `upload`; explainers also `kind` explainer, `channel` main, `research`),
    validated by `python3 -m shorts.videoexpress validate`, dispatched ONCE as `jobs_json` to `videoexpress.yml` with `publish` true. The form follows the owner's screenshots (Creative mode on, both enhance options on, Manual Video Length on per clip = narration length, Narration Video OFF because it needs the account's own audio),
    the clips are joined and the narrator's voice, ambient sound, music, subtitles and labels are mixed in by ffmpeg, scenes must differ in shot type, and frames plus narration are checked before anything is called done. Uploads carry the synthetic-content label; topic memory is `data/videoexpress/history.json`.
    If VideoExpress is blocked (sign-in, credits, site change) skip the video and say so. Documentaries (long-form) are paused until VideoExpress supports them; the fortnightly documentary day is skipped.
44. **Recipe videos** (`shorts/videoexpress/recipe.py`, `STORYBOARD.md` "Recipe videos"): `kind` recipe jobs carry a validated `recipe` block (exact quantities, units, steps with heat and minutes, egg and meat safety, nutrition only as an estimate), on-screen labels for quantities, a saved recipe card, channel main.

45. **2D stick-figure explainers, Videosly assembly** (owner instruction, 10 Dec 2026; from 11 Dec 2026): every explainer and story is a 2D stick-figure film of 10 scenes (about 100 s) in plain easy words. VideoExpress makes the clips (`clips_only` jobs, 10 s each, `shorts/videoexpress/jobkit.py`);
    Videosly adds the narrator (Lorelei for explainers, Clara for stories), a music track from its catalog, `whirl` captions and the closing line, and posts to the connected CuriousLoop / StorySutra YouTube channels with the synthetic-content label at a release slot (review-gated topics private). Fallback when Videosly is not connected: the old pipeline (`publish` true, own narrator), same stick-figure style.
    How: `shorts/videoexpress/STICK_VIDEOSLY.md`. Documentaries, mini dramas and recipe videos stay available on request (kinds `documentary`, `drama`, `recipe`).

46. **Village Kitchen Shorts on StorySutra** (owner instruction, 11 Dec 2026): every day ONE 60 s hand-drawn 1990s Bengal village cooking Short, made as `shorts/VILLAGE_KITCHEN_TASK.md` says (village first, then the details; Dida and family; a wordless story beat; weather and place rotate, rain at most 2 days a week; a validated recipe; cooking and village sounds only, closing line clip at the end).
    It is StorySutra's SECOND upload of the day (`channel` storybook, after the rule-42 story) and is added to the playlist "Dida's Village Kitchen" (`playlist` in the job, `shorts/playlist.py`; needs the YouTube manage permission, asked through the normal authorization flow). Public at a release slot (rule 33), synthetic-content label, never repeated.

## Retired (history; do not follow)
Rules 10, 11, 13, 24, 26-32, 35, 37, 39 described the removed engines and the Hindi twin workflow (generated animations, vox look, line art, anidoodle chalkboard, Paper UI, claymation, cinematic 3D, documentaries, EN+HI twins). The Hindi writing rule (28) applies only if Hindi is restored.

## Quick commands

```bash
python -m shorts.runbrief                                  # the whole morning brief
python -m shorts.niches recent                             # researched queue, follow-ups, recent topics
python -m shorts.edu plan --slots 3                        # the day's educational mix
python -m shorts.viral summary                             # the daily viral-Shorts digest
python -m shorts.videoexpress validate job.json            # lint a storyboard job
python -m shorts.schedule slots                            # the upcoming release slots
python -m shorts.cleanup --outputs                         # after every generation (rule 41)
```

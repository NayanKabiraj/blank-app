# Daily run guide (token-lean; the scheduled task points here)

> **From 17 Dec 2026 (owner, CLAUDE.md rule 51) the English StorySutra story is STOPPED; StorySutra is Hindi-first. Before every upload run `python3 -m shorts.titles check job.json --also titles.txt` (titles.txt: the channel's recent titles from `vidiq_channel_videos`), and write a promise-first opening line (a ? or ! in the first words).**
>
> **From 15 Dec 2026 (owner, CLAUDE.md rule 50) nothing is made or posted for CuriousLoop.** Sections 1 and 3-4 below that describe the 3 educational explainers are on hold; the day's videos are the Hindi Cooking Hacks Short and the two Rupkothar Rannaghor Shorts only.

Every video is made in VideoExpress (CLAUDE.md rule 43); English only (rule 40). Goal of everything: subscribers and watch time toward monetization, safely (rules 17-19, `strategy/monetization.md`).
Open the files named below only when you need them, by line range, never whole.

## 0. One command first
`python3 -m shorts.runbrief` prints the whole morning brief: today's plan, auth banner (show it if present, rule 14), queue, `Channel check:` line, scoreboard, milestones, trending, viral Shorts digest, SEO data age, the
EDUCATION FIRST mix, recent topics and the learnings rules. Do not re-run the individual commands and do not read learnings/monetization/growth files in full.

## 1. Topics (rule 38, EDUCATION FIRST)
The 3 educational topics come from `python3 -m shorts.edu plan --slots 3` (domain, format, level; one slot is WISDOM with a lesson to carry into life; sensitive domains get `"privacy": "private"`). The patterns digest, viral digest and SEO data
choose the ANGLE, title and hook, never replace the lesson. The StorySutra story (rule 42) is STOPPED (rule 51). **The Hindi Cooking Hacks Short is the Hindi Cooking Hacks Short (rule 47): follow `shorts/VILLAGE_HACKS_TASK.md`, StorySutra's second upload, playlist "CookingHacks".** The Village Kitchen Short (rule 46) is STOPPED (owner, 12 Dec 2026): do not make it. Never repeat a topic (`python3 -m shorts.niches recent`, `data/videoexpress/history.json`). Cooking topics are recipe videos (rule 44).

## 2. Research (only what the dossier lacks)
Viral Shorts first (rule 34): choose title shape, hook type and share trigger with the brief's viral block and record a `Viral:` line. Web-search the facts: two independent sources per fact, VERIFIED only from pages you opened (the page reader is blocked on most hosts:
search-only = PARTIALLY VERIFIED, worded as attributed or forecast; never invent). SEO (rule 20): dispatch `seo-research.yml` (queries separated by `|`, phrased as a viewer types), `git pull`, read `data/seo/latest.json`; the best autocomplete phrase goes in the title and tags.
Before writing narration read `strategy/story-craft.md` and `.claude/skills/dopamine-storyteller/SKILL.md` (hook, open loop, reversal, earned payoff).

## 3. Storyboard jobs
**From 11 Dec 2026 (rule 45): every explainer and story is a 2D stick-figure film, clips from VideoExpress, voice/music/captions/posting in Videosly: follow `shorts/videoexpress/STICK_VIDEOSLY.md` instead of sections 3-4 below (they describe the old pipeline, now the fallback).**
One job per video, written exactly as `shorts/videoexpress/STORYBOARD.md` says (6 scenes, `image_prompt`, `video_prompt`, `narration` 12-19 words, labels, `upload` block; explainers: `kind` explainer, `channel` main, `research` lesson + claims; stories: `kind` story, `channel` storybook;
recipes: `kind` recipe). Put `Channel check`, `Learning applied`, `Gap`, `Growth` and `Viral` lines in each job's `notes`. Validate every job: `python3 -m shorts.videoexpress validate job.json`.

## 4. Dispatch once and check
`videoexpress.yml` ONCE with `jobs_json` = one compact JSON array of the day's jobs, `dry_run` false, `publish` true, `channel` empty (each job's channel decides). It makes the jobs one after another (about 15-20 minutes each) and publishes each.
Wait with ONE Monitor loop, read the `PUBLISH RESULT` lines, then fetch the branch `videoexpress-out` and look at the contact sheet of every video (`*_sheet.jpg`; the videos themselves are deleted after publishing) for character drift, duplicated animals, garbled shapes and labels, read `*_report.txt` (length, volume) and say honestly what is wrong. If VideoExpress is blocked (sign-in, credits, site change) skip the video and say so; never fake a result.
Spaced releases (rule 33) are automatic (`python3 -m shorts.schedule slots` lists them); quotaExceeded is not an authorization problem.

## 5. Videosly horror and mystery (rule 22)
Follow `shorts/VIDEOSLY_HORROR_TASK.md` when the connector is available (it needs the owner's authorization); if the tools are missing or refuse, skip it and say so.

## 6. Clean up (rule 41) and disk
After every generation: `python3 -m shorts.cleanup --outputs`, then `git status --short` must be empty. Fetching the branch `videoexpress-out` brings 40-60 MB videos into `.git`: after looking at them run
`git reflog expire --expire=now --all && git prune --expire=now` (and delete scratch copies) so the disk does not fill.

## 7. Token discipline
Batch independent steps into one Bash call; filter outputs; poll with ONE Monitor; one image read per contact sheet; do not paste large JSON back into the chat. Quality never drops: research, claim checks and frame inspection are not optional.

## 8. Final summary
Channel check, scoreboard and milestones; per video: domain, format, level, wisdom line, title, Growth lever, link and release slot; the StorySutra story; the Cooking Hacks Short (the 5 hacks with statuses, link, playlist status); upload status; the Videosly Short; Sunday: `reports/latest.md` Milestones and Next-week; anything missing and why.

## Educational mix details (rule 38)
Run `python3 -m shorts.edu plan --date <today> --slots 3` (add `--trend-domains` from the viral digest when it names one). Each video teaches one concept in the six stages (hook, question, concept, demonstration, insight, takeaway) = the six scenes; record what was taught with
`python3 -m shorts.edu record` as before. Review-gated domains (civics, religion and cultural history, mythology) upload private until the owner approves (rules 36, 38). Myth Busters never bust religious beliefs or give health, finance or legal advice.

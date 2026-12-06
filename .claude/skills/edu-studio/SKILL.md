---
name: edu-studio
description: The all-domain educational video engine. Use when choosing the day's topics across 30 knowledge domains, picking a format and difficulty level, researching and verifying claims with dated sources, writing the teaching structure (hook, question, concept, demonstration, insight, takeaway), deciding the visual treatment, or recording what was taught and how it performed. Educational value first; virality is an opportunity, never a substitute.
---

# Educational studio (domains, formats, levels, quality gate)

Priority order: **educational value > factual accuracy > storytelling > cinematic visuals > retention**. Virality (`shorts.viral`, `shorts.patterns`) shapes packaging, never the lesson.

## Daily steps (add to the normal run, `shorts/DAILY_RUN.md`)
1. `python3 -m shorts.edu plan --date <today> [--trend-domains a,b]` prints the mix: for 5 videos 2 trending + 2 evergreen + 1 experimental, each with domain, format, level, visual treatment and seed topics (seeds are starting points, verify before using). No category repeats on consecutive days unless a trend or series names it (`--trend-domains`, `--series`). Override the mix when research finds a stronger opportunity and say why.
2. Research each topic (skill `video-strategy`, rules 12, 15, 20, 34): primary sources first. Record every important claim in `plan["edu"]["claims"]` with kind (fact, theory, hypothesis, opinion, prediction), status, and sources `{url, title, publisher, type, accessed}`. Two independent sources per fact, one of them primary/official/university/publication. Never write a source you did not open; if a page cannot be reached, the claim stays UNVERIFIED and stays out of the video.
3. Write with `dopamine-storyteller` inside the six stages: hook, question, concept, demonstration, insight, takeaway (`edu.story`). One concept that teaches something; a list of facts with no mechanism is not allowed. Level limits in `references/levels.md`.
4. Choose the visual treatment from the domain (`python3 -m shorts.edu domains`; table in `references/domains.md`); `edu.visual.demonstration` must say what moves or changes on screen. Paper UI cards (rule 32) are the default picture; the cinematic 3D engine (rule 37) is used when asked, and its family follows the domain.
5. `python3 -m shorts.edu check plan.json` must say OK. Sensitive domains (medicine, economics, civics, religion and culture, law, food science) need `edu.extra_verification` and upload PRIVATE for owner review.
6. After upload `python3 -m shorts.edu record plan.json --video-id ID`; later attach numbers the Analytics API returned (`ledger.attach_metrics`) and the comments (understood / confused heuristic). `python3 -m shorts.edu report` shows coverage and performance per domain; small samples are labelled, one video never decides.

## Hard rules
- Facts, theories, hypotheses, opinions and predictions are labelled as what they are on the page and in the words ("researchers expect", "one view is"). Predictions are never stated as facts; future-technology videos show ESTABLISHED / EXPERIMENTAL / PREDICTION.
- Health, finance, law, politics: concepts and mechanisms only; no diagnosis, dosage, investment, legal or voting advice; name the jurisdiction for law; non-partisan, no verdicts on parties or people.
- Religion and culture: neutral and factual, "in some traditions", named texts, no ranking or truth claims, no deity imagery (rule 36 stays for mythology stories).
- Never copy another creator's script, structure or look.

References: `references/domains.md` (visual treatments and sensitivities), `references/formats.md`, `references/levels.md`, `references/verification.md`.

# Posting times (research and decision, 14 Dec 2026)

Owner request, 14 Dec 2026: "schedule the timing by doing research about which timings are more favourable for posting, where the highest viewers are scrolling Shorts."
Applies to the two channels that are posted to from 15 Dec 2026 (CLAUDE.md rule 50): StorySutra (`storybook`) and Rupkothar Rannaghor (`account2`). Code: `CHANNEL_PLANS` in `shorts/schedule.py`.

## What the research says (status: PARTIALLY VERIFIED, search results only, no page was opened; most sources are SEO blogs with no stated method)

| Claim | Source | Notes |
|---|---|---|
| Indian audiences peak about 1-4 pm IST on weekdays, a little earlier at weekends | Backstage "13 best times to post YouTube Shorts" | no method given |
| 7-9 am and 7-9 pm IST | Fluxnote "best time to post YouTube Shorts India 2026" | evening = after work and school; the "Wednesday and Friday" claim has no data |
| Shorts do better 12-3 pm and 7-9 pm | eClincher 2026 | not India-specific |
| Home internet prime time is 8-11 pm | ACT Fibernet report (2022-23) via medianews4u | home broadband, not mobile, no Kolkata breakdown |
| Mobile video use is heaviest late evening (slowest 4G speeds at 10 pm) | Opensignal, 2019 | old, several cities |
| Friday 4-7 pm is the strongest Shorts window; weekday 3-6 pm and weekend 9-11 am | SocialPilot (301k videos), CoSchedule (Apr 2026) | mostly US data |
| Friday 12 pm, 11 am, 3 pm | Buffer (1.8M videos, 2026) | all videos, not Shorts only |
| For Shorts "no part of the day stood out" | Iconosquare (88k videos) | conflicts with the rest |
| Off-peak posts earned MORE views than peak posts | Adobe analysis | conflicts with the rest |
| 11:30 pm, 12:30 am, 5:30 pm IST | timetopost.co | method not explained |
| Post 1-2 hours BEFORE the peak so the video is indexed when viewers arrive | several guides | consistent across guides |

NOT FOUND: any source on Bengali-language or West Bengal viewing hours, or on hourly Hindi viewing (Google's language-share report, 2020, has Hindi 54 % and Bengali 3 % of online video, no hours). vidIQ's search was not available (out of credits). YouTube Studio's "when your viewers are on YouTube" chart has no API; the owner can read it in Studio (Analytics, Audience).

## Our own data (data/channel_trends.json, 14 Dec 2026; 161 public Shorts at least 3 days old; views per day by IST publish hour)

| IST hour | videos | median views/day | total views |
|---|---|---|---|
| 00-06 | 4 | 1.58 | 296 |
| 06-09 | 5 | 1.00 | 133 |
| 09-12 | 70 | 0.15 | 460 |
| 12-15 | 17 | 0.21 | 83 |
| 15-18 | 28 | 0.28 | 1,686 |
| 18-21 | 6 | 0.89 | 426 |
| 21-24 | 31 | 0.21 | 1,424 |

Not a usable signal: the channel's views are tiny, a few hit videos decide each bucket (the 15-18 total is one video with 912 views), and the buckets mix topics and languages (the night bucket is horror Shorts). The only thing it does not contradict is the evening window (18-21 has the best median, n=6).

## Decision (hypotheses to test, not facts)

| Channel | Slot (IST) | Video | Why |
|---|---|---|---|
| StorySutra | 12:30 | Hindi Cooking Hacks Short | ahead of the 1-4 pm window that the India sources name; kitchen content fits midday |
| StorySutra | 19:30 | bedtime story | ahead of the 8-11 pm prime; children's bedtime |
| StorySutra | 21:00 | Hindi history documentary (Mon, Thu) | long-form in the evening prime |
| Rupkothar | 13:00 | 5-hack Short | the 1-4 pm window |
| Rupkothar | 18:30 | recipe Short | before dinner is cooked and ahead of the 8-11 pm prime |
| Rupkothar | 21:00 | Bengali food documentary (Wed, Sat) | long-form in the evening prime |

One video per channel per slot; Shorts are never released within the same hour as a documentary. The 12-15 hours are the weakest in our own data, but that sample is too small to overrule five outside sources that name the afternoon, so it stays as a test.

## Review (28 Dec 2026)

After 14 days, compare views at 48 h per slot and per channel from `data/channel_trends.json` (or YouTube Analytics), and read the owner's Studio "when your viewers are on YouTube" chart for both channels. Move a slot only when two or more videos in it agree, small samples labelled (rule 15). Record the result in `strategy/learnings.md`.

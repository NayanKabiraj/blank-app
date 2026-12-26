# Previous-video links and richer hashtag SEO (owner, 26 Dec 2026)

**Owner instruction:** every NEW video carries the link of an OLDER video of the same channel, so viewers click through to more of the channel; and hashtags and tags are generated with more SEO research and stay relevant to each video.

## 1. Older-video link (CLAUDE.md rule 53)
- Pick the link: the channel's most recent PUBLIC video of the same series before this one (YouTube: `vidiq_channel_videos` for the channel id, popular=false; Facebook: the previous post of the same Page, or the YouTube link of the same film). Never link to a private or review-gated video, and never to another channel's video (Echoes Page <-> Echoes of Time only; Rupkothar <-> Rupkothar only; StorySutra <-> StorySutra only).
- Put it as the FIRST line of the YouTube description (long films and Shorts) and as the LAST line before the hashtags of every Facebook post: `▶ पिछली कहानी / More: https://youtu.be/<id>` (Bengali Rupkothar posts: `▶ আরও দেখুন / More: ...`). Facebook makes post-text links clickable; YouTube Shorts descriptions are not reliably tappable, so for Shorts also name the title in words.
- When a new video goes live, add a forward link to the previous one: `video-meta.yml` with `{"description": "<old description + \n▶ Next: <new link>>"}` (needs the video's own channel key; keep the old description text exactly).
- A link drawn inside the picture is not clickable; films keep the 20 s end screen where the owner adds YouTube's own end-screen tile in Studio (the API cannot create end screens).

## 2. More SEO for hashtags and tags
- Run `seo-research.yml` TWICE per video (two sets of up to 6 phrases, 12 seeds: the dish or case, each hack or character, the place and era, the series, and 2 broad phrases people search) with the right `hl`/`gl`, then `python -m shorts.contextual apply job.json data/seo/latest.json data/seo/<second>.json` (copy the first result aside before the second run).
- Add `vidiq_keyword_research` for the 3 best phrases (volume and competition are real numbers or NOT AVAILABLE, never guessed) and prefer phrases with demand and low competition.
- Hashtags: 5 per post, a mix of: the series tag, the exact topic, the specific character or dish, one search phrase, one broad tag (`#shorts`, `#detectivestory`, `#hindistory`). Every hashtag must describe THIS video; no trending tag that is not in it, no other channel's name, no copyrighted author or character name (never "satyajitray", "feluda").
- Tags 5-8 (YouTube) from the autocomplete phrases that pass `shorts/contextual.py`; Facebook uses the same 5 hashtags at the end of the text.

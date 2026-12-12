# Village Cooking Hacks Shorts (Hindi): "दादी के 5 रसोई नुस्खे"

The owner asked for this on 11 Dec 2026: "5 amazing kitchen and cooking hacks which help in day-to-day life; every Short has 5 hacks, well narrated in Hindi, the same scene structure, 1990s village nostalgia style; playlist CookingHacks."

**Status:** approved by the owner on 11 Dec 2026, posting DAILY (CLAUDE.md rule 47). The first video was posted on 11 Dec 2026.

**Reference:** `shorts/videoexpress/examples/dadi_5_hacks_job.json`, Videosly video `znXJocoybzrA`.

**Language:** Hindi narration and captions. The owner asked for Hindi, which overrides the English-only rule 40 for this series only. Titles are Hindi plus English for search.

## The world and look
The world and look are the same as `shorts/VILLAGE_KITCHEN_TASK.md` section 2:
- the weather-neutral style tag (from 12 Dec 2026, the anime-film watercolour tag that replaced "Warm hand-drawn …"; the example job still carries the old one)
- Dida, Tuktuk, Dadu and Mishti with their fixed tags
- the house and the kitchen
- the "Indoors only" line on indoor shots

Weather and place rotate exactly as in that file (rain at most 2 days a week).

## Shape (10 clips of 10 s, about 75-85 s, no closing-line segment)
| # | Beat |
|---|---|
| 1 | The village first (wide, living picture) with the hook line: "आज देखिए दादी के पाँच … नुस्खे" |
| 2 | Into the home, with a character carrying the things the hacks need (this sets up the open loop) |
| 3-7 | One hack per clip, in the order 1 to 5, with the best visual transformation last (e.g. brass shining). Each narration starts with "पहला/दूसरा/… नुस्खा।", names the problem as a question, then gives the fix in one or two short sentences |
| 8 | The small story beat (Tuktuk tries a hack himself, and so on) |
| 9 | The reward and the comment question ("आपको कौन सा नुस्खा सबसे काम का लगा?") |
| 10 | The calm wide ending and an ask for the next hack topic in the comments |

## Hack rules (rule 4, safety first)
- Only hacks that at least two sources support. Mark each in `notes` as VERIFIED (a page actually opened; Wikipedia works on this network) or PARTIALLY VERIFIED (agreement in search results). A hack with no source is dropped; the wooden-spoon boil-over trick was dropped for that reason.
- Never use hacks that involve health claims, home remedies, medicine, cleaning with mixed chemicals, gas cylinders, electricity, or anything unsafe for children to copy.
- One theme per video works best: storage, cleaning, quick prep, frying, leftovers, festival prep, monsoon or winter kitchen.
- Never repeat a hack. Keep a list in `data/videoexpress/history.json` (`notes`) and check it before choosing.

## How it is made
1. Write the job by copying the reference job:
   - `kind` drama, `ambient` true, `clips_only` true, `outro` false
   - 10 scenes of `seconds` 10, each with the Hindi `narration` (22-28 words; Videosly reads it at about 8-9 s)
   - `channel` storybook, `playlist` "CookingHacks"
2. Validate with `python3 -m shorts.videoexpress validate`, then dispatch `videoexpress.yml` with `job_json` and `publish` false.
3. Check one frame per clip from branch `videoexpress-out`. Remake bad clips with `keep_clips`.
4. Assemble in Videosly:
   - `videosly_find_media` (source videoexpress, query "hand-drawn") so the clips can be used
   - `videosly_generate_video` with language `hi`, one segment per clip (`{media: "ve:<id>", volume: 0.6}` so the clips' own fire, kitchen and bird sounds stay under the voice), and NO closing-line segment (the owner cut it as repetitive on 11 Dec 2026; the 10th clip's ask for the next hack topic is the ending)
   - look: voice `Aurora` (Hindi, warm female), captions `whirl` at 80, **music `none`**. The background is village ambience, like the Village Kitchen videos (owner, 11 Dec 2026). Give every segment one looping Videosly sound that matches its picture:
     - outdoor village: `night-crickets` (crickets) or `forest-morning` (birds)
     - courtyard in the sun: `garden-day`
     - at the clay stove: `fire-crackle`
     - volume: 0.4-0.6 under the voice
5. Post (pre-approved for the daily run). From 12 Dec 2026 post with no `scheduledAt` and privacy private, then set YouTube's own scheduled release with `video-meta.yml` (`publishAt`), as `shorts/videoexpress/STICK_VIDEOSLY.md` section 4 says:
   - `videosly_post_video` to StorySutra with `aiGenerated` true, at a free release slot
   - then add the video to the playlist **CookingHacks** (`shorts/playlist.py`, which needs the StorySutra "manage" permission; until then the owner adds it by hand)

## Hacks already used (never repeat; add each day's five here in the daily summary PR or note them in the run summary)
| Date | Video | Hacks |
|---|---|---|
| 2026-12-11 | दादी के 5 रसोई नुस्खे (Videosly znXJocoybzrA) | garlic soaked in warm water; green chillies stems off, dry, paper-lined box in the fridge; dough ball test for hot oil; dry and oil the iron karahi against rust; tamarind and salt to shine brass |

Next themes to rotate: winter storage (jaggery, ghee, pickles kept dry), quick prep (soaking rice and dal), leftovers (rotis, rice), cleaning (copper, steel, the chulha), monsoon kitchen (keeping salt and spices dry), festival sweets prep.


## Contextual hashtags and tags (owner, 11 Dec 2026; CLAUDE.md rule 12)
Never use a generic tag set. For every video:
1. Dispatch `seo-research.yml` (at most 6 queries) with this video's own seeds: each hack phrased as people ask it in Hinglish ("hari mirch kaise store kare", "pital ke bartan kaise saaf kare"), plus "kitchen tips in hindi"; run it with hl=hi, gl=IN.
2. Give the job a `context` list: 8-15 phrases about THIS video (dish, sides, ingredients, hacks, place, weather, season, series), and a `series_hashtag`.
3. Run `python -m shorts.contextual apply job.json data/seo/latest.json`. It keeps only autocomplete phrases whose words all come from the video's context (no other channels' names, no dishes or products that are not in the video) and writes:
   - the title with 2 hashtags at the end
   - 3-5 hashtags at the end of the description
   - 5-8 tags
   If the SEO run failed it says "SEO data NOT AVAILABLE" and uses the context phrases only.
4. The validator rejects a series job without them. For a Videosly post, pass the same title, description, tags and hashtags (`python -m shorts.contextual show ...`).

# Village Cooking Hacks Shorts (Hindi): "दादी के 5 रसोई नुस्खे"

The owner asked for this on 11 Dec 2026: "5 amazing kitchen and cooking hacks which help in day-to-day life; every Short has 5 hacks, well narrated in Hindi, the same scene structure, 1990s village nostalgia style; playlist CookingHacks."

**Status:** approved by the owner on 11 Dec 2026, posting DAILY (CLAUDE.md rule 47). The first video was posted on 11 Dec 2026.

**Reference:** `shorts/videoexpress/examples/dadi_5_hacks_job.json`, Videosly video `znXJocoybzrA`.

**Title and opening (owner, 16 Dec 2026, rule 51):** the title names THIS video's own hook hack, never the generic "रसोई के 5 ... नुस्खे" alone (two Shorts shared that title); run `python3 -m shorts.titles check job.json --also titles.txt` before posting. The first narration line is a promise, problem or surprise with a ? or ! in its first words (for example "लहसुन चुटकी में छिलता है, जानते हैं कैसे?"), never a greeting or "आज..."; the validator checks it.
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

## Unique hacks that teach (owner, 12 Dec 2026: "bring unique hacks so people learn from them")
The viewer should finish the Short knowing something they did not know, and why it works. Pick each hack with these tests, in this order:
1. **Not the usual list.** Drop any hack that is on the "too common" list below, or that the first results already show again and again. Before choosing, search each candidate as people would (`vidiq_youtube_search`, or the autocomplete data from `seo-research.yml`); if most top results for the generic phrase ("kitchen tips in hindi", "kitchen hacks") already show it, replace it. At most ONE familiar hack per video, and only as hack 1, the warm-up.
2. **It teaches a reason.** Every hack carries a one-line "क्यों" (why it works: moisture, air, heat, starch, acid, salt, steam), said in the narration in plain words after the fix, and sourced like the hack itself (two sources; the reason may be VERIFIED from a Wikipedia page on the science, such as Hygroscopy, Starch gelatinization, Maillard reaction, Oxidation). A hack without a sourced reason is dropped.
3. **It saves something real.** Say what it saves (time, fuel, money, food waste, effort) in the problem question or the fix.
4. **It shows a change.** The clip must show a before and after a viewer can see (lumpy then smooth, dull then shining, soggy then crisp). A hack that cannot be shown is dropped.
5. **Variety inside one theme.** The five hacks cover at least three kinds: a technique (how to cook or cut), storage, a rescue (fixing a mistake: too salty, burnt, lumpy, soggy), a saving (fuel, water, leftovers) and cleaning. Include at least one rescue hack per video; viewers share those most.
6. **Safe and honest.** The safety rules above still win; never a health claim, never "magic", never a hack that only works in a lab.

Write each hack's `notes` entry as: hack, why, what it saves, two sources with status, and the commonness check result (for example "not in the top 10 results for 'kitchen tips in hindi'"). The run summary lists the same.

**Too common (do not use, except as the one warm-up hack):** rice in the salt jar; lemon or salt on a cutting board; potato to fix too much salt; ice water for crisp vegetables; bread slice to soften brown sugar or cookies; peeling garlic by shaking it in a box; keeping coriander in a jar of water; a wooden spoon across a boiling pot; dry spoon for pickles; banana stems wrapped in foil.

## How it is made
1. Write the job by copying the reference job:
   - `kind` drama, `ambient` true, `clips_only` true, `outro` false
   - 10 scenes of `seconds` 10, each with the Hindi `narration` (22-28 words; Videosly reads it at about 8-9 s)
   - `channel` storybook, `playlist` "CookingHacks"
2. Validate with `python3 -m shorts.videoexpress validate`, then dispatch `videoexpress.yml` with `job_json` and `publish` false.
3. Check one frame per clip from branch `videoexpress-out`. Remake bad clips with `keep_clips`.
4. Assemble in Videosly:
   - `videosly_find_media` (source videoexpress, query "hand-drawn") so the clips can be used
   - `videosly_generate_video` with language `hi`, one segment per clip (`{media: "lib:<id>", volume: 0.05}`: the clips' own fire, pan and bird sounds stay far under the voice; owner, 15 Dec 2026: at 0.6 they covered the narration), and NO closing-line segment (the owner cut it as repetitive on 11 Dec 2026; the 10th clip's ask for the next hack topic is the ending)
   - look: voice `Aurora` (Hindi, warm female), captions `whirl` at 80, **music `none`**. The background is village ambience, like the Village Kitchen videos (owner, 11 Dec 2026). Give every segment one looping Videosly sound that matches its picture:
     - outdoor village: `night-crickets` (crickets) or `forest-morning` (birds)
     - courtyard in the sun: `garden-day`
     - at the clay stove: `fire-crackle`
     - volume: 0.08-0.12 (ALWAYS set it, the default is loud), at most two sounds per segment; `python3 -m shorts.mixcheck comp.json` must say MIX OK before `videosly_generate_video`
5. Post (pre-approved for the daily run). From 12 Dec 2026 post with no `scheduledAt` and privacy private, then set YouTube's own scheduled release with `video-meta.yml` (`publishAt`), as `shorts/videoexpress/STICK_VIDEOSLY.md` section 4 says:
   - `videosly_post_video` to StorySutra with `aiGenerated` true, at a free release slot
   - then add the video to the playlist **CookingHacks** (`shorts/playlist.py`, which needs the StorySutra "manage" permission; until then the owner adds it by hand)

## Hacks already used (never repeat; add each day's five here in the daily summary PR or note them in the run summary)
| Date | Video | Hacks |
|---|---|---|
| 2026-12-11 | दादी के 5 रसोई नुस्खे (Videosly znXJocoybzrA) | garlic soaked in warm water; green chillies stems off, dry, paper-lined box in the fridge; dough ball test for hot oil; dry and oil the iron karahi against rust; tamarind and salt to shine brass |
| 2026-12-12 | सर्दियों के 5 रसोई नुस्खे (YouTube QrfcwHjdcMs) | rice grains in the salt jar; jaggery broken into pieces in a dry airtight box; ghee with a clean dry spoon in a cool dark place; pickle with a dry spoon and the oil layer kept on top; stale roti with a few drops of water reheated on a hot tawa |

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


## Older-video link and richer hashtag SEO (owner, 26 Dec 2026, CLAUDE.md rule 53)
Every new video (and its Facebook post) carries the link of an older PUBLIC video of the same channel or Page, and tags and hashtags come from two seo-research runs plus vidiq_keyword_research: read `strategy/crosslink-and-seo.md` and apply it to every upload.

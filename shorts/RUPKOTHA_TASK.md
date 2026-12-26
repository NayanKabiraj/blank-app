# Rupkothar Rannaghor (রূপকথার রান্নাঘর): the daily task

The owner asked for this on 12 Dec 2026: a second YouTube account, posting Bengali kitchen hacks and cooking recipes told as folk tales, in the spirit of a grandmother's bag of stories (*thakumar jhuli*), and looking clearly different from StorySutra's Hindi Cooking Hacks. The owner's choices were Bengali, a folk-art look, the name "Rupkothar Rannaghor", and 5 hack tales plus 2 recipe tales a week.

**Status:** LIVE from 13 Dec 2026 (owner: "make it ready for auto publish from tomorrow; 2 videos a day, 1 hack and 1 recipe"). The first two Shorts were uploaded on 12 Dec 2026: _YsEMp-la-0 (5 hacks) and _oNTyG62irg (kochuri).

**Every day: TWO Shorts.** (1) a 5-hack Short and (2) a recipe Short, both in the food-first, process-first format below. Nothing is posted until the owner approves the sample. After that, one Short is posted a day.

**Channels:**
- Repository key `rupkotha`. The sign-in was stored on 12 Dec 2026 as `data/yt_token_account2.enc`; rename it to `yt_token_rupkotha.enc` when the series goes live.
- Videosly: the channel must be connected in the owner's Videosly account before Videosly can post to it. Until then the sample is assembled in Videosly but not posted.
- CuriousLoop and StorySutra are not affected.

> **Format set by the owner's banner, 12 Dec 2026:** "Create the videos in this format; make the videos shorter to engage attention; keep them vertical." The banner shows a warm, sunlit, semi-realistic painted village courtyard: a Bengali woman in a white saree with a red border cooking at a clay chulha, a hanging lantern, banana and mango leaves, clay pots, dried red chillies and an orange-and-white cat. This look replaces the folk-art look and the gouache look of the earlier samples.

> **Food first, 12 Dec 2026 (owner):** "Make them more focused on the recipe, not the person; focus on the ingredients and the making process."
> - Every shot is of the FOOD: the ingredients laid out (top-down), the dough, the paste, the pan, the bubbling oil, the finished plate.
> - Only the cook's HANDS appear, never a face. Use the character `HANDS — a Bengali woman's hands only, red-and-white shakha-pola bangles, the edge of a white saree with a red border, face never shown`, and end each image prompt with "No face in the picture, only hands. The food fills the frame."
> - Use these shots: top-down, extreme close-up, close-up and high-angle.
> - The courtyard, chulha and banana leaves stay as a soft blurred background.
> - Maa and Minu (section 2) are no longer used in the frame.
> - Style tag for food-first shots: "Warm sunlit semi-realistic painting of Bengali village cooking, golden-hour light, rich saturated colours, food in sharp focus, soft bokeh greenery, rustic clay and brass kitchenware, vertical 9:16."
> - **The making process is the heart of every Short** (owner, 12 Dec 2026: "Making process should be emphasized"):
>   - At least two thirds of the clips are numbered steps, each opening its narration with "ধাপ এক / দুই / …" and showing the action happening: water pouring, grinding on the shil-nora, cumin crackling, the paste drying, sealing, rolling, the kochuri puffing.
>   - The hook and the serving shot get one short clip each, with short narration.
>   - A recipe Short is the finished dish (hook) → a top-down shot of ALL the ingredients with quantities → one clip per step (5-6 steps) → serve. That makes 8-9 clips, about 65-75 s.
>   - A hack Short is the problem → the fix as 3-4 numbered steps (for example: lower the heat, whisk, add a spoon at a time, simmer and taste) → the result. That makes 6 clips, about 45 s, and the "why" is spoken during the step it explains.


## 0. FAMILY ILLUSTRATION STYLE (owner, 19 Dec 2026): wins over "hands only" and the banner look below
Every Rupkothar Short (hacks and recipe, fast format) is drawn as a hand-painted Bengali village family storybook, from the owner's reference picture (mother cooking in a courtyard, little girl watching, father reading a newspaper, a spotted goat, clay chulha, brinjal basket, spice bowls).
- **Style tag** (word for word, at the start of every image and video prompt; keep it under 25 words so the shot type stays in the first 40 words the validator reads): "Hand-painted storybook illustration, bold ink outlines, rich saturated colours, golden-hour light, Bengali village courtyard, clay-tile cottage, vertical 9:16."
- **Fixed cast** (copy each tag word for word whenever the person is in the shot; one fixed look, never improvised):
  - MAA: "MAA — a smiling Bengali mother of about 35 with a round face, black hair in a low bun, red sindoor in her parting and a small red bindi, a white saree with a broad red border and a red blouse, white-and-red shakha-pola bangles"
  - TUKTUK: "TUKTUK — a cheerful six-year-old girl with short black bob hair, a red hairclip and a cream frock with small red flowers, bare feet"
  - BABA: "BABA — a smiling man of about 40 with a black moustache, a white sleeveless vest and a blue check lungi"
- **Keeping the people the same from clip to clip** (the first sample drew different faces and extra old men): at most two named people in a shot (three only in the first or the last wide shot), always end the image prompt with "Only the people named here are in the picture, no one else.", describe each person only by their tag, and never write "a man" or "a woman" on its own. Close-ups of the food may show only MAA's hands with her bangles and saree edge. BABA never cooks, he reads the newspaper or eats; TUKTUK is always kept away from the fire and the oil.
- Food first still holds: every step clip shows the action happening, the food stays in sharp focus, and the first clip is the finished dish. The place line is "in the sunlit mud-plastered courtyard with a clay-tile roof, a hanging lantern, a bamboo fence and banana leaves softly painted behind, a clay chulha with burning firewood nearby."
- **No clip is ever replayed** (owner, 19 Dec 2026: "don't repeat any clip during the video"): every narration segment has its OWN clip, cut as `0-4` and `4-8` of that clip, so a recipe Short has 10 clips (finished dish, TWO ingredient clips because the ingredients take two sentences, 6 steps, serve) and a hacks Short has 7. `python -m shorts.recipecard check` refuses a clip that appears in two segments or two overlapping cuts of one clip.
- Model job: `jobs/rupkotha/family_beguni_sample.json` (the 19 Dec sample, 10 clips).

## 1. What makes it different from StorySutra's hacks

| | StorySutra Cooking Hacks (rule 47) | Rupkothar Rannaghor |
|---|---|---|
| Language | Hindi, voice Aurora | **Bengali**, voice `Rituparna Ghosh` (owner choice, 15 Dec 2026; was Arfa) |
| Look | Anime-film watercolour, pastel, Dida (grandmother) in a kitchen | **Warm sunlit semi-realistic painting**, golden light, an outdoor courtyard kitchen, **Maa** (45) and **Minu the cat** |
| Length | About 75-100 s, 5 hacks | **About 40-55 s: ONE hack per Short, or one quick recipe** |
| Sound | Village ambience, no music | **No music** (owner, 12 Dec 2026). Only the clips' own cooking and village sounds, kept LOW under the narration (owner, 12 Dec 2026: they were overpowering it): clip volume **0.03**, **no** looping Videosly sound and `soundEffects` false (owner, 14 Dec 2026: at 0.15 and 0.1 the sound still overpowered the narration) |

**Style tag** (word for word, at the start of every image and video prompt):
> Warm sunlit semi-realistic painting, golden-hour light, rich saturated colours, soft bokeh greenery, rustic Bengal village courtyard kitchen, nostalgic 1990s, vertical 9:16.

**Place line** (in every courtyard shot): "in a sunlit courtyard kitchen beside a mud house with a tiled roof: a clay chulha stove with burning firewood, a hanging lantern, banana and mango leaves, clay pots, a bunch of dried red chillies on the wall"

## 2. Characters (fixed tags, repeated word for word)
- **MAA:** "MAA — 45, warm smiling Bengali woman, dark hair in a low bun, red bindi and red sindoor, white saree with a broad red border, red blouse, red-and-white shakha-pola bangles"
- **MINU:** "MINU — a fluffy orange-and-white village cat with green eyes". Minu appears in about 2 shots per Short, always away from the fire and the blade.

## 3. Weather and light
- Golden morning or afternoon light for most Shorts.
- Seasons follow the calendar: winter haze, summer mango shade, and monsoon rain at most 2 days a week.

## 4. Shapes (vertical 9:16, clips of 8 s, `seconds` 8)
**Hack Short (5 a week): 5 clips, about 45 s, ONE unique hack.**

| # | Beat |
|---|---|
| 1 | **Hook in the first second:** the problem shown and asked as a question ("ঝোলে ঝাল বেশি হয়ে গেছে?") |
| 2 | Preparing the fix, with the practical detail |
| 3 | The fix and a visible change |
| 4 | Why it works (the sourced reason) |
| 5 | The reward shot, plus a comment question or like/share/subscribe in Bengali |

**Recipe Short (2 a week): 6 clips, about 55 s.**

| # | Beat |
|---|---|
| 1 | Hook: the finished dish torn open or poured, with steam |
| 2-5 | The quantities and steps, with heat and time spoken |
| 6 | Serving, plus the comment question and subscribe |

The recipe Short carries a validated `recipe` block (rule 44).

Narration is 14-24 Bengali words per clip, in simple spoken Kolkata Bengali. The closing request (rule 8) is spoken in Bengali inside the last clip. The validator accepts 4-7 shots for a `clips_only` drama.

## 5. The hacks and recipes
- **Hacks: the SAME 5 hacks as the day's Hindi Cooking Hacks Short, in Bengali** (owner, 13 Dec 2026: "don't invent hacks for Bengali separately; use the same hacks, only the language will be Bengali").
  - Research nothing new for this Short: take the 5 hacks, their order, their "why", what each saves and their sources and statuses from the day's rule-47 job (`shorts/VILLAGE_HACKS_TASK.md`), and copy the statuses into this job's `notes`.
  - Translate the narration into simple spoken Kolkata Bengali (at most 18 words per clip). Keep the meaning; never add a new claim.
  - Only the language and the look differ: Bengali voice and captions, this channel's hands-only banner look and its own pictures (never reuse the Hindi clips).
  - The Hindi Short's "never repeat" check covers both channels; record the hacks in this file's "Used" table as "same as Hindi <date>".
- **Recipe days (2 a week, for example Wednesday and Sunday):** a traditional or new Bengali dish, in season. The job carries a validated `recipe` block (rule 44: exact quantities, heat, minutes) and shows the quantities in the narration. Recipes are never repeated, including ones made earlier by the stopped Village Kitchen series (`data/videoexpress/history.json`).
- **Safety (rule 4):** never health remedies, medicine, chemicals, gas or electricity tricks, or anything unsafe for children to copy.

## 6. How it is made (the same pipeline as the other channels)
1. Write the job: `kind` drama, `ambient` true, `music` false, `clips_only` true, `outro` false, `language` bn, `channel` rupkotha, 5 scenes (hack) or 6 scenes (recipe) of `seconds` 8, `series` RupkotharRannaghor, contextual `context`, hashtags and tags (rule 12; seeds in Banglish and Bengali, `seo-research.yml` with hl=bn gl=IN). Validate it with `python3 -m shorts.videoexpress validate`.
2. Make the clips with `videoexpress.yml` (`clips_only`; it can join the day's batch). QA one frame per clip. Remake only bad clips with `keep_clips`.
3. Assemble in Videosly:
   - language bn, voice as above, captions `whirl` at 80;
   - music `none` (owner, 12 Dec 2026: the music did not match);
   - each clip as `{media: "lib:<id>", volume: 0.03}` (upload the clip from the public `videoexpress-out` raw link with `videosly_upload_media`, because `ve:` links can fail with a 404), no looping sound and look `soundEffects` false, so nothing covers the narration (owner, 14 Dec 2026).
   - Check the mp4's frames and loudness.
4. Post with `videosly_post_video` to the Rupkothar Rannaghor channel straight away, with NO scheduledAt, privacy private and `aiGenerated` true. Then set YouTube's `publishAt` at a free release slot with `video-meta.yml` (channel `rupkotha`), and add the video to the playlist "RupkotharRannaghor" with `playlist.yml`.
5. Add the hack or recipe to the "Used" table below.

## 7. Daily run (from 13 Dec 2026): 2 Shorts
1. **Research:**
   - Hacks: research NOTHING new. Use the day's Hindi Cooking Hacks Short's 5 hacks (same order, same "why", same sources and statuses), translated into Bengali (section 5). Write the Hindi job first.
   - 1 NEW seasonal Bengali recipe (quantities from search snippets or opened pages; statuses in `notes`).
   - Dispatch `seo-research.yml` with hl=bn gl=IN on Banglish seeds (e.g. "kitchen tips bangla", "<dish> recipe bangla").
2. **Jobs** (copy `jobs/rupkotha/hacks5.json` and `jobs/rupkotha/kochuri10.json` for structure only):
   - Clips are 10 s (`seconds` 10). Narration is at most 18 Bengali words per clip, so the clip always outlasts the narration and nothing freezes.
   - The hack Short has 7 clips: hook, 5 hacks, end. The recipe Short has 8-9 clips: dish, ingredients, 5-6 numbered steps, serve.
   - Transitions are fade or dissolve. Only hands appear (the HANDS tag).
   - Write `context` and `series_hashtag` "#rupkotharrannaghor", then run `python -m shorts.contextual apply` and drop any phrase about a different dish or topic.
   - Validate both jobs.
3. **Clips:** add both jobs to the day's ONE `videoexpress.yml` batch (`clips_only`). QA one frame per clip and remake bad clips with `keep_clips`.
4. **Assemble in Videosly:**
   - Upload every clip with `videosly_upload_media` from its public `videoexpress-out` raw link.
   - Settings: voice `Rituparna Ghosh`, `whirl` captions at 80, Videosly music `none` (the Bengali music bed is added in the build), look `transition` "soft" and `soundEffects` false, clips at volume 0.03, no looping sound (owner, 14 Dec 2026: the sound overpowered the narration at 0.15/0.1).
   - **Recipe Short format (owner, 14 Dec 2026):** the first clip's narration ends with "পুরো রেসিপি আর সব ধাপ জানতে, ভিডিওটা শেষ পর্যন্ত দেখুন।"; every scene carries `overlay` (a head line such as "ধাপ ১: …" and up to 6 lines of that stage's ingredients with quantities, heat and minutes), drawn in a box in the TOP-LEFT corner; the job carries `card` {title, ingredients, steps} in Bengali and `end_narration`; the Videosly composition gets one extra last segment with `end_narration` over the serving clip, where the full recipe card is shown and held 6 s longer; 2.5 s into the card a red box asks for like, share and subscribe, each with a reason ("রেসিপিটা কাজে লাগলে লাইক করুন / যিনি রাঁধতে ভালোবাসেন, তাঁকে শেয়ার করুন / রোজ নতুন রান্না পেতে সাবস্ক্রাইব করুন"; owner, 14 Dec 2026; `card.cta` can change the words). After the Videosly render, copy the scene lengths from `videosly_open_video` into the job's `durations` (scenes + 1) and check with `python -m shorts.recipecard check job.json`.
   - Download the MP4 and check it: `freezedetect` finds no freeze of 0.5 s or more, and the frames show the right step under each line.
5. **Publish:**
   - Dispatch `upload-url.yml` on main with `yt_channel` account2, `video_url` set to the Videosly downloadUrl, and `meta_json` {title, description, tags, lang "bn", privacy "public", topic}. For a recipe Short also pass `recipe_job` (the job path) and `job_ref` (its branch): the runner draws the stage lists and the recipe card and levels the sound (`shorts/recipecard.py`, loudnorm -14 LUFS) before uploading.
   - YouTube schedules it at the channel's next free slot, with the AI label.
   - Read the `video_id` and the `release` time from the log.
   - Dispatch the second Short only after the first upload run has finished: a dispatched run uses the commit that was on main when it was dispatched, so two runs dispatched together pick the same slot (this happened on 13 Dec 2026).
   - Never commit an MP4.
6. **Record:** add the day's 5 hacks ("same as Hindi <date>") and the recipe to the "Used" table in the run summary.

## 8. FAST FORMAT: the format of EVERY Rupkothar Short from 16 Dec 2026 (owner, 15 Dec 2026; wins over every older format in this file; job `"format": "fast"`, checked by `python3 -m shorts.recipecard check`)

What the viewer sees and hears:
1. **Hook, first 2.4 s:** the scroll-stopper picture of `shorts/hookart.py` on the first frame (so it is also the frame Shorts shows first): a brown label with a flame (`hook.label`, default "সেরা স্বাদে"), the dish name very big in WHITE with a black shadow and edge (`hook.text`, 3-5 words), marigolds and steam, and a red ribbon banner low in the frame (below the captions, so the dish stays visible) with an ENGLISH name (`hook.banner`, e.g. "Hot Bhoger Khichuri"). Under it the first clip is a close-up of the finished dish (or the exact cooking problem).
1b. **Retention rules** (YouTube Studio advice on the Patishapta Short, 47.9% stayed to watch; 16 Dec 2026, checked where marked):
   - clip 1 is the FINISHED, plated dish doing something (cutting into it, pouring syrup, a steaming close-up), never the prep; the hook picture sits over it.
   - the first narration line is a promise or a problem that ends in ! or ?, for example "নরম পাটিসাপটা, ঠিক মাপে!" or "ভাঙে না এমন পাটিসাপটার ঠিক অনুপাত!", never "আজ আমরা ... বানাব" or a greeting (checked).
   - no slow beat: no stirring, waiting or pouring shot without a quantity, heat or texture on it; the key moments are batter consistency, pan heat and folding or shaping.
   - every ingredient appears as a bold centered measure the moment it goes in (checked, rule 3 below).
   - the last cooking segment is a close-up bite, a pull or a texture shot of the dish, so viewers watch to the end and rewatch.
   - the advice said 1-2 s cuts; the owner already found 1-2 s too fast (15 Dec 2026), so cuts stay 3-4 s: the tightness comes from the missing slow beats, not from shorter slices.
2. **Pace:** 55-75 s of script, every segment 5-8 s with 2 cuts of about 3-4 s (a 10 s clip is cut into slices; the owner said 1-2 s cuts were too fast). Nothing is left out: every ingredient is spoken (two segments) and every step is its own segment with its quantity, heat and minutes (owner: "ingredients and cooking process were missing").
3. **Measurements on screen:** centered bilingual text as each step happens, e.g. "১ কাপ / 1 cup", "৪ মিনিট / 4 min" (`segments[i].measure`: `{text, at, dur}`, seconds into the segment; the check refuses a text that runs past its segment).
4. **Closing question** in the last cooking segment as the dish is plated ("আপনার বাড়িতে কীভাবে হয়?"), then the last Videosly segment (`end_narration`): "পুরো রেসিপি স্ক্রিনে রইল। ভিডিওটা ভালো লাগলে লাইক, শেয়ার আর সাবস্ক্রাইব করুন।" over the recipe card; the card also shows the like/share/subscribe box.
5. **Sound:** the clips' own sound is muted (volume 0, no extra sounds); the narrator is Rituparna Ghosh; the build adds the synthesized Bengali-style bed `bed: {"track": "bengali", "volume": 0.14}` (the key is `bed`, because the VideoExpress validator wants `music` to stay false) (tanpura drone, bansuri in raga Khamaj, soft kaharwa; `shorts/tabla.py`, no music file is used) and levels everything to -14 LUFS.
6. **Title and description:** a short, clean bilingual title (Bengali + English) with NO hashtags; every relevant hashtag goes in the description.

How it is made:
- VideoExpress makes the 10 s clips (`clips_only`, `publish` false, rule 48): 9 for a recipe (dish, ingredients, 6 steps, serve), 7 for a hack Short (hook, 5 hacks, end). The job's `segments` (not `scenes`) are the Videosly segments: `{narration (at most 16 Bengali words), cuts: [{clip, start, end}], measure}`. Cut slices are 4 s (`0-4`, `4-8`), so a 7 s segment never freezes. Examples: `jobs/rupkotha/fast_khichuri_example.json` (recipe) and `jobs/rupkotha/fast_hacks_example.json` (hacks, `"short": "hacks"`: at least 1 measure, the card lists the 5 hacks).
- Upload every clip to Videosly, then `python3 -m shorts.recipecard compose job.json ids.json > comp.json` (ids.json: the `lib:` ids in clip order) and `python3 -m shorts.mixcheck comp.json`; `videosly_generate_video` with voice `Rituparna Ghosh`, captions `whirl` at 80, Videosly music `none`, `soundEffects` false, transition `soft`.
- After the render copy the segment lengths from `videosly_open_video` into `durations` (segments + 1), run `python3 -m shorts.recipecard check job.json` (it enforces 30-80 s, the 3-5 word hook, cut lengths, measures inside their segment, the question, the clean title and hashtags in the description) and fix what it says; push the job to the daily branch.
- Optional dry run on the runner (fonts, ffmpeg, hook picture): `upload-url.yml` with `dry_run` true builds the finished video and uploads nothing.
- Publish with `upload-url.yml` (`recipe_job` = the job, `job_ref` = the daily branch) as in section 7, the hack Short first (13:00), the recipe Short second (18:30). Hack Shorts also pass `recipe_job` now, because the build draws the hook, the measures and the card.

## Used (never repeat)
| Date | Video | Hack or recipe |
|---|---|---|
| 2026-12-12 | SAMPLE (folk-art look, dropped): Bhombol and the too-hot curry | too-spicy food: milk or doi rather than water; whisked doi stirred into the curry on a low flame (casein; Capsaicin page VERIFIED) |
| 2026-12-12 | SAMPLE A: three frying hacks | dry-roast soggy muri; cut brinjal into salt water; pat fish dry before frying |
| 2026-12-12 | SAMPLE B: recipe | Koraishutir Kochuri |
| 2026-12-12 | SHORT SAMPLE 1 (banner look) | too-spicy curry: whisked doi on a low flame |
| 2026-12-12 | SHORT SAMPLE 2 (banner look) | cut brinjal in salt water |
| 2026-12-12 | SHORT SAMPLE 3 (banner look) | Koraishutir Kochuri (short) |
| 2026-12-12 | FOOD-FIRST SAMPLE 1 | Koraishutir Kochuri (hands only) |
| 2026-12-12 | FOOD-FIRST SAMPLE 2 | too-spicy curry: whisked doi (hands only) |
| 2026-12-12 | PUBLISHED _YsEMp-la-0 (5 hacks) | soggy muri in a dry kadai; brinjal in salt water; pat fish dry; whisked doi for a too-spicy curry; green tomatoes ripened with a ripe banana in a covered basket |
| 2026-12-12 | PUBLISHED _oNTyG62irg (recipe) | Koraishutir Kochuri |

## 9. Facebook cross-post (owner, 18 Dec 2026; CLAUDE.md rule 52)
Both daily Rupkothar Shorts are also posted to the Facebook Page "রূপকথার রান্নাঘর RupkotharRannaghar" (Windsor.ai connector `facebook_organic`, account `1432406899965112`; the owner connected it on 18 Dec 2026).
1. **When:** right after each Short's `upload-url.yml` run has finished and printed its `release` (IST). Do the 5-hack Short first, the recipe second.
2. **How:** `mcp__Windsor_ai__execute_action` with connector `facebook_organic`, account `1432406899965112`, action `create_video_post` and params `video_url` (the Videosly mp4 `downloadUrl` used for the upload), `title` (the job's bilingual upload title) and `description` (the job's upload description, which already ends with the hashtags), plus `scheduled_publish_time` = the YouTube `release` converted to UTC (IST minus 5:30). Load the Windsor tools with ToolSearch first (`select:mcp__Windsor_ai__execute_action`).
3. **Limits:** Facebook accepts a scheduled time only 10 minutes to 29 days ahead; if the release is closer than 10 minutes, already past, or the upload failed, post immediately only if the YouTube video is already public, otherwise skip and say so. A normal video post, never a Reel (Reels cannot be scheduled). The Windsor `list_scheduled_posts` action does not list scheduled videos, so the success message with the video id is the proof; record it in the summary.
4. **Check before posting:** the Videosly mp4 is the same video that was uploaded (same videoId); the job passed `python3 -m shorts.recipecard check`; the title and description are the job's own text (never typed from memory: copy them from the job file's `upload` block).
5. **If Windsor refuses** (page not connected, token expired, plan limit), do not retry in a loop: say so prominently in the summary with the exact error, and give the owner the link from `get_connector_connect_info` (connector `facebook_organic`).
6. **Summary line:** for each Short, `Facebook: scheduled <UTC time> (video id <id>)`, or `Facebook: NOT posted (<reason>)`.

## 10. Right channel, every time (19 Dec 2026)

Two Google sign-ins were once stored against the wrong channel, so both Bengali Shorts landed on Rasoi ke Nuskhe. `shorts/ytauth.py` now refuses a sign-in whose channel is another key's channel (`data/yt_channel_ids.json`; storybook is pinned to Rasoi ke Nuskhe) and the message names the channel it saw.
- When you show the sign-in banner, say which channel the owner must pick on Google's account screen (Rupkothar Rannaghor for `account2`, Rasoi ke Nuskhe for `storybook`).
- After every `upload-url.yml` run, look the new video id up (`vidiq_get_videos_by_ids`); a Rupkothar Short whose `channelTitle` is not Rupkothar Rannaghor is a failure: stop, do not post it to Facebook, tell the owner.
- A Videosly post to StorySutra must be private (no `scheduledAt`). If `video-meta.yml` answers "invalid scheduled publishing time", the video is already public and cannot be rescheduled: say so in the summary instead of retrying.

## 11. One-page post card for every Short (owner, 20 Dec 2026)
Every Rupkothar Short (hacks and recipe) also gets ONE still card posted next to the video, laid out like the owner's Canva reference (white page, title and one line left, servings and time right, one wide rounded picture of ONLY the finished food, a grey ingredients box left, numbered directions right; `shorts/postcards.py`).
- **Food-only hero picture:** add a 4th job to the day's single `videoexpress.yml` run, `jobs/<date>/h_food_heroes.json`: four food-only `clips_only` shots (kind drama, channel rupkotha, 9:16, the family style tag, NO people, hands or faces; the validator wants one listed character, give it MAA and never use her): two of the recipe's finished dish (different shot types) and two of the hack Short's thali. Models: `jobs/rupkotha/food_hero_dal.json` and `food_hero_samples.json`. Describe the dish so the generator cannot misread it (cholar dal came out as yellow corn until the prompt said "thick smooth creamy golden-yellow ... no whole grains, no corn, no kernels, no beans"). Upload nothing to Videosly: take one frame of each clip with `ffmpeg -ss 5 -frames:v 1` from the raw link and look at it; remake a wrong dish with `keep_clips`.
- **Card:** `python3 -m shorts.postcards from-job job.json hero.jpg card.jpg` (the text comes from the job's `card`, `recipe` and `upload`, so nothing is typed twice); pass the cover_anchor that keeps the dish in the picture (0.8-0.95).
- **Facebook:** the card is a single photo post. Put the JPG on the image-only branch `postcards-out` (create it as an orphan branch the first time; only small JPGs, never a video) at `<date>_<short>.jpg`, then `create_photo_post` (connector facebook_organic, account 1432406899965112) with `image_url` = its raw.githubusercontent.com link, `caption` = the title, the ingredients and steps as plain text and the description's hashtags, and `scheduled_publish_time` = the Short's YouTube release + 20 minutes, in UTC (10 minutes to 29 days ahead). Windsor's own file upload needs mcp.windsor.ai, which this environment blocks.
- **YouTube Posts:** YouTube has no API for Posts (the Community tab). Send the owner the card (`SendUserFile`) and its caption in the daily summary so they can post it by hand; never claim it was posted.


## Older-video link and richer hashtag SEO (owner, 26 Dec 2026, CLAUDE.md rule 53)
Every new video (and its Facebook post) carries the link of an older PUBLIC video of the same channel or Page, and tags and hashtags come from two seo-research runs plus vidiq_keyword_research: read `strategy/crosslink-and-seo.md` and apply it to every upload.

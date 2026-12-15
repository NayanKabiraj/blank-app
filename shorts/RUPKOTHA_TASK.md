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

## 1. What makes it different from StorySutra's hacks

| | StorySutra Cooking Hacks (rule 47) | Rupkothar Rannaghor |
|---|---|---|
| Language | Hindi, voice Aurora | **Bengali**, voice `ben-arfa-female` (Arfa, Bengali (IN)) |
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
   - Settings: `ben-arfa-female`, `whirl` captions at 80, music `none`, look `transition` "soft" and `soundEffects` false, clips at volume 0.03, no looping sound (owner, 14 Dec 2026: the sound overpowered the narration at 0.15/0.1).
   - **Recipe Short format (owner, 14 Dec 2026):** the first clip's narration ends with "পুরো রেসিপি আর সব ধাপ জানতে, ভিডিওটা শেষ পর্যন্ত দেখুন।"; every scene carries `overlay` (a head line such as "ধাপ ১: …" and up to 6 lines of that stage's ingredients with quantities, heat and minutes), drawn in a box in the TOP-LEFT corner; the job carries `card` {title, ingredients, steps} in Bengali and `end_narration`; the Videosly composition gets one extra last segment with `end_narration` over the serving clip, where the full recipe card is shown and held 6 s longer; 2.5 s into the card a red box asks for like, share and subscribe, each with a reason ("রেসিপিটা কাজে লাগলে লাইক করুন / যিনি রাঁধতে ভালোবাসেন, তাঁকে শেয়ার করুন / রোজ নতুন রান্না পেতে সাবস্ক্রাইব করুন"; owner, 14 Dec 2026; `card.cta` can change the words). After the Videosly render, copy the scene lengths from `videosly_open_video` into the job's `durations` (scenes + 1) and check with `python -m shorts.recipecard check job.json`.
   - Download the MP4 and check it: `freezedetect` finds no freeze of 0.5 s or more, and the frames show the right step under each line.
5. **Publish:**
   - Dispatch `upload-url.yml` on main with `yt_channel` account2, `video_url` set to the Videosly downloadUrl, and `meta_json` {title, description, tags, lang "bn", privacy "public", topic}. For a recipe Short also pass `recipe_job` (the job path) and `job_ref` (its branch): the runner draws the stage lists and the recipe card and levels the sound (`shorts/recipecard.py`, loudnorm -14 LUFS) before uploading.
   - YouTube schedules it at the channel's next free slot, with the AI label.
   - Read the `video_id` and the `release` time from the log.
   - Dispatch the second Short only after the first upload run has finished: a dispatched run uses the commit that was on main when it was dispatched, so two runs dispatched together pick the same slot (this happened on 13 Dec 2026).
   - Never commit an MP4.
6. **Record:** add the day's 5 hacks ("same as Hindi <date>") and the recipe to the "Used" table in the run summary.

## 8. FAST FORMAT (owner, 15 Dec 2026; wins over the 65-75 s recipe format above; job `"format": "fast"`, checked by `python3 -m shorts.recipecard check`)

The owner's brief for every Rupkothar Short (the topic always comes from the daily research):
1. **Length and pacing:** the script is 30-45 s with fast 1-2 s visual cuts and no slow pauses.
2. **Hook, first 2 seconds:** open at once on a close-up of the finished dish (or the exact cooking problem being solved) with a bold 3-5 word on-screen text (`hook.text`, drawn big for 2 s). The hook is the scroll-stopper picture of `shorts/hookart.py` (owner, 15 Dec 2026, from his screenshot): a brown label with a flame (`hook.label`, default "সেরা স্বাদে"), the dish name huge in glossy gold with an orange outline, marigolds and steam, and a red ribbon banner with the name in white (`hook.banner`, default the same text). It is on from the very first frame for 2.4 s, so it is also the first frame Shorts shows. `hook.art: false` falls back to plain text.
3. **Measurements on screen:** centered text for every exact measurement as its step happens, bilingual, e.g. "১ কাপ / 1 cup" (`segments[i].measure`: `{text, at, dur}`, at = seconds into the segment).
4. **Closing question:** the last segment ends as the dish is plated or served, with a short question in the last 2 s to make viewers comment.
5. **Title and description:** a short, clean bilingual title (Bengali + English) with NO hashtags; every relevant hashtag goes in the description.
The recipe card with the like/share/subscribe box (owner choice, 15 Dec 2026) still follows the plated shot as the final segment (`end_narration`), and recipe Shorts keep the top-left stage lists only if `overlay` is given.

How it is made:
- VideoExpress still makes 10 s clips (`clips_only`, rule 48). The job's `segments` (not `scenes`) are the Videosly segments, each about 4-5 s of narration (at most 12 Bengali words) cut from 2-3 slices of 1-2 s of the clips: `cuts: [{clip, start, end}]`. Make 5-7 clips so every step has its own.
- `python3 -m shorts.recipecard compose job.json ids.json` prints the `videosly_generate_video` composition (clips at 0.03, nothing else); run `python3 -m shorts.mixcheck` on it.
- After the render copy the segment lengths from `videosly_open_video` into `durations` (segments + 1), run `recipecard check` (it enforces 30-45 s, the hook, the cuts, the measures, the question, the title and the hashtags in the description), push the job to the daily branch, and publish with `upload-url.yml` (`recipe_job`, `job_ref`) as before. Hack Shorts use the same rules with `format` fast and no recipe card: leave `card` out only if you also drop `recipe_job` (then the Short is a plain upload, levelled to -14 LUFS).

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

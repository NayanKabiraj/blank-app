# Rupkothar Rannaghor (রূপকথার রান্নাঘর): the daily task

The owner asked for this on 12 Dec 2026: a second YouTube account, posting Bengali kitchen hacks and cooking recipes told as folk tales, in the spirit of a grandmother's bag of stories (*thakumar jhuli*), and looking clearly different from StorySutra's Hindi Cooking Hacks. The owner's choices were Bengali, a folk-art look, the name "Rupkothar Rannaghor", and 5 hack tales plus 2 recipe tales a week.

**Status:** SAMPLE stage (samples A and B, 12 Dec 2026, in the new look). Nothing is posted until the owner approves the sample. After that, one Short is posted a day.

**Channels:**
- Repository key `rupkotha`. The sign-in was stored on 12 Dec 2026 as `data/yt_token_account2.enc`; rename it to `yt_token_rupkotha.enc` when the series goes live.
- Videosly: the channel must be connected in the owner's Videosly account before Videosly can post to it. Until then the sample is assembled in Videosly but not posted.
- CuriousLoop and StorySutra are not affected.

> **Look changed, 12 Dec 2026 (owner):** "Don't like the style of image; make nostalgic 90s village style cooking videos, Bengali style; unique cooking hacks and new cooking recipes every day." The folk-art look and the ogre tale of the first sample are dropped.

## 1. What makes it different from StorySutra's hacks

| | StorySutra Cooking Hacks (rule 47) | Rupkothar Rannaghor |
|---|---|---|
| Language | Hindi, voice Aurora | **Bengali**, voice `ben-arfa-female` (Arfa, Bengali (IN); the owner may pick another) |
| Look | Anime-film watercolour, pastel green and gold, Dida | **Hand-painted gouache storybook illustration** of a 1990s Bengal village: visible brush strokes, paper grain, muted retro teal, mustard, brick red and cream |
| Shape | 5 quick hacks, one per clip | **3 hacks on one theme, each with its why** (hack days) or **one full recipe with quantities** (recipe days) |
| Sound | Village ambience, no music | Folk-style music `village-fireside` at 0.12, plus kitchen and village sounds at 0.6 |

**Style tag** (word for word, at the start of every image and video prompt; it is short so the shot word stays inside the first 40 words):
> Hand-painted gouache storybook illustration, nostalgic 1990s Bengal village, visible brush strokes, soft paper grain, muted retro teal, mustard, brick-red and cream colours, vertical 9:16.

## 2. Characters (fixed tags, repeated word for word)
- **THAKUMA:** "THAKUMA — 75, round kind face, round wire spectacles, silver hair in a low bun, off-white cotton saree with a broad green-and-gold border, a maroon woollen shawl, red-and-white shell bangles" (the shawl is for winter; in summer write a plain cotton saree)
- **TUNI:** "TUNI — 9-year-old girl, two black braids tied with red ribbons, mustard-yellow cardigan over a blue checked frock, a small red bindi"

Both are different from StorySutra's Dida and Tuktuk. Tuni never goes near hot oil or a blade; only Thakuma cooks with them.

## 3. Places and weather
- The thatched mud house, the swept courtyard, the pond, and the mud-walled kitchen with a clay chulha. Shots inside the kitchen carry the "Indoors only" line.
- Seasons follow the calendar: winter fog and shawls (Dec to Feb), summer mango shade, monsoon rain at most 2 days a week, autumn festive light.
- Morning for hack days, evening lantern light for recipe days.

## 4. Shapes (10 clips of 10 s, about 100 s)
**Hack day (5 a week):** 3 unique hacks on one theme (for example frying, storage or leftovers).

| # | Beat |
|---|---|
| 1 | The village first (wide), with a hook that names the 3 problems |
| 2-4 | Hack 1: the problem, the fix, the result |
| 5-6 | Hack 2: the problem and why, then the fix |
| 7-8 | Hack 3: the fix, then the why with the result |
| 9 | The reward shot and a comment question |
| 10 | Wide ending, with like, share and subscribe in Bengali and "কাল আবার…" |

**Recipe day (2 a week):** a Bengali dish that has not been made on either channel, in season.

| # | Beat |
|---|---|
| 1 | The village first, with the dish named |
| 2-8 | Ingredients with quantities, then each step with heat and time, with the quantities spoken |
| 9 | Breaking or tasting the dish, and a comment question |
| 10 | Wide ending as above |

The recipe day carries a validated `recipe` block (rule 44).

Narration is 20-30 Bengali words per clip, in simple spoken Kolkata Bengali. The closing request (rule 8) is spoken in Bengali inside clip 10.

## 5. The hacks and recipes
- **Hack days (5 a week):** apply `shorts/VILLAGE_HACKS_TASK.md` "Unique hacks that teach" in full:
  - not the usual tips, and checked against the top search results;
  - a sourced why;
  - what it saves;
  - a visible change;
  - rescue hacks are preferred;
  - two sources, with statuses in `notes`.
  - Never repeat a hack used on either channel (check both "used" tables).
- **Recipe days (2 a week, for example Wednesday and Sunday):** a traditional or new Bengali dish, in season. The job carries a validated `recipe` block (rule 44: exact quantities, heat, minutes) and shows the quantities in the narration. Recipes are never repeated, including ones made earlier by the stopped Village Kitchen series (`data/videoexpress/history.json`).
- **Safety (rule 4):** never health remedies, medicine, chemicals, gas or electricity tricks, or anything unsafe for children to copy.

## 6. How it is made (the same pipeline as the other channels)
1. Write the job: `kind` drama, `ambient` true, `music` false, `clips_only` true, `outro` false, `language` bn, `channel` rupkotha, 10 scenes of `seconds` 10, `series` RupkotharRannaghor, contextual `context`, hashtags and tags (rule 12; seeds in Banglish and Bengali, `seo-research.yml` with hl=bn gl=IN). Validate it with `python3 -m shorts.videoexpress validate`.
2. Make the clips with `videoexpress.yml` (`clips_only`; it can join the day's batch). QA one frame per clip. Remake only bad clips with `keep_clips`.
3. Assemble in Videosly:
   - language bn, voice as above, captions `whirl` at 80;
   - music `village-fireside` at 0.12;
   - each clip as `{media: "ve:<id>", volume: 0.6}`.
   - Check the mp4's frames and loudness.
4. Post with `videosly_post_video` to the Rupkothar Rannaghor channel straight away, with NO scheduledAt, privacy private and `aiGenerated` true. Then set YouTube's `publishAt` at a free release slot with `video-meta.yml` (channel `rupkotha`), and add the video to the playlist "RupkotharRannaghor" with `playlist.yml`.
5. Add the hack or recipe to the "Used" table below.

## Used (never repeat)
| Date | Video | Hack or recipe |
|---|---|---|
| 2026-12-12 | SAMPLE (folk-art look, dropped): Bhombol and the too-hot curry | too-spicy food: milk or doi rather than water; whisked doi stirred into the curry on a low flame (casein; Capsaicin page VERIFIED) |
| 2026-12-12 | SAMPLE A: three frying hacks | dry-roast soggy muri; cut brinjal into salt water; pat fish dry before frying |
| 2026-12-12 | SAMPLE B: recipe | Koraishutir Kochuri |

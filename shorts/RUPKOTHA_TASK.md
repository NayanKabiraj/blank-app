# Rupkothar Rannaghor (রূপকথার রান্নাঘর): the daily task

The owner asked for this on 12 Dec 2026: a second YouTube account, posting Bengali kitchen hacks and cooking recipes told as folk tales, in the spirit of a grandmother's bag of stories (*thakumar jhuli*), and looking clearly different from StorySutra's Hindi Cooking Hacks. The owner's choices were Bengali, a folk-art look, the name "Rupkothar Rannaghor", and 5 hack tales plus 2 recipe tales a week.

**Status:** SAMPLE stage. Nothing is posted until the owner approves the sample. After that, one Short is posted a day.

**Channels:**
- Repository key `rupkotha`. The sign-in was stored on 12 Dec 2026 as `data/yt_token_account2.enc`; rename it to `yt_token_rupkotha.enc` when the series goes live.
- Videosly: the channel must be connected in the owner's Videosly account before Videosly can post to it. Until then the sample is assembled in Videosly but not posted.
- CuriousLoop and StorySutra are not affected.

## 1. What makes it different from StorySutra's hacks

| | StorySutra Cooking Hacks (rule 47) | Rupkothar Rannaghor |
|---|---|---|
| Language | Hindi, voice Aurora | **Bengali**, voice `ben-arfa-female` (Arfa, Bengali (IN); the owner may pick another) |
| Look | Soft anime watercolour, Dida in a daylight kitchen | **Bengal folk-art scroll painting**: bold black outlines, flat earthy colours, floral vine borders, aged paper texture |
| Shape | 5 hacks shown one per clip | **A tiny folk tale in which ONE hack saves the day**, then Thakuma explains why it works |
| Sound | Village ambience, no music | Folk-style music `village-fireside` at 0.12, plus clip sounds at 0.6 |

**Style tag** (word for word, at the start of every image and video prompt; it is short so the shot word stays inside the first 40 words):
> Bengal folk-art scroll painting (patachitra style), bold black outlines, flat vermilion, indigo, ochre and leaf-green colours, floral vine borders, aged paper texture, vertical 9:16.

## 2. Characters (fixed tags, repeated word for word)
- **THAKUMA:** "THAKUMA — 75, round kind face, round wire spectacles, silver hair in a low bun, white saree with a broad red border, a patterned kantha-stitched cloth bag on her lap"
- **TUNI:** "TUNI — 9-year-old clever girl, two black braids tied with red ribbons, yellow frock with tiny white flowers, a small red bindi"
- **The tale's guest:** a new comic character each time, for example BHOMBOL the friendly ogre, a forgetful king, a greedy fox, or a talking myna bird. Always gentle and funny, never scary.

## 3. Rules for the stories (copyright and honesty)
- Tales are **invented**, or retold from the 1907 book *Thakumar Jhuli* by Dakshinaranjan Mitra Majumder. Before using the book, verify that it is public domain (the author died in 1956) and name the tale in `notes`.
- Never copy any animated adaptation: no character designs, no theme music, no channel name, no episode titles.
- The tale is labelled as a tale: "অনেক দিন আগে…" ("long ago…"), never presented as history.
- No real gods, no rituals, no politics.

## 4. Shape (10 clips of 10 s, about 100 s)
| # | Beat | Shot |
|---|---|---|
| 1 | Night, lantern-lit courtyard; Thakuma opens the bag; the hook names the tale and promises a kitchen trick | wide |
| 2 | An object from the bag (a chilli, a pot, a grain of rice) opens the tale | close-up |
| 3 | The tale's world (a palace, a market, a forest hut); the guest arrives | aerial or high-angle |
| 4 | The kitchen problem happens (too spicy, burnt, soggy, lumpy, spoiled) | medium |
| 5 | The wrong fix fails (this is the open loop) | low-angle |
| 6 | Tuni gets the idea | over-the-shoulder |
| 7 | The fix works; a visible change | close-up |
| 8 | The fix applied to the food, with a before and after and the practical detail (amount, heat, timing) | high-angle |
| 9 | Back in the courtyard: Thakuma's "why" (the science in plain words) | medium |
| 10 | Goodnight wide shot; a comment question, like, share and subscribe in Bengali, "কাল আবার…" | wide |

Narration is 20-30 Bengali words per clip, in simple spoken Kolkata Bengali. The closing request (rule 8) is spoken in Bengali inside clip 10; there is no separate English segment.

## 5. The hacks and recipes
- **Hack tales (5 a week):** apply `shorts/VILLAGE_HACKS_TASK.md` "Unique hacks that teach" in full:
  - not the usual tips, and checked against the top search results;
  - a sourced why;
  - what it saves;
  - a visible change;
  - rescue hacks are preferred;
  - two sources, with statuses in `notes`.
  - Never repeat a hack used on either channel (check both "used" tables).
- **Recipe tales (2 a week, for example Wednesday and Sunday):** a traditional Bengali dish cooked inside the tale (the palace cook's *pithe*, the farmer's *alu posto*). The job carries a validated `recipe` block (rule 44: exact quantities, heat, minutes) and shows the quantities in the narration. Recipes are never repeated, including ones made earlier by the stopped Village Kitchen series (`data/videoexpress/history.json`).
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
| 2026-12-12 | SAMPLE: Bhombol and the too-hot curry (not posted) | too-spicy food: milk or doi rather than water; whisked doi stirred into the curry on a low flame (casein; Capsaicin page VERIFIED) |

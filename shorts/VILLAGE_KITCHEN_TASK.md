# Village Kitchen Shorts: the daily task (research + instructions)

> **STOPPED, 12 Dec 2026 (owner):** "stop making the village kitchen story videos, only make the kitchen hack". Do not make these Shorts. This file stays as the reference for the village world, characters, weather rotation and style tag (section 2) that `shorts/VILLAGE_HACKS_TASK.md` uses.

The owner asked for this on 11 Dec 2026: "start with a scene which shows the village first, then get into the details; not all scenes will have rain; make this a research and instructions file which gives this kind of video every day and makes them more interesting."

**What it makes:** one 60-second vertical Short a day. It is a hand-drawn, nostalgic Bengal village from the 1990s, with a grandmother cooking a real recipe. The sound is cooking and village sounds only, with no talking, plus the repository's closing line (rule 8).

**Approved reference video:** `shorts/videoexpress/examples/luchi_village_short_job.json`, "Dida's Rainy Morning Luchi". Copy its structure, never its exact shots. Its style tag still says "rainy-morning mood"; new jobs use the weather-neutral tag in section 2.

**Where it posts:** see "Posting" at the end. The owner cannot create more channels, so these go to an existing channel as a series.

---

## 1. Research (11 Dec 2026, with statuses)

| Finding | Status | Source |
|---|---|---|
| Hand-drawn "village kitchen" Shorts form a real, growing niche. One channel, created Jan 2026, shows about 26.6k subscribers and 10.7M views on 18 Nov 2026 | PARTIALLY VERIFIED (third-party tracker, from search results) | vidiq.com/youtube-stats/channel/@indianghiblikitchen |
| An AI-animated Indian village channel ("cozy animated cooking, rainy season vibes, traditional recipes, family moments, relaxing countryside scenes") lists about 140k subscribers and 56 videos, joined 1 Jul 2026 | PARTIALLY VERIFIED (third-party tracker) | vling.net channel-info pages |
| The owner's reference Short (rainy village tea stall, hand-drawn, AI-labelled) showed 5.6k likes and 52 comments on screen | VERIFIED from the owner's own screenshots, not opened by Claude | owner screenshots, 11 Dec 2026 |
| No-talking cooking ASMR is a long-running format, and short compilations are reported to be growing | PARTIALLY VERIFIED (press and vendor blogs) | goodmorningamerica.com, filmdaily.co, lensgo.ai |
| AI-animated Indian Shorts can reach very large audiences (one comedy channel reports about 2 billion views); press calls much of it "AI slop" | PARTIALLY VERIFIED (press) | business-standard.com, ibtimes.com |
| Views, retention and the top hooks of competitors | NOT PUBLICLY VERIFIABLE from here: youtube.com is blocked on this network, and vidIQ has 1 credit | none |

**What this means for us:**
- The look alone is not a moat. Many channels already have a hand-drawn village with rain.
- Our difference has to be three things:
  1. **Real, cookable recipes**, with exact quantities on screen and in the description.
  2. **A small wordless story in every video**, with recurring characters viewers get attached to.
  3. **Variety of season, weather and place** across the week.
- The press criticism of "AI slop" plus YouTube's repetitive-content policy is exactly why no two days may look alike (section 5).

**Re-research every Sunday** (weekly run, `shorts/WEEKLY_RESEARCH.md`):
- Use web search for new village, cozy or cooking animation Shorts.
- If vidIQ credits allow, run `vidiq_outliers` on "village cooking animation".
- Run `viral-research.yml` and `seo-research.yml` on the week's recipe names.
- Write the findings into the table above with a date and a status.
- Never copy a title, character, frame or channel branding: copy the TYPE only.

## 2. The fixed world (continuity bible)

Paste these strings **word for word**.

**Style tag:** weather-neutral, at the start of every image and video prompt. Weather and time of day go into each shot, never into the style tag.

> Hand-drawn Japanese anime-film look, lush watercolour backgrounds with soft brush texture, soft cel-shaded characters with simple gentle faces, big soft clouds and dappled sunlight through leaves, warm pastel-green and golden colours, nostalgic 1990s Bengal village, vertical 9:16.

(Owner, 11 Dec 2026: "make them Ghibli style". The look is described by its features: lush watercolour backgrounds, soft cel shading, gentle faces, big clouds and dappled light. The studio's name is never put in prompts, titles, tags or descriptions, because the model follows the described features better and naming the studio implies a connection that does not exist. Earlier videos used the softer "Warm hand-drawn animated-film look …" tag.)

**Characters:** a job may use 1 to 3, as the validator allows.

| Name | Identity tag (word for word) |
|---|---|
| Dida | DIDA — 70, kind round wrinkled face, silver hair in a low bun, white cotton saree with a thin red border, one thin gold bangle on each wrist; voice: none |
| Tuktuk | TUKTUK — 7-year-old boy, big curious eyes, messy black hair, faded sky-blue half-sleeve shirt and brown shorts, barefoot; voice: none |
| Dadu | DADU — 74, thin and tall, short white beard, round wire glasses, white kurta and a checked green gamchha over one shoulder; voice: none |
| Mishti | MISHTI — a small ginger-and-white village cat with a crooked tail and one white paw, always curious about food; voice: none |

**The home:**
> a thatched mud house with a front veranda, a swept mud courtyard with a tulsi platform, banana trees and a coconut palm, a bamboo fence, a pond with a stone ghat, green paddy fields beyond

**The kitchen:**
> a mud-walled village kitchen with a small wooden window, a clay chulha stove with burning firewood, a black iron karahi, brass and steel pots on a wooden shelf, a bundle of firewood in the corner

**Rule from the v1 review:** every indoor shot also says the following, otherwise the model may put the person outdoors:
> Indoors only: the brown mud wall and the small wooden window are directly behind, no trees, no sky and no open courtyard in the frame.

## 3. The shape of every video (60 s, 9 shots of 5-6 s plus the 8 s closing clip)

| # | Beat | Rules |
|---|---|---|
| 1 | **The village first** (wide shot) | Today's weather and time of day, with something moving: smoke from the kitchen, ducks on the pond, a cycle on the lane, mist lifting, kites. It must be a living picture, not a still postcard. |
| 2 | **Into the home** (medium or wide) | A character arrives or starts something, for example Dida carrying vegetables from the garden, Tuktuk running in, Dadu with a fish from the pond. **This plants the open loop:** what is she making? |
| 3 | **Ingredients** (top-down) | Label: the quantities (at most 2 lines). |
| 4-5 | **Preparation** (close-up, extreme close-up) | Cutting, grinding on the sil-batta, kneading, rolling. Hands-only extreme close-ups look best. Label: the key step and time. |
| 6 | **The sizzle peak** (close-up) | Hot oil, tempering, bubbling, steam. This is the most satisfying shot. Label: heat and time. |
| 7 | **The small story beat** (medium two-shot or over-the-shoulder) | The wordless moment of the day (section 4). |
| 8 | **The reveal** (extreme close-up) | Tearing, pouring, breaking: steam and texture. |
| 9 | **The calm ending** (wide shot) | People eating together, or the village settling down. The closing clip holds on this place. Write it with `outro_image_prompt` and `outro_video_prompt` so it never drifts away from the characters. |

**Other rules:**
- Shot types alternate, and the validator needs at least 4 different ones.
- Each shot has one action.
- Every video prompt ends with a `Sound:` line that names the real sounds: sizzle, crackle, kneading, birds, cycle bell, pond frogs. Write "No one speaks", plus "No music. No subtitles. No on-screen text."

## 4. Make every video interesting: the wordless story

Every video carries **one small want, one small obstacle and one payoff**, all shown and never spoken (`dopamine-storyteller`, rule 23). The viewer should wonder "will he get one?" or "what is she making?" in the first 10 seconds and get the answer by the end.

Story beats to rotate (never the same one twice in 7 days):
- Tuktuk sneaks a hot piece too early, blows on his fingers, and Dida pretends not to see.
- Mishti the cat inches toward the fish, and Dadu gently lifts her away.
- A power cut: Dida lights the hurricane lantern and the cooking goes on in its glow.
- The first mango of the summer falls from the tree and Tuktuk runs to fetch it for the chutney.
- A neighbour's child peeps over the bamboo fence, and Dida hands over a plate.
- Tuktuk tries to roll a luchi and it comes out shaped like a map; Dida fries it anyway.
- Dadu comes back from the field in the drizzle; tea and a snack are waiting.
- A festival evening: alpana patterns on the floor and diyas in the courtyard while the sweets cook.
- Tuktuk helps grind spices on the sil-batta, gets turmeric on his nose, and both laugh without words.
- The rain stops, a rainbow appears over the paddy, and the plates come out to the veranda.

## 5. Variety rules (anti-repetition, YouTube policy)

- **Weather mix over any 7 days:** at most 2 rainy days. Rotate through:
  - foggy winter morning
  - crisp winter afternoon sun
  - golden summer evening
  - hot still summer noon under the mango tree
  - monsoon rain
  - after-rain mist with puddles
  - festival night with lamps
- `"rain": true` (the rain sound bed) **only** on days when it actually rains in the picture.
- **Place mix:** the kitchen is the main room, but each video also uses one other place: courtyard, pond ghat, veranda, mango tree, paddy-field edge, village haat, tulsi platform.
- **Season fit:** in December, use winter food (nolen gur payesh, pithe, gajar halwa, khichuri on a foggy day, bharta from fire-roasted brinjal). In monsoon, use khichuri, fritters and chai. In summer, use aam panna, mango chutney, panta bhat.
- **History:** never repeat a recipe or a story beat. Check `data/videoexpress/history.json` and section 7 before choosing.
- **Weekly mix:** Dida in every video; Tuktuk in about 5 of 7; Dadu and Mishti twice a week each.

## 6. Recipe rules (accuracy first, rule 44)

- The job carries a `recipe` block that `python3 -m shorts.videoexpress validate` passes: quantities, units, heat and minutes, every ingredient shown, and egg or meat safety.
- Write the method from a page actually opened (Wikipedia works on this network). Quantities agreed across several recipe sites in search results are marked PARTIALLY VERIFIED in `notes`. Never invent a number.
- Meat and fish need `safety.internal_temp_c` plus a source. If none can be opened, choose a vegetarian recipe that day.
- On-screen labels go on at most 4 shots, with at most 2 short lines each. The full recipe goes in the description.

## 7. Calendar: the next 14 days (recipe · weather · place · story beat)

| Day | Recipe | Weather and time | Extra place | Story beat |
|---|---|---|---|---|
| 1 | Luchi and aloo dum ✅ made | monsoon morning rain | veranda | Tuktuk waits hungrily |
| 2 | Nolen gur payesh (date-palm jaggery rice pudding) | foggy winter dawn | courtyard: the gur seller's cycle | Tuktuk licks the gur spoon |
| 3 | Begun pora (fire-roasted brinjal mash) | crisp winter afternoon sun | tulsi platform | Mishti sniffs the smoky brinjal |
| 4 | Fulkopi'r singara (cauliflower samosa) | golden winter evening | pond ghat | the map-shaped samosa |
| 5 | Patishapta pithe (rolled crepes with coconut-jaggery filling) | festival evening with diyas | courtyard with alpana | neighbour's child at the fence |
| 6 | Bhuna khichuri with begun bhaja | drizzle, then mist | veranda | power cut and lantern |
| 7 | Jhal muri and lemon tea | clear sunny noon | village haat | Dadu buys muri at the haat |
| 8 | Aloo posto (potatoes in poppy-seed paste) | winter morning sun | sil-batta in the courtyard | turmeric on Tuktuk's nose |
| 9 | Koraishutir kochuri (green-pea kachori) | foggy morning | paddy-field edge | Dadu brings fresh peas |
| 10 | Gajar halwa in a brass kadhai | golden evening | veranda | Tuktuk stirs, Dida guides his hand |
| 11 | Pithe puli (stuffed dumplings) | cold clear night, lantern light | kitchen only | Mishti asleep by the warm chulha |
| 12 | Doi chire (flattened rice, curd and gur) | bright morning | mango tree | quick breakfast before school |
| 13 | Cholar dal with coconut | after-rain mist | pond ghat | rainbow over the paddy |
| 14 | Masala chai and peyaji (onion fritters) | monsoon evening rain | veranda with Dadu | Dadu home from the field |

Every recipe still goes through section 6 before a job is written.

## 8. The daily procedure (token-lean, rule 21)

1. Choose: take the next row of the calendar. Read `strategy/learnings.md` and the brief, and swap the row if a learning says so. Record `Learning applied:`.
2. Research the recipe: open one reliable page (Wikipedia) for the method. Gather quantities from several recipe sites; status PARTIALLY VERIFIED unless a page was opened.
3. Write the job by copying `luchi_village_short_job.json`:
   - `kind` drama, `ambient` true, `music` false, `native_volume` 1.0
   - `rain` true only when the picture has rain
   - `ratio` 9:16, `channel` per Posting
   - the fixed style tag and character tags
   - 9 shots following section 3, plus `outro_image_prompt` and `outro_video_prompt`
   - the recipe block, the upload block and notes with sources and statuses
4. Validate: `python3 -m shorts.videoexpress validate <job>` must print `JOB OK`.
5. Make: dispatch `videoexpress.yml` ONCE with `job_file` and `publish` false.
6. QA: take a frame every 2.5 s and check:
   - indoor shots are really indoors
   - faces and clothes match the tags
   - no stray letters, and labels are readable
   - the ending holds on the characters
   - loudness: mean about -19 dB, peak at most -1 dB
7. Fix only what is wrong: put the good clips' library ids in `keep_clips` and remake only the bad shots. Re-ordering costs nothing.
8. Send for approval: send the video to the owner. Upload only after the owner's yes (or when the owner sets this series to auto-publish).
9. Clean: `python3 -m shorts.cleanup --outputs`, then `git reflog expire --expire=now --all && git prune --expire=now` if an MP4 was fetched (rule 41).

## 9. Packaging

- **Title** (at most 65 characters): `<Dish> in Dida's Village Kitchen | <Weather or Season> ASMR`, for example "Nolen Gur Payesh in Dida's Village Kitchen | Foggy Winter ASMR".
- **Description:**
  - one line of the scene
  - the full recipe with quantities
  - the question "Which dish takes you back to your childhood?"
  - the subscribe line "Some flavours never leave our memories."
  - "This video is AI-generated (fiction)."
- **Tags:** 5-8 tags: the dish name, "bengali recipe", "village cooking", "cozy animation", "90s nostalgia", plus the season.
- **Pinned comment:** ask for tomorrow's dish ("Dida asks: what should she cook tomorrow?"), so the comments feed the calendar.
- **Thumbnail:** the sizzle-peak frame or the reveal frame, with 2-3 words such as "DIDA'S LUCHI".
- **Playlist:** "VillageCookingStories".

## 10. Posting (decided by the owner, 11 Dec 2026)

- Every Village Kitchen Short goes to **StorySutra** as its **second upload of the day** (CLAUDE.md rules 16 and 46). In the job, set `"channel": "storybook"`, `"playlist": "VillageCookingStories"` and `"series": "VillageCookingStories"`, and dispatch `videoexpress.yml` with `publish` true.
- It goes up public at the next release slot (rule 33) with the synthetic-content label. The playlist is created on the first upload and each new video is added to it (`shorts/playlist.py`).
- If the result says the playlist "needs the YouTube 'manage' permission", the video is still uploaded. Print `python -m shorts.ytauth banner` for the owner (rule 14). After the owner authorizes StorySutra once more, the playlist step works.
- Videos that missed the playlist are listed in `data/videoexpress/history.json` with their `video_id` and `playlist`. Add them with `python -c "from shorts import playlist; print(playlist.add('<id>', \"VillageCookingStories\", 'storybook'))"`.
- The API quota is shared, about 6 uploads a day, and each playlist add costs 50 units. If YouTube refuses an upload, it waits in `videos/unpublished/` (flush-queue).


## Contextual hashtags and tags (owner, 11 Dec 2026; CLAUDE.md rule 12)
Never use a generic tag set. For every video:
1. Dispatch `seo-research.yml` (at most 6 queries) with this video's own seeds: the dish name in English and in the local name, "<dish> recipe", "<dish> with <side>", the weather or season ("rainy day cooking", "winter breakfast").
2. Give the job a `context` list: 8-15 phrases about THIS video (dish, sides, ingredients, hacks, place, weather, season, series), and a `series_hashtag`.
3. Run `python -m shorts.contextual apply job.json data/seo/latest.json`. It keeps only autocomplete phrases whose words all come from the video's context (no other channels' names, no dishes or products that are not in the video) and writes:
   - the title with 2 hashtags at the end
   - 3-5 hashtags at the end of the description
   - 5-8 tags
   If the SEO run failed it says "SEO data NOT AVAILABLE" and uses the context phrases only.
4. The validator rejects a series job without them. For a Videosly post, pass the same title, description, tags and hashtags (`python -m shorts.contextual show ...`).

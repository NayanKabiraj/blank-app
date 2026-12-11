# The Nostalgic Kitchen: channel plan (started 11 Dec 2026)

> **Update, 11 Dec 2026 (owner review):** the approved look is now the hand-drawn Bengal village with Dida and Tuktuk, opening on the village, with weather that varies. The daily instructions live in `shorts/VILLAGE_KITCHEN_TASK.md`. Videos post as a series on StorySutra because no new channel can be created. The photoreal identity below is kept as history.

This plan follows the owner's brief "Master autonomous AI cooking YouTube channel" of 11 Dec 2026. It covers 1990s Indian home cooking, shown as cinematic cooking with ASMR sound and no talking.
The same rules apply as everywhere in this repository: never fabricate (rule 4), every video is made in VideoExpress (rule 43), recipes are validated (rule 44), and the closing line ends every video (rule 8).
**Nothing is published until the owner approves it.** This brief overrides the repository's public-upload default for this channel.

## 1. Identity

| | |
|---|---|
| Name | The Nostalgic Kitchen |
| Promise | Step into a 1990s family kitchen: real recipes, real sounds, no talking. |
| Look (style tag, pasted word for word into every prompt) | "Photorealistic 1990s Indian home-kitchen film look, warm amber and earthy colour grading, soft morning sunlight through a wooden window, light analogue film grain" + the ratio |
| Fixed set (continuity) | THE KITCHEN: a lime-washed pale green wall, a wooden window with iron bars, a dark wooden worktop, brass and steel pots on a wooden shelf, a clay water pot |
| Fixed "presenter" | DIDA'S HANDS: an elderly woman's hands with one thin gold bangle on each wrist and a white cotton saree with a thin red border. Only the hands are ever shown, never a face, so there is no persona and nothing to mismatch. |
| Hero utensils | a black iron karahi, a brass bowl, steel katoris, a wooden rolling board and pin, a stone sil-batta |
| Sound | the clips' own cooking sounds at full level: no narration, no music and no rain bed (`music: false`, `rain: false`, `native_volume: 1.0`). On-screen text is limited to the quantity, heat and time labels. |
| Avoid | modular kitchens, induction or non-stick pans, plastic, cartoon looks, flashy transitions, faces |
| Closing | the closing-line clip (rule 8) on a quiet wide shot of the kitchen. It is the only spoken words. The description carries the subscribe line "Some flavours never leave our memories. Subscribe for more recipes from the kitchens of the 90s." |

## 2. Series (playlists)

A. Grandma's 90s Kitchen · B. Forgotten Childhood Recipes · C. Rainy Day Cooking ASMR · D. Traditional Indian Breakfast · E. Satisfying Food Transformations · F. Peaceful Cooking Moments · G. Traditional Bengali Recipes

## 3. Research so far (11 Dec 2026, honest status)

- **The niche exists and is crowded with AI channels.** Examples: AI "Ghibli-style" Indian village kitchens, such as Indian Ghibli Kitchen, which vidIQ lists at about 26.6k subscribers and 10.7M views by 18 Nov 2026; miniature village cooking; and older real-footage channels such as Village Cooking Channel. Status: PARTIALLY VERIFIED. These figures come from third-party trackers, seen in search results only.
- **No-talking cooking ASMR is a long-running format.** Short compilations are reported as growing. Status: PARTIALLY VERIFIED, from press and vendor blogs in search results. I found no authoritative 2026 ranking.
- **Our angle against the AI competition:** photoreal 1990s Indian home kitchen (not animated, not miniature), recipes you can actually cook (exact quantities on screen and in the description), and a recurring set and hands.
- **Not available today:** youtube.com is blocked on this network and the vidIQ account has 1 credit, so views, retention, comments and thumbnails of competitors were NOT examined. They are NOT PUBLICLY VERIFIABLE from here.

## 4. The first seven days

Each day has 1 Short (9:16, 45-60 s, 7-10 shots of 5-6 s) and 2 long-form videos (16:9, 6-10 min). The long-form videos are planned only; see section 6.

| Day | Short (series) | Long-form 1 | Long-form 2 |
|---|---|---|---|
| 1 | **Bengali Luchi** (G, A). Job `shorts/videoexpress/examples/luchi_asmr_short_job.json` | Luchi with Aloo Dum, Sunday breakfast (G) | Masala Chai and Onion Pakora on a rainy evening (C) |
| 2 | Ghee-roasted Aloo Paratha with white butter (D) | Rajma Chawal, Sunday lunch (A) | Homemade Ghee from malai (E) |
| 3 | Mustard-seed tadka for Tomato Dal (E) | Idli with Coconut Chutney and Sambar (D) | Begun Bhaja and Musur Dal (G) |
| 4 | Suji Halwa in a brass kadhai (B) | Masala Dosa on an iron tawa (D) | Kheer, slow-cooked in a brass pot (A) |
| 5 | Crispy Samosa folding and frying (E) | Chole Bhature (A) | Bread Pakora and tiffin-box memories (B) |
| 6 | Rainy-day Khichuri with fried egg (C, G) | Poha and Jalebi, Indore-style breakfast (D) | Paneer Butter Masala, 90s restaurant style (A) |
| 7 | Gajar Halwa, winter special (B) | Sunday Mutton Curry (G); needs a meat-safety source (rule 44) | A Peaceful Cooking compilation of the week's best shots (F) |

Choice rules: visual hook first (sizzle, puff, pour or tear), nostalgia, a recipe a viewer can cook, and search phrases checked with `seo-research.yml` before each build ("SEO data NOT AVAILABLE" if it fails). December fits winter recipes (days 6 and 7). Every recipe goes through `validate_recipe` before any clip is made.

## 5. Production workflow (built on what the repository has)

1. Research: `viral-research.yml` and `seo-research.yml` (free) for the day's candidates, plus web search.
2. Choose and validate: write the `recipe` block; `python3 -m shorts.videoexpress validate` checks quantities, units, heat and minutes, food safety and that every ingredient is shown.
3. Shot list: a `kind` drama job with `ambient: true`. It has 1-3 fixed tags (hands, hero utensil), the style tag in every prompt and the shot tags S01... Each shot is one action with a "Sound:" line describing the cooking sounds, and shot types alternate.
4. Clips: VideoExpress (direct network route), one 5-6 s clip per shot, never one long clip.
5. Sound: the clips' own sound at full level, loudness-normalised to -14 LUFS. There is no synthetic sound (a rain bed only for the Rainy Day series). If the site's sounds turn out unnatural, the next step is real recorded or licensed foley (section 6).
6. Assembly: the clips are joined in recipe order and the labels and closing clip are added (`runner.finish_audio` / `burn_text`). Each stage can be re-run alone: a single shot can be remade, then the mix re-run.
7. QA: a contact sheet of frames (`shorts/videoexpress/qa.py`) is checked for hands, utensils, food continuity and stray text. Loudness and peaks are measured.
8. Packaging: title, description with the full recipe, tags, pinned comment and thumbnail concept (section 7).
9. Approval: the sample goes to the owner. Upload happens only after the owner's yes, to the channel the owner connects.
10. Analytics: once uploads exist, the weekly report reads real YouTube numbers. Nothing is estimated.

## 6. Limits to clear before the full daily schedule

- **No YouTube channel for The Nostalgic Kitchen is connected.** The repository can post to CuriousLoop (`main`), StorySutra (`storybook`) and ScaryStories. The owner must create or choose the channel and authorize it (`python -m shorts.ytauth`), or connect it in Videosly. Until then videos are samples only.
- **Long-form (6-10 min) is not ready.** Rule 43 pauses long-form until VideoExpress supports it. One 8-minute video is about 80-95 clips of 5-6 s, roughly ten times a Short. The VideoExpress credit cost per clip has NOT been measured. Proposal: make one Short first, measure credits and time, then decide whether 2 long-form videos a day is affordable. The brief itself says to prefer one excellent Short and one long-form video over three weak ones.
- **ASMR realism:** the sound of every clip comes from the video model. Whether it sounds natural has to be judged by ear, which Claude cannot do. If it doesn't, licensed or self-recorded foley (chopping, sizzling, kneading) is the honest fix, not more synthesis.
- **Rule 33** (spaced public releases) and **rule 16** (daily quota) were written for the other channels. Uploads for this channel need the owner's approval, and the API quota (about 6 uploads a day) is shared.

## 7. Packaging for Day 1: "Dida's Sunday Luchi"

- Title options: "Bengali Luchi Like Grandma Made | 90s Kitchen ASMR" · "Puffy Bengali Luchi from a 90s Kitchen (No Talking)" · "The Sound of Sunday Luchi | Bengali Cooking ASMR"
- **Recommended:** "Bengali Luchi Like Grandma Made | 90s Kitchen ASMR" (52 characters)
- Keywords: luchi recipe, bengali luchi, puffed luchi, cooking asmr, 90s kitchen, indian breakfast, grandma recipes
- Hashtags: #luchi #bengalifood #cookingasmr #shorts
- Thumbnail: an extreme close-up of one luchi ballooning in the dark karahi, amber light, steam. Text "PERFECT PUFF" (2 words), high contrast, one subject.
- Pinned comment: "Which breakfast reminds you of your childhood? Tell us and we might cook it next."
- Playlist: Traditional Bengali Recipes, plus Grandma's 90s Kitchen
- Subscribe line: "Some flavours never leave our memories. Subscribe for more recipes from the kitchens of the 90s."
- Recipe status: the method (maida, water and ghee, fried one at a time, oil spooned over, flipped, golden, served hot with aloo dum) is VERIFIED from en.wikipedia.org/wiki/Luchi, opened 11 Dec 2026. The quantities (250 g maida, 2 tbsp ghee, about 150 ml water, 30 min rest, hot oil on medium-high, about 40 s each) are PARTIALLY VERIFIED: they agree across several recipe sites in search results, but those sites are blocked on this network and were not opened.

## 8. Monetization path (no promises)

The YouTube Partner Program requires meeting YouTube's current thresholds, which should be re-checked on YouTube's own help pages before planning, as they change. Original, recipe-accurate, non-template videos matter more than volume for the "reused/repetitive content" review. Other revenue (cookware affiliates, sponsorships, a recipe e-book, memberships) comes after there is an audience. No income is estimated or promised.

## 9. Daily report template

Research → chosen recipes and why → Short status → long-form status → sound status → thumbnail → SEO → QA results → credits used (measured, from the site) → approval status → publishing status.

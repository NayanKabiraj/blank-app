# Wildlife production system (owner's document, 30 Dec 2026)

The owner's file is kept word for word below. It is stored here, not as the root `CLAUDE.md`, because that file holds this repository's own rules. How the two fit together:

| Point | What applies |
|---|---|
| Language | Hindi (`language: hi`), because both channels are Hindi. The document's default is `en`. |
| Narrator | Arjun (`hin-arjun-male`), owner, 30 Dec 2026. |
| Story source | Corbett's chapters, retold in our own words; facts from the book alone are labelled PARTIALLY VERIFIED (confidence Medium). |
| Tiger or leopard with a person | Never in one calm frame. Encounters are told with separate shots. |
| Uploads | Private until the owner releases a film. |
| Sections 5 and 9 (reference sheets, stills first) | The text-to-video route has no reference image input, so the fixed `seed_prompt` carries consistency. Stills first is available on the image-to-video route. |
| Folders | `episodes/<slug>/` as in section 2; code in `episodes/scripts/`. MP4, WAV and image assets are never committed (rule 41). |

---

# CLAUDE.md — Wildlife Documentary Video Production System
**Purpose:** Instructions for Claude Code to plan, write, generate, assemble, and quality-check 10–15 minute YouTube wildlife documentaries.
**Style:** Near-photoreal wildlife cinematography with a graphic-novel (comic) layer.
**Goal:** Accurate, emotional, gripping stories that hold viewers to the end.

> Place this file in the project root as `CLAUDE.md`. Claude Code must read it fully before starting any episode, and follow the stages in order. Never skip a quality gate.

---
## 0. HOW TO START AN EPISODE
When the user says something like *"Make an episode about <species> in <place>"*:
1. Create `episodes/<episode_slug>/` from the folder template (Section 2).
2. Fill `config.yaml` from the user's request. Ask **at most one** question, only if the species or setting is missing. Use defaults for everything else.
3. Run Stages 1 → 10 in order. Stop after each **Human Review** stage and wait for approval.
4. Show a short status update after each stage: what was created, gate result, next step.

Defaults:
```yaml
runtime_minutes: 12
tone: tense + wonder
dialogue_mode: A            # A = narrator only, B = narrator + thought captions, C = animals talk
inner_voice_panels: 4       # used only in mode B
aspect_ratio: "16:9"
resolution: "1920x1080"
fps: 24
language: en
```

---
## 1. NON-NEGOTIABLE RULES
1. **Facts are real; the story is dramatized.** Biology, behaviour, diet, range, predators, and conservation status must be accurate. Characters, names, and exact events may be fictional composites. Mark anything invented as `[DRAMATIZED]`.
2. **One hero, one question.** One central animal or family and one survival question, set up in the first 30 seconds and answered only at the climax.
3. **Something new every 20–40 seconds:** a fact, a rising stake, a reveal, or an emotional beat.
4. **The picture leads; narration adds meaning** the picture can't show. Never describe what is plainly visible.
5. **Lock the visual identity.** Each character keeps the same description in every prompt. Each act follows its colour plan.
6. **No graphic gore.** Show kills through sound, shadow, silhouette, reaction shots, or a comic-panel cut. Predators are not villains.
7. **No imitation of real people.** Use an original narrator voice. Never invent quotes from real scientists or presenters. Any experts in the film are fictional and labelled.
8. **Disclose AI and dramatization** in the YouTube description and with YouTube's altered/synthetic content setting.
9. **Everything is saved as files** (YAML, JSON, Markdown), so any stage can be re-run on its own.
10. **Never overwrite approved files.** Save revisions as `_v2`, `_v3`, and so on.

---
## 2. PROJECT STRUCTURE
```
/wildlife-docs
  CLAUDE.md                      # this file
  /templates                     # empty templates for every stage file
  /style
    style_lock.yaml              # global visual style, colour plans, negative prompts
    narrator_voice.yaml          # voice settings for text-to-speech
    music_library.yaml           # licensed/generated music cues
  /scripts                       # code Claude Code writes and reuses
    validate.py                  # schema + timing + rule checks
    gen_images.py
    gen_video.py
    gen_voice.py
    gen_music_sfx.py
    assemble.py                  # ffmpeg/moviepy final edit
    captions.py                  # subtitles .srt
  /episodes/<slug>
    config.yaml
    01_research.md
    02_characters.yaml
    03_outline.md
    04_script.md
    05_scenes.json
    06_audio_plan.json
    /assets
      /images  /video  /voice  /music  /sfx  /overlays
    /edit
      timeline.json
      rough_cut.mp4
      final.mp4
      final.srt
    07_youtube.md
    08_thumbnail_brief.md
    09_qa_report.md
    log.md                       # every generation call, tool, seed, cost, result
```

---
## 3. PIPELINE OVERVIEW
| Stage | Output | Human Review? |
|---|---|---|
| 1. Research | 01_research.md | — |
| 2. Characters | 02_characters.yaml + reference images | ✅ approve the look |
| 3. Outline | 03_outline.md | ✅ approve the story |
| 4. Script | 04_script.md | ✅ approve narration |
| 5. Scene & shot plan | 05_scenes.json | — (auto-validated) |
| 6. Visual generation | assets/images, assets/video | ✅ spot-check key shots |
| 7. Audio generation | voice, music, sound effects | — |
| 8. Assembly | rough_cut.mp4 → final.mp4 | ✅ watch the rough cut |
| 9. Packaging | 07_youtube.md, thumbnail | — |
| 10. Quality check | 09_qa_report.md | ✅ final sign-off |

---
## 4. STAGE 1 — RESEARCH
Write `01_research.md` with:
- Scientific name, size, weight, lifespan
- Habitat, range, and the season the story covers
- Diet and hunting/foraging method
- Social structure, breeding cycle, and how long young stay with the parent
- Main threats: predators, competitors, weather, people
- 5–8 "astonishing facts" to use as hooks
- Conservation status and one positive conservation action
- Sounds the species makes (for sound design)

Every fact gets a confidence level: **High** (widely documented), **Medium** (reported, varies by source), **Verify** (numbers that change, such as population). Use web search if available and record the sources. **Never invent statistics.** Facts marked "Verify" must be checked before publishing.

---
## 5. STAGE 2 — CHARACTERS
Create 3–6 characters in `02_characters.yaml`:
```yaml
- id: HERO_01
  name: "Short, easy to say, fits the region"
  species: ""
  role: hero | mentor | young | rival | antagonist | ally | the_land
  age_stage: ""
  look:
    marks: "1–2 unique marks (scar, ear notch, pattern)"
    size: ""
    colours: ""
  personality: [3 traits, shown only through real behaviours]
  want: ""          # what they're chasing
  need: ""          # what they must learn
  arc: "start → change → end"
  signature_behaviour: ""
  seed_prompt: "fixed description pasted into EVERY image/video prompt"
```
Cast ideas: hero, parent/mentor, young or vulnerable one, rival of the same species, antagonist (predator, weather, river, drought), unlikely ally, and the landscape as a character with moods.
Rules: no more than 2 named characters in one scene. Background animals stay unnamed.
**Reference images:** generate a 4-angle reference sheet for each named character (front, side, close-up face, full body in habitat). Save to `assets/images/ref_<id>_*.png`. Use these as image references for consistency in every later generation.

---
## 6. STAGE 3 — STORY OUTLINE
### Five-act structure (12-minute reference; scale for 10–15 min)
| Act | Time | Job | Must include |
|---|---|---|---|
| Cold open | 0:00–0:45 | Hook | A dramatic moment from later in the film, frozen mid-action; state the central question; cut to title |
| Act 1 – The World | 0:45–2:30 | Set the scene | Landscape, hero reveal, signature trait, the ticking clock |
| Act 2 – The Challenge | 2:30–5:30 | Raise stakes | The trigger event; a first attempt that fails or costs something |
| Midpoint twist | ~5:30–6:30 | Win viewers back | A new threat, surprising ally, hidden behaviour, or a science surprise |
| Act 3 – Escalation | 6:30–9:30 | Hardest stretch | Cut between hero and threat; time running out; the lowest point |
| Act 4 – Climax | 9:30–11:15 | Payoff | Answer the central question; slowest shots, least narration, biggest music |
| Act 5 – Ending | 11:15–12:00 | Meaning | Calm aftermath; echo the opening image; conservation note; tease the next episode |

### Techniques that keep viewers watching (log each one in the outline)
- **Unanswered questions:** raise one, answer it 1–3 minutes later. Track every one in a table and make sure all are answered.
- **Mini-cliffhanger** at the end of every act.
- **Change of pace every 60–90 seconds:** a big jump in scale, a new point of view, a frozen comic panel, a silence, or a fact card.
- **Show the danger before the hero sees it.**
- **Rising stakes:** the hero's body → the family → the species or ecosystem.
- **Callbacks:** an object, mark, or place shown early that matters late.

Write `03_outline.md` as a table: scene ID, act, start time, length, what happens, retention technique, open questions raised or answered.

---
## 7. STAGE 4 — SCRIPT & NARRATION
### Narrator voice
Warm, confident, close and curious. Present tense. Original voice; do not imitate any real narrator.

### Writing rules
- **Speed:** 110–135 words per minute overall; 60–80 during the climax.
- **Word budget:** about 1,100–1,800 narrated words for 10–15 minutes. At least 25% of the runtime has no narration.
- **Sentences:** mostly 6–14 words; at most one long, lyrical sentence per scene.
- **After every big reveal:** a pause of 1.5–3 seconds, with natural sound only.
- **Concrete first, meaning second.** *"Six days without water. For a calf, that is the edge."*
- **Link scenes with "but" and "so", never "and then".**
- **End each act on a line that opens a question.**
- **Deliver science as a surprise**, using verified facts only.
- **Banned:** "circle of life", "nature is brutal", "majestic creature", exclamation marks, filler adverbs.

### Opening line patterns
- **Contradiction:** "The deadliest hunter on this plain weighs less than a kilogram."
- **Countdown:** "She has nine days to find water. Her calf has five."
- **Mystery:** "Every year, thousands vanish here. No one has seen where they go."

### Script format (`04_script.md`)
```
### S05 — THE FIRST HUNT (03:45–05:00)
SHOT 12 — Wide: <what we see>
NARRATOR [TONE: hushed] [PACE: slow]: The rule is simple. Stillness. [PAUSE 2s]
SHOT 13 — Close-up: <what we see>
[INNER-VOICE PANEL — caption: "I can do this."]     # mode B only, ≤8 words
[SFX: alarm whistle] [MUSIC: drop to silence]
```
Voice tags: `TONE (hushed | warm | tense | awe | grave | playful)`, `PACE (slow | normal | fast)`, `PAUSE <seconds>`, `EMPHASIS <word>`, `BREATH`.

### Character interaction modes
- **A – Narrator only (default):** animals never speak. Write interactions as behaviour beats, then have the narrator interpret them.
  ```
  BEAT: Mother rumbles low, rests trunk on calf's back. Calf freezes.
  NARRATOR: "A sound too deep for us to hear. To him, it means one thing — stay close."
  ```
- **B – Thought captions:** 3–6 comic caption boxes on frozen frames, 8 words or fewer, never voiced.
- **C – Talking animals:** voiced lines of 12 words or fewer, a distinct voice per character, and conflict in every exchange. Actions must still match real behaviour. Label the film as dramatized.

---
## 8. STAGE 5 — SCENE & SHOT PLAN
### Visual style (`style/style_lock.yaml`)
```yaml
style_suffix: >
  cinematic wildlife documentary, photorealistic anatomy and fur detail,
  graphic novel ink outlines, dramatic chiaroscuro lighting, subtle halftone
  shading in shadows, rich cinematic colour grade, 35mm film grain,
  shallow depth of field, 16:9, no text, no watermark
negative_prompt: >
  extra limbs, deformed anatomy, human features on animals, cartoon eyes,
  text, letters, logo, watermark, blurry, low detail, gore, blood
act_colours:
  cold_open: "high-contrast teal and orange"
  act1: "warm golden hour"
  act2: "neutral, harsh midday light"
  midpoint: "cool blue-green"
  act3: "desaturated, stormy"
  climax: "deep amber and red, or moonlit silver"
  ending: "soft dawn pastels"
comic_layer_rules:
  panel_freeze: "1.5–3 s freeze with thick black border; max 8 per film"
  split_panel: "2–3 panels side by side for tension; max 4 per film"
  caption_box: "mode B only"
  sound_words: "impact moments only; max 3 per film"
```

### Shot types
| Shot | Use for | Length |
|---|---|---|
| Aerial establishing | Scale, geography, act openings | 4–8 s |
| Wide tracking | Journeys, chases | 3–6 s |
| Medium | Interaction, behaviour | 3–5 s |
| Close-up (eye/face) | Emotion, decisions | 2–4 s |
| Extreme macro | Wonder, science reveals | 3–5 s |
| Low-angle POV | Predator threat | 2–4 s |
| Slow motion | Climax, impact | 4–8 s |
| Panel freeze | Comic punctuation | 1.5–3 s |
| Time-lapse | Passing time or weather | 3–6 s |

**Editing rhythm:**
- Average shot length is 3–5 s in action scenes and 6–10 s in quiet ones.
- Change the shot size at least every 2 shots.
- Cut on movement.

### Prompt formula
`[character seed_prompt] + [exact action] + [place & time of day] + [shot type & camera move] + [lighting] + [mood] + [act colour] + [style_suffix]`

### Scene card (`05_scenes.json`, one object per scene)
```json
{
  "scene_id": "S07",
  "act": "midpoint",
  "start": "05:50",
  "duration_s": 60,
  "location": "",
  "characters": ["HERO_01"],
  "purpose": "",
  "retention": ["midpoint_twist", "open_question"],
  "shots": [
    {"shot": 20, "type": "wide", "duration_s": 7, "camera": "static, slight drift",
     "image_prompt": "", "motion_prompt": "", "ref_images": ["ref_HERO_01_front.png"],
     "comic": {"freeze": false, "split": null, "caption": null}}
  ],
  "narration": "",
  "sfx": [],
  "music": {"cue": "", "intensity": 0.5, "transition": ""},
  "fact_card": null,
  "accuracy": "verified | dramatized"
}
```
After writing the file, run `scripts/validate.py` to check:
- valid JSON;
- total duration within ±5% of the target;
- every named character uses its seed prompt;
- every act uses its colour plan;
- shot lengths are within range;
- comic layer limits are respected.

---
## 9. STAGE 6 — VISUAL GENERATION
**Approach:** generate a still image for every shot first, then animate it into a video clip. Stills are cheaper to review and keep characters consistent.

1. **Keyframes** (`gen_images.py`): for each shot, generate 2–4 options from `image_prompt` plus character reference images. Save as `assets/images/S07_sh20_v1.png`. Choose the best one automatically by prompt match and anatomy check, then flag it for human spot-check.
2. **Animate** (`gen_video.py`): turn each chosen keyframe into a clip with an image-to-video model, using `motion_prompt`, which describes the camera move and animal action in one or two sentences. Clip length should equal the shot length plus a 0.5 s buffer for trimming.
3. **Comic layer** (in assembly, not generation): freezes, panel borders, split panels, and caption boxes are added with ffmpeg/Pillow overlays so they stay consistent.
4. **Retries:** if anatomy is broken, the character drifts, or text appears, regenerate up to 3 times with a changed seed, then log the shot for human review.
5. **Log** every call in `log.md`: tool, model, prompt, seed, settings, cost, and result.

**Tool choice:** use whatever image and video generation services are configured in `.env`. Keep tool code behind one simple function each, `generate_image()` and `generate_video()`, so tools can be swapped without changing the pipeline. Check each provider's current API documentation and usage rights before use. Keep all API keys in `.env`; never hard-code or print them.

**Consistency tips:**
- Always include the seed prompt and reference images.
- Keep the lighting direction consistent within a scene.
- Generate all shots of one scene in one batch.
- Keep a fixed seed per character where the tool supports it.

---
## 10. STAGE 7 — AUDIO
### Narration (`gen_voice.py`)
- Read voice settings from `style/narrator_voice.yaml`.
- Convert the tags: `[PAUSE 2s]` becomes silence or a provider break tag; `TONE` and `PACE` map to the provider's style and speed settings.
- Generate one audio file per scene: `assets/voice/S07.wav`.
- Measure each file's length. If narration runs longer than its scene, shorten the text rather than speeding up the voice, and record the change in `04_script.md`.

### Music (`gen_music_sfx.py`)
- **Recurring hero theme:** 4–6 notes on an instrument that fits the region.
- **Threat cues:** low strings and percussion.
- **Climax:** full orchestral build.
- Use only licensed, royalty-free, or properly generated music with commercial rights. Record the licence in `music_library.yaml`.

### Sound effects
Layer the sound in this order:
1. A constant ambience bed (wind, forest, water).
2. Species-accurate calls.
3. Foley (footsteps, breathing, grass).
4. Impacts.

**Silence is a tool:** cut all music 1–2 seconds before every reveal or strike.

Write `06_audio_plan.json` with the cue, start, end, volume, and fades for each scene.

---
## 11. STAGE 8 — ASSEMBLY
Write `scripts/assemble.py` (ffmpeg, with moviepy optional):
1. Build `edit/timeline.json` from `05_scenes.json` and the measured audio lengths.
2. Trim each clip to its shot length. Use hard cuts by default and dissolves only between acts or for passing time.
3. Add the comic layer:
   - **Freeze-frame:** hold the last frame, add a 12–16 px black border and slightly stronger contrast.
   - **Split panels:** 2–3 shots in a grid with black gaps between them.
   - **Caption boxes:** off-white box, black outline, short text in a comic font.
   - **Fact cards:** lower-third, simple, on screen for 3–4 s.
4. **Colour:** apply a colour preset (LUT) per act from `act_colours`, plus light film grain.
5. **Audio mix:**
   - Music ducks 12 dB under narration.
   - Ambience sits at −25 to −30 dB.
   - Final loudness is −14 LUFS integrated, peaking at or below −1 dBTP.
6. **Titles:** title card after the cold open, an end card over the last 20 s with an unanswered question as the next-episode tease, and AI/dramatization text in the end credits.
7. Export `rough_cut.mp4` (720p) for review. After approval, export `final.mp4` as H.264, 1080p (or 4K), 24 fps, AAC 320 kbps.
8. Generate `final.srt` from the script and audio timings.

---
## 12. STAGE 9 — YOUTUBE PACKAGE
`07_youtube.md`:
- **Title:** 60 characters or fewer, curiosity plus stakes. Give 3 options.
- **Description:**
  - a 2-line hook;
  - chapters;
  - 3–5 key facts with sources;
  - a conservation link;
  - this disclosure: *"Characters and events are dramatized composites based on documented animal behaviour. Visuals and narration were created with AI."*
- **Chapters:** one per act or big beat. Name them to create intrigue, not as plain labels.
- **Tags:** species, place, "wildlife documentary", "nature story".
- Turn on YouTube's altered/synthetic content disclosure.

`08_thumbnail_brief.md`:
- One animal face or eye plus one threat, high contrast, in the comic-ink style.
- 3 words of text or fewer.
- Must match something that happens in the first 30 seconds.
- Generate 3 options at 1280×720.

---
## 13. STAGE 10 — QUALITY CHECK (`09_qa_report.md`)
| Check | Pass condition |
|---|---|
| Accuracy | All facts High or Medium with sources; every "Verify" item checked |
| Hook | Central question clear within 30 s; thumbnail and title delivered in the cold open |
| Retention | Change of pace every ≤90 s; midpoint twist present; all open questions answered |
| Narration | Speed in range; ≥25% narration-free; no banned phrases |
| Consistency | Characters look the same throughout; colour plans followed |
| Visual quality | No broken anatomy, extra limbs, text artefacts, or flicker in the final cut |
| Ethics | No gore; predators fairly shown; no imitation of real people |
| Audio | −14 LUFS; narration always clear; no clipping |
| Runtime | 10–15 min; each act within ±15% of plan |
| Rights | Music, sound effects, and generated assets licensed for commercial YouTube use |
| Disclosure | AI and dramatization disclosed in description, end card, and YouTube setting |
If any check fails, fix it, re-run only the affected stage, and re-check.

---
## 14. COMMANDS CLAUDE CODE SHOULD SUPPORT
| User says | Claude Code does |
|---|---|
| "New episode: <species>, <place>" | Stages 0–4, stop for review |
| "Approve script" | Stages 5–7 |
| "Regenerate S07 shot 21" | Re-run that shot only; log a new version |
| "Make S11 more intense" | Edit script, shots, and music for S11 only; re-validate |
| "Shorten to 10 minutes" | Cut or merge Act 2/3 beats; keep hook, midpoint, and climax |
| "Build rough cut" / "Build final" | Stage 8 |
| "Package for YouTube" | Stage 9 |
| "Run QA" | Stage 10 |

---
## 15. REFERENCE: EXAMPLE COLD OPEN
```
[Black. Wind. A single heartbeat.]
SHOT 1 — Low-angle slow-mo: a snow leopard leaps a ravine, tail streaming. [PANEL FREEZE]
NARRATOR [TONE: hushed]: She has not eaten in nine days. [PAUSE 2s]
SHOT 2 — Extreme close-up: her eye, snow on the lashes.
NARRATOR: Two cubs are waiting for her on the mountain. [PAUSE 1.5s]
NARRATOR [TONE: grave]: If this jump fails… so do they.
[Hard cut to black. TITLE.]
```

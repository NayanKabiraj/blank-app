# Chalkboard films (anidoodle) - authoring guide

Owner decision, 3 Dec 2026: **every CuriousLoop explainer (tech, space, mind and body, myth busters, what-if, documentaries' Shorts) is a chalkboard film written as code**
on the [anidoodle](https://github.com/alexgreensh/anidoodle) engine (Apache-2.0, pinned in `anidoodle/ENGINE_PIN`). The plan is the usual `shorts.plan.Plan`;
`animation_pack` (both languages) = the folder name in `anidoodle/films/<id>/`. Narration, captions, music, closing line, thumbnail, uploads are unchanged.
Line-art stories (rule 24) and the Videosly stories keep their own formats and go to ScaryStories.

## What you write
One file per video: `anidoodle/films/<id>/film.ts` (id: lowercase letters, digits, underscore). Reference film: `anidoodle/films/goosebumps_chalk/film.ts` (EN + HI).

```ts
import timing from "./timing.json";                       // written by the pipeline from the real narration; never edit
import { chalkFilm, COL, type K } from "../../chalklib/chalk";
export const film = chalkFilm(timing as any, (k) => {      // called once per frame; pure function of the frame
  k.text(k.L("Goosebumps", "रोंगटे"), 540, 150, { cap: 82, p: k.p(0, 0.2, 1.4), align: "center" });   // stays on the board all film
  k.scoped(0, () => { /* marks of scene 1 (index 0): rubbed out 0.35 s after the scene ends */ });
  k.scoped(1, () => { /* scene 2 ... */ });
}, "my_film");
```
Rules: **one scoped block per narration scene** (the plan's scenes, 0-based; the closing-line outro is drawn by the library); **every string via `k.L("English", "हिन्दी")`**;
no `Math.random` / `Date.now` (use `k.rng(seed)`); the picture follows the voice, so time every mark from the scene start: `k.p(sceneIndex, fromSec, toSec)` is 0..1 and the mark draws on as it goes 0 -> 1.

## Toolkit (`anidoodle/chalklib/chalk.ts`)
`k.line(pts, {c,w,p,op,seed})`, `k.ellipse(cx,cy,rx,ry,{rot,...})`, `k.rect(x,y,w,h)`, `k.arrow(from,to)`, `k.curve`, `k.scumble(polygon,{c,alpha,gap,p})` (side-of-chalk fill),
`k.dot(x,y,{r})`, `k.text(s,x,y,{cap,c,p,align})` (English = chalk letters, Hindi = Noto Sans Devanagari with chalk dust), `k.heart`, `k.sun`; colours `COL.chalk|yellow|blue|pink|green|orange|skin`;
time: `k.t`, `k.scene(i)`, `k.pa(a,b)`, `k.on(i)`, `k.during(i)`. Design units 1080 x 1920 (y down). **Art zone: x 70..1010, y 110..1540** - the bottom 380 px are the burned-in captions.
Anything else the engine ships (`engine/src/canvas-core/*`: hatching, stipple, bricks, 32 styles) can be imported when a topic needs it; the first format is the CHALKBOARD look (slate board, chalk, dust).

## Design rules
- **One idea per scene, drawn, not listed.** A diagram that builds as the narrator speaks (cross-section, orbit, arrow, bar, timeline), then labels; no walls of text. Keep labels to 1-4 words.
- **A visible change in the first 2 seconds** (rule 25) and the answer drawn by second 22 for curiosity-test Shorts.
- **Every film its own composition** (rule 26 in spirit): different layout, different mark vocabulary per topic; do not reuse the reference film's skeleton.
- Use colour as meaning (yellow = the key fact, pink = the thing that acts, blue = labels), at most four colours per scene.
- Hindi: same scenes, same marks, but the Hindi strings are WRITTEN for Hindi viewers, not translated (CLAUDE.md rule 28): `k.L("English", "हिन्दी")` with a natural 1-4 word Hindi label; keep them short (Devanagari is wider).

## Check it before committing
```bash
python3 -m shorts.plan validate plan.json                          # includes the film checks (scenes referenced, bilingual, no randomness)
python3 -m shorts.anidoodle.preview plan.json --lang en --out /tmp/pv   # needs the engine: first run clones the pinned commit and npm-installs it
python3 -m shorts.anidoodle.preview plan.json --lang hi --out /tmp/pv
```
The preview estimates timing from word counts (no TTS) and writes `sheet_<lang>.png`: stills at the start and end of every scene. Open each sheet once; fix clipped text, empty
boards, marks outside the art zone, overlaps. Then commit ONLY the new `anidoodle/films/<id>/` folder (rule 7) and dispatch `daily-batch.yml` with `format` = `anidoodle`.
Local rendering needs Node 22, Chromium (Playwright) and ffmpeg; set `ANIDOODLE_ENGINE_DIR` to reuse an existing checkout of the pinned commit.

## Variety inside the chalkboard (rules 29 and 31, owner decisions 3-4 Dec 2026)
The chalkboard is the ONLY look. Every film starts with `// LOOK: chalkboard` (the validator requires it). Videos must still not look the same twice, so vary what is ON the board:
composition and layout (centre diagram, split board, timeline, one big object, a sequence of small ones), the characters and props you draw (a chalk bull, a chalk cape, an orbit, a skin cross-section ...), label devices (underline, circle, arrow, tag, counter, boxed card), the order and speed of reveals, and which scenes are one-takes or quick cuts.
Draw fresh figures and props for the topic in chalk (code only, no image generator); do not copy a reference film's skeleton. With every video **add or extend at least one reusable chalk element in `chalklib/`** (a new file or `chalkfig.ts`: a figure, prop, label device or diagram helper) and list it in `anidoodle/LIBRARY.md`; reuse earlier elements when the topic needs them, but never re-skin a whole earlier film.
Reference films: `films/goosebumps_chalk/` (the first) and `films/bull_red_chalk/` (uses `chalkfig.ts`). Keep art in the art zone (y 110..1540), draw every scene inside `k.scoped(i, ...)`, put every on-screen string through `k.L`.

## Hold the viewer (retention checklist, 4 Dec 2026)
Every film must give the eye something new at least every 2 seconds, and look rich, not sparse:
- **Something moves from frame 0**: `chalkDust(k)` first, a cape/orbit/arrow always in motion, a `burst` on the key word the instant it is spoken (`k.p(scene, from, to)` aligned to the narration).
- **Re-frame the picture**: a slow `punch` zoom per scene (5-10 %), cutting to a different layout each scene (centre diagram, split board, timeline, one big object).
- **Depth and colour**: a `wash` of the scene's colour behind the picture; use colour as meaning (RED = the thing in question, blue = labels, yellow = the answer).
- **Pop, don't list**: `popText` for labels, drawn pictures instead of bullet lists, no more than 4 words per label; `stepDots` shows progress through the story.
- **Fill the art zone** (y 110..1540): the main picture is big, not a small drawing in a corner; keep captions' bottom 380 px clear.
- Check the contact sheet for clipped text, art cut off at the edges, empty halves, and the same layout twice in a row.

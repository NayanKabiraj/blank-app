# Anidoodle library (grows with every video, CLAUDE.md rules 29 and 31)

Everything a chalkboard film can import from `anidoodle/chalklib/`. Each new video adds or extends at least one element here and lists it below, so tomorrow's film has more to start from - but every film still draws its OWN composition, figures and props for its topic (never copy a reference film).
The chalkboard is the only look; other looks (pixel, stickman-ink, painted, vox) were dropped on 4 Dec 2026.

| Module | What it gives | First used by |
|---|---|---|
| `chalk.ts` | `chalkFilm(timing, draw, id)`, the `K` toolkit (`line, ellipse, rect, arrow, scumble, text, dot, heart, sun`, scene timing helpers `p/pa/on/during/scoped`, `k.L` for EN/HI), the closing-line outro board | `films/goosebumps_chalk` |
| `chalkfig.ts` | `chalkBull(k, x, y, dir, p, lean, steam)` (shaded chalk bull with snout, ear, hooves, running legs and kicked-up dust when charging), `chalkCape(k, x, y, w, h, colour, p, wave)` (waving cape or flag with fold lines) | `films/bull_red_chalk` |
| `chalkfig.ts` (5 Dec additions) | `chalkPlanet(k, cx, cy, r, colour, p, {rays})` (shaded planet or a sun with rays), `chalkParticles(k, x, y, w, h, n, colour, size, p)` (drifting molecules or dust), `chalkBaby(k, x, y, scale, p, colour, wave)`, `chalkBrain(k, cx, cy, scale, p, glow)` (two lobes, folds, glowing hippocampus), `chalkPhoto(k, x, y, w, h, p, fade)` (a framed picture that can be rubbed out) | `films/mars_sky_chalk`, `films/baby_memory_chalk` |
| `chalkfx.ts` | retention devices: `chalkDust(k)` (drifting specks), `burst(k, x, y, p)` (accent rays on the key word), `stepDots(k, i, n)` (progress dots), `underline`, `popText` (label that pops in), `punch(k, a, b, cx, cy, amount, fn)` (slow zoom on the picture), `wash` (coloured chalk blob behind a picture) | `films/bull_red_chalk` |

Rules for additions: keep modules small and pure (a function of the frame, no `Math.random` / `Date.now`), bilingual text always through `k.L`, import only from `"../core"`, `"../film"`, `"../drafting"` and sibling modules, and add a row to this table with the film that first used it.

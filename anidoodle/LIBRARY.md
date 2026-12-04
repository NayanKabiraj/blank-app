# Anidoodle library (grows with every video, CLAUDE.md rules 29 and 31)

Everything a chalkboard film can import from `anidoodle/chalklib/`. Each new video adds or extends at least one element here and lists it below, so tomorrow's film has more to start from - but every film still draws its OWN composition, figures and props for its topic (never copy a reference film).
The chalkboard is the only look; other looks (pixel, stickman-ink, painted, vox) were dropped on 4 Dec 2026.

| Module | What it gives | First used by |
|---|---|---|
| `chalk.ts` | `chalkFilm(timing, draw, id)`, the `K` toolkit (`line, ellipse, rect, arrow, scumble, text, dot, heart, sun`, scene timing helpers `p/pa/on/during/scoped`, `k.L` for EN/HI), the closing-line outro board | `films/goosebumps_chalk` |
| `chalkfig.ts` | `chalkBull(k, x, y, dir, p, lean, steam)` (a chalk bull that can charge), `chalkCape(k, x, y, w, h, colour, p, wave)` (a waving cape or flag on a pole) | `films/bull_red_chalk` |

Rules for additions: keep modules small and pure (a function of the frame, no `Math.random` / `Date.now`), bilingual text always through `k.L`, import only from `"../core"`, `"../film"`, `"../drafting"` and sibling modules, and add a row to this table with the film that first used it.

# Anidoodle library (grows with every video, CLAUDE.md rule 29)

Everything a film can import from `anidoodle/chalklib/`. Each new video adds or extends at least one element here and lists it below, so tomorrow's film has more to start from - but every film still draws its OWN composition, figures and props for its topic (never copy a reference film).

| Module | What it gives | Look | First used by |
|---|---|---|---|
| `chalk.ts` | `chalkFilm(timing, draw, id, opts)`, `K` toolkit (`line, ellipse, rect, arrow, scumble, text, dot, heart, sun`, scene timing helpers, `k.L` for EN/HI), the closing-line outro. `opts.look = "custom"` skips the blackboard so a film paints its own world | chalkboard / any | `films/goosebumps_chalk` |
| `stick.ts` | (4 Dec: poses `listen`, `think`; props `headphones`, `shiver`, `lineChart`, `questionMark`) code-drawn stickman cast: `stickFigure(k, x, y, scale, pose, {fur, up, shake})`, joint-angle `POSES` (idle, hug, heart, point, rawr, club, shrug), `mixPose`, expressions (eyes, brows, mouth), fur ticks; props `snowflake, musicNote, check, spiral, groundLine`; `paperBg`, `pen`, `circle`, `oval`, `title` | stickman-ink | `films/stick_goosebumps`, `films/music_chills_stick` |
| `pixel.ts` | (4 Dec: `pixLabel` bilingual labels, `bullSprite`, `capeFlag`, `eyeIcon`, `bubble`) `pixelKit(k)`: 108x192 pixel grid at 10x (`rect, disc, line`), 3x5 bitmap font for Latin text (`text`), stable `hash`, `two` (time on twos), `PIXPAL` | pixel | `films/bull_red_pixel` |
| `paint.ts` | (4 Dec: `paintText` bilingual, `sunLayers`, `seaLayer`, `below`) `paint(k, layers)`: Van Gogh-style oriented brush strokes (`Layer` = region test + palette + flow-field angle), `swirl`, `skyLayer`, `dSeg`, palettes `PAL` | painted | `films/green_flash_painted` |

Rules for additions: keep modules small and pure (a function of the frame, no `Math.random` / `Date.now`), bilingual text always through `k.L`, import only from `"../core"`, `"../film"`, `"../drafting"` and sibling modules, and add a line to this table with the film that first used it. Read the film's `// LOOK:` header list with `python3 -m shorts.anidoodle.looks`.

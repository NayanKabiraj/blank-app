# Echoes of Time wildlife plan (owner, 27 Dec 2026)

From 28 Dec 2026 the only things made and posted are the Echoes of Time (YouTube key `main`) wildlife films, their two teaser Shorts each and their Facebook link posts (CLAUDE.md rule 54). One film a day, public at 18:30 IST (13:00Z), made a day ahead. Teaser Shorts: A at 14:00 IST on the film's day, B at 11:00 IST the next day (`echoshort.yml`, `video-meta.yml`).

Source: `strategy/sources/jim-corbett-omnibus.pdf` (page index in `strategy/sources/README.md`). Never repeat a story: before choosing a chapter read the "Status" column below and `jobs/shadows-of-the-jungle/`; after a film is uploaded the routine sets its row to "made" with the video id.

## Production standard (the Pipal Pani v2 film, 27 Dec 2026)
- Narration: new Hindi retelling that reads as ONE continuous story (`strategy/narration-continuity-prompt.md`), about 1,400-1,500 words; narrator Vikram Khanna; no sentence-length limit; line limits: two clips carry at most about 54 words, three clips about 81 (`curiousdoc check`).
- Pictures: photoreal, VideoExpress image-to-video clips (animated), 10 s each. The shot-mix quotas of the old strict rules (60% wide, 12% close, tiny-speck people) are dropped. Still in force: no dead or wounded animal pictured, no blood, the mandatory 4-frame screen check of every clip, and a live tiger or leopard and a person never share a calm frame, until the owner lifts them.
- Film settings in `film.json`: `voice_tempo` 0.92 (voice 8% slower), `slowmo` 1.25 (clips at 0.8x), music "Shadow of Kumaon" at 0.14, unchanged (the build now loops the 2:56 track across the whole film). Total length at most 10:30 including the end screen (`docfilm check`).
- Videosly: `curiousdoc.JUNGLE_LOOK` with voice "Vikram Khanna"; videos are narration only (captions none, music none).
- Upload private first when a film changes an earlier decision; otherwise public at 18:30 IST.

## Schedule
| Release (IST) | Film | Book and PDF pages | Status |
|---|---|---|---|
| 20-26 Dec | Champawat, Chowgarh, Mohan, Thak, Kanda, Bachelor of Powalgarh | Book One | made |
| 27 Dec | The Pipal Pani Tiger | Book One, p. 167 | made (old film live; v2 built, private `AdOo5nzklr8`, owner decides) |
| 29 Dec | The Temple Tiger | Book Two, pp. 229-262 | next (animated sample in progress, 12 clips) |
| 30 Dec | The Muktesar Man-Eater | Book Two, pp. 263-284 | planned |
| 31 Dec | The Panar Man-Eater | Book Two, pp. 285-304 | planned |
| 1 Jan | The Chuka Man-Eater | Book Two, pp. 305-330 | planned |
| 2 Jan | The Talla Des Man-Eater | Book Two, pp. 331-389 (check the length; split in two if needed) | planned |
| 3 Jan | Rudraprayag leopard, part 1: The Pilgrim Road, Terror, Arrival, Investigation, The First and Second Kill | Book Three, pp. 394-432 | planned |
| 4 Jan | Rudraprayag, part 2: Preparations, Magic, A Near Escape, The Gin-Trap, The Hunters Hunted, Retreat | pp. 433-463 | planned |
| 5 Jan | Rudraprayag, part 3: Cyanide Poisoning, A Lesson in Caution, A Wild Boar Hunt | pp. 478-516 | planned |
| 6 Jan | Rudraprayag, part 4: My Night of Terror, Leopard Fights Leopard, A Shot in the Dark, Epilogue | pp. 517-551 | planned |
| 7 Jan | Tree Tops (the 1952 evening at the Kenya tree hotel) | Book Six, pp. 856-877 | planned |

Not planned as films (not predator stories, needs the owner's OK): Robin (a dog), The Fish of My Dreams (fishing), Just Tigers (a 3-page essay), Rudraprayag "Fishing Interlude" (pp. 464-477) and the My India and Jungle Lore chapters. Jungle Lore chapters 1-12 (pp. 712-855) are memoir and nature lore that could become a later series; the owner decides.

Each film chapter is long. Compress the chapter to about 1,450 words keeping Corbett's order; label facts PARTIALLY VERIFIED (single primary account) and never invent dialogue or motives.

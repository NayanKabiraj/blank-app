# Echoes of Time wildlife plan (owner, 27 Dec 2026)

From 28 Dec 2026 the only things made and posted are the Echoes of Time (YouTube key `main`) wildlife films, their two teaser Shorts each and their Facebook link posts (CLAUDE.md rule 54). One film a day, public at 18:30 IST (13:00Z), made a day ahead. Teaser Shorts: A at 14:00 IST on the film's day, B at 11:00 IST the next day (`echoshort.yml`, `video-meta.yml`).

Source: `strategy/sources/jim-corbett-omnibus.pdf` (page index in `strategy/sources/README.md`). Never repeat a story: before choosing a chapter read the "Status" column below and `jobs/shadows-of-the-jungle/`; after a film is uploaded the routine sets its row to "made" with the video id.

**Read `strategy/owner-lessons.md` first. It holds every correction the owner has given and wins over anything below that disagrees with it.**

## Production standard (the Pipal Pani v2 film, 27 Dec 2026)
- Narration: new Hindi retelling that reads as ONE continuous story (`strategy/narration-continuity-prompt.md`), 10-15 minutes (owner, 27 Dec 2026: longer is fine to cover more detail, never cut narration), about 1,700-2,400 words in about 45-65 lines (3-5 VideoExpress jobs of at most 16 clips, 3-5 narration videos); narrator Arjun (`hin-arjun-male`, owner 30 Dec 2026; Vikram Khanna before); no sentence-length limit; line limits: two clips carry at most about 54 words, three clips about 81 (`curiousdoc check`).
- Pictures: photoreal, VideoExpress image-to-video clips (animated), 10 s each. The shot-mix quotas of the old strict rules (60% wide, 12% close, tiny-speck people) are dropped. Still in force: no dead or wounded animal pictured, no blood, the mandatory 4-frame screen check of every clip, and a live tiger or leopard and a person never share a calm frame, until the owner lifts them.
- Film settings in `film.json`: `voice_tempo` 0.92 (voice 8% slower), `slowmo` 1.25 (clips at 0.8x), music "Shadow of Kumaon" at 0.14, unchanged (the build now loops the 2:56 track across the whole film). Total length 10-15 minutes including the end screen.
- Videosly: `curiousdoc.JUNGLE_LOOK` (voice Arjun, `hin-arjun-male`); videos are narration only (captions none, music none).
- Upload PRIVATE (owner, 28 Dec 2026): every film is uploaded private (`"privacy": "private"` in film.json, no publishAt) and the owner decides when it goes public; the teaser Shorts and Facebook posts are made only after the owner releases a film.
- **Big cats on screen (owner, 30 Dec 2026, every film from now on):** the film is about tigers and leopards, so the animal in the title must appear OFTEN: aim for at least a quarter of the clips (about 20-25 of 86) to show the tiger or leopard of that story, alone in the frame (wide, silhouette, eyes in the dark, pug marks with the animal far behind, resting, walking, drinking), spread through the whole film, including teasers in the first minute, never only at the climax. Fixed rules stay: never a live tiger or leopard and a person in one calm frame, never a dead or wounded animal, no blood. Give the animal one fixed description repeated word for word in every prompt.
- **Release time (owner, 30 Dec 2026): every long film and every teaser Short of BOTH channels (Echoes of Time `main`, jungleNama `junglenama`) is released at 18:00 IST (12:30Z), one per kind per day per channel**, set with `video-meta.yml` `publishAt` after the private upload (the owner had already made the first six films public by hand, so only new uploads are scheduled). Teaser Shorts are cut from the finished film mp4 with `filmshort.yml` / `shorts/filmshort.py` (spec files `short_a.json` and `short_b.json` next to the film; the film's `film` artifact lives 2 days, so make the Shorts right after the docfilm run); Teaser A releases on the film's day, Teaser B the day after. First scheduled: Panar Shorts, 31 Dec (A) and 1 Jan (B), Echoes `qg8tA_UjBCI`/`WLwXivI3Qt4`, jungleNama `owEOmzsuCQU`/`coXuZfPRl_o`.
- **Text-to-video route (owner, 29-30 Dec 2026), the format of the films from here on, see `strategy/owner-lessons.md`:** clips are made with VideoExpress Text To Video (`kind` t2v, `shorts/videoexpress/runner.py`, jobs like `jobs/shadows-of-the-jungle/016-panar-t2v/`), 8 s each, `enhance` false in the job, no `slowmo`, no `music` (owner, 30 Dec 2026: background music muted), `voice_tempo` 1.0, `clip_audio` {volume 0.07}; the comic twin uses the same prompts with the graphic-novel style sentence.

## jungleNama: the comic-novel twin of every film (owner, 28 Dec 2026)
The owner created a second YouTube channel, **jungleNama** (channel key `junglenama`, own sign-in token `data/yt_token_junglenama.enc`, authorize with `ytauth.yml` and choose jungleNama on Google's account screen). It carries the SAME stories as Echoes of Time, drawn as a comic novel. So every story gets TWO films: (1) the photoreal cinematic film on Echoes of Time (`main`), (2) its comic twin on jungleNama.
- The twin reuses the photoreal film's script, narration videos (links) and durations: copy the folder to `jobs/shadows-of-the-jungle/<n>-<slug>-comic/`, set `"visual_style": "graphic_novel"`, `clip_name` `<Name>_comic_part_{p}_clip{n:02d}_final.mp4`, `job_title` `<Name> comic part {p}` in script.json, `curiousdoc build`, validate, dispatch `videoexpress.yml` (one run at a time), the same 4-frame check of every clip, remake bad clips in one keep-all run, then `curiousdoc film` with the SAME narration links and durations, `voice_tempo` 0.92, `slowmo` 1.25, the same music bed, `privacy` private, title/description/tags written for jungleNama (comic novel wording), a comic-style thumbnail, and `docfilm.yml` with `yt_channel` `junglenama`. No new Videosly narration is needed.
- Order each day (one VideoExpress run at a time, and `videoexpress-out` keeps only the last run's files): photoreal clips -> QA -> Videosly -> narration -> `docfilm.yml` for Echoes of Time -> THEN the comic clips -> QA -> `docfilm.yml` for jungleNama.
- Both uploads are private; the owner decides when each goes public. First twin: The Temple Tiger (`jobs/shadows-of-the-jungle/013-temple-tiger-comic/`, branch docs/2026-12-28-temple-tiger-comic; in production 28 Dec). Muktesar comic twin comes next.

## Schedule
| Release (IST) | Film | Book and PDF pages | Status |
|---|---|---|---|
| 20-26 Dec | Champawat, Chowgarh, Mohan, Thak, Kanda, Bachelor of Powalgarh | Book One | made |
| 27 Dec | The Pipal Pani Tiger | Book One, p. 167 | made (old film live; v2 built, private `AdOo5nzklr8`, owner decides) |
| 29 Dec | The Temple Tiger | Book Two, pp. 229-262 | made: SD1K0iSOgzg (uploaded PRIVATE on 28 Dec by owner request, not scheduled; teaser Shorts and Facebook posts not made; branch docs/2026-12-27-temple-tiger) |
| 30 Dec | The Muktesar Man-Eater | Book Two, pp. 263-284 | made: Echoes of Time tFSxnithN_I (uploaded PRIVATE 28 Dec, not scheduled; branch docs/2026-12-28-muktesar). jungleNama comic twin ZDXsu6mjeuA (private, 29 Dec; branch docs/2026-12-29-muktesar-comic) |
| 31 Dec | The Panar Man-Eater | Book Two, pp. 285-304 | made (30 Dec, text-to-video clips): Echoes of Time aBkwcxgosLo (PRIVATE; has the music and slow motion, kept as is by the owner's choice; branch docs/2026-12-30-panar-t2v). jungleNama comic twin fE7bygCe4s0 (PRIVATE; no music, no slow motion, leopard in 25 of 86 clips; branch docs/2026-12-30-panar-comic) |
| 1 Jan | The Chuka Man-Eater | Book Two, pp. 305-330 | made: painted and noir film approved by the owner on 31 Dec 2026 (`episodes/chuka-man-eater/film/`, 12.5 min, painted and noir); Echoes Ha5_l0RVBcs 1 Jan 18:00 IST, Shorts eZs0u0Y5rVQ and oH0PpokCRtw (public); the same film on JungleNama u-JxSet7vBE 1 Jan 18:00 IST (owner, 31 Dec), its Shorts Kc3lvZkrEpE and tRvWUly8AdQ (public) |
| 2 Jan | The Talla Des Man-Eater | Book Two, pp. 331-389 | film finished 1 Jan 2027 (`episodes/talla-des-man-eater/film/`, 12.3 min, painted and noir, narrator Sanjay Patel, film score, second version after the retention lessons); Echoes _QMPGg6MBmQ and JungleNama SIDZNgBKD5Y, Echoes Shorts vT3Mg-OV-Wo, YJNFKdXzojw and JungleNama Shorts sv3av5_sfO0, CV3zKLJ1CN8: all public since 1 Jan 2027 about 20:00 IST; the first version 6FeGV-uUK2U stays private and is not released |
| 3 Jan | Rudraprayag leopard, part 1: The Pilgrim Road, Terror, Arrival, Investigation, The First and Second Kill | Book Three, pp. 394-432 | made 2 Jan 2027 (`episodes/rudraprayag-1/film/`, 11.1 min, painted and noir, 148 text-to-video clips, narrator Sanjay Patel, film score; approved by the owner); Echoes pY98YFIiOPg (public since 2 Jan 18:00 IST, one day early, set outside our workflows) and JungleNama a-mHGR5ko2w 3 Jan 18:00 IST; Shorts 4 Jan 12:30 and 18:00 IST: Echoes I003Aa_oBAs, Vc_Xb5RYA1Q; JungleNama Em4h0KsTM1A, fUiKcoNMXj4 |
| 4 Jan | Rudraprayag, part 2: Preparations, Magic, A Near Escape, The Gin-Trap, The Hunters Hunted, Retreat | pp. 433-463 | planned |
| 5 Jan | Rudraprayag, part 3: Cyanide Poisoning, A Lesson in Caution, A Wild Boar Hunt | pp. 478-516 | planned |
| 6 Jan | Rudraprayag, part 4: My Night of Terror, Leopard Fights Leopard, A Shot in the Dark, Epilogue | pp. 517-551 | planned |
| 7 Jan | Tree Tops (the 1952 evening at the Kenya tree hotel) | Book Six, pp. 856-877 | planned |

Jungle Lore (Book Five, owner added it on 27 Dec 2026): twelve chapters of Corbett's boyhood and nature lore, pp. 712-855. Planned as films after Tree Tops, grouped by content. Topics are taken from each chapter's opening and from keyword counts, NOT from a full reading: the routine reads the whole chapter first and may move a row or ask the owner if a chapter is not a story.

| Release (IST) | Film | Book and PDF pages | Status |
|---|---|---|---|
| 8 Jan | Jungle Lore 1: the ghost stories at the Boar river bridge and the bear incident (chapters 1 and 2) | pp. 716-731 | planned |
| 9 Jan | Jungle Lore 2: the three lessons with the gun, tigers, leopards and birds (chapter 3) | pp. 732-740 | planned |
| 10 Jan | Jungle Lore 3: holidays in the Kaladhungi jungles and the tigers there (chapters 4 and 5) | pp. 741-753 | planned |
| 11 Jan | Jungle Lore 4: the pellet bow and what the book of Nature teaches (chapters 6 and 7) | pp. 754-766 | planned |
| 12 Jan | Jungle Lore 5: learning the calls of the jungle folk, tiger, leopard, sambhar and birds (chapter 8) | pp. 767-781 | planned |
| 13 Jan | Jungle Lore 6: the cadet company and the leopards (chapter 9) | pp. 782-798 | planned |
| 14 Jan | Jungle Lore 7: Kunwar Singh the poacher and the tigers, part 1 (chapter 10) | pp. 799-813 | planned |
| 15 Jan | Jungle Lore 8: Kunwar Singh, part 2 | pp. 814-828 | planned |
| 16 Jan | Jungle Lore 9: the foothills from November to March, birds and leopards (chapter 11) | pp. 829-850 | planned |
| 17 Jan | Jungle Lore 10: Jungle Sensitiveness, the sense of danger (chapter 12) | pp. 851-855 | planned |

Not planned as films (not predator stories, needs the owner's OK): Robin (a dog), The Fish of My Dreams (fishing), Just Tigers (a 3-page essay), Rudraprayag "Fishing Interlude" (pp. 464-477) and the My India stories (Book Four).

Each film chapter is long. Compress the chapter to about 1,450 words keeping Corbett's order; label facts PARTIALLY VERIFIED (single primary account) and never invent dialogue or motives.

## Kenneth Anderson Omnibus (owner added it on 27 Dec 2026): 47 films, 18 Jan to 5 Mar 2027
Source: the owner's link, downloaded from archive.org: `https://archive.org/download/the-kenneth-anderson-omnibus/The%20Kenneth%20Anderson%20Omnibus%20-%20Kenneth%20Anderson.pdf` (12 MB, 1,895 pages, twelve books by Kenneth Anderson; the PDF is NOT stored in the repo, the routine downloads it each time with curl -L and reads it with `pdftotext -f <page> -l <page>`). Page numbers below are PDF pages. The page index of every chapter is in `strategy/sources/kenneth-anderson-index.md`.
Rights (owner, 27 Dec 2026, corrects an earlier assumption): the owner does NOT hold the rights to Anderson's books. So the films are inspired by the stories and follow the same events in our own way, exactly as the Corbett films do: new Hindi narration written from scratch, a new structure and new wording, never Anderson's sentences, no long quotations (a short phrase at most), no copying of his descriptions or dialogue. The events of the story (who, where, what happened) are the facts; how it is told, its order of reveals, its images and its bridges are ours. The PDF is not stored in the repo and is not redistributed. Anderson's account is the only source: label facts PARTIALLY VERIFIED, no invented dialogue or motives. Retell in new words; if a passage can only be said in his words, leave it out.
Chapters were chosen from the titles (man-eaters, panthers, tigers, rogue elephants, bison); the routine reads the whole chapter first, and if it turns out not to be a predator or animal story it swaps it for the next row and tells the owner. Anderson's places are southern India (Karnataka, Tamil Nadu), so keep the scenery of that region (dry deciduous forest, hills, thorn scrub) and not the Himalayan foothills of the Corbett films.

| Release (IST) | Film | Book and PDF pages | Status |
|---|---|---|---|
| 18 Jan | The Man-Eater of Jowlagiri | Nine Man-Eaters and One Rogue, pp. 10-25 | planned |
| 19 Jan | The Spotted Devil of Gummalapur | Nine Man-Eaters and One Rogue, pp. 26-36 | planned |
| 20 Jan | The Striped Terror of Chamala Valley | Nine Man-Eaters and One Rogue, pp. 37-56 | planned |
| 21 Jan | The Hosdurga-Holalkere Man-Eater | Nine Man-Eaters and One Rogue, pp. 57-78 | planned |
| 22 Jan | The Rogue-Elephant of Panapatti | Nine Man-Eaters and One Rogue, pp. 79-85 | planned |
| 23 Jan | The Man-Eater of Segur | Nine Man-Eaters and One Rogue, pp. 86-104 | planned |
| 24 Jan | The Man-Eater of Yemmaydoddi | Nine Man-Eaters and One Rogue, pp. 105-122 | planned |
| 25 Jan | The Killer of Jalahalli | Nine Man-Eaters and One Rogue, pp. 123-131 | planned |
| 26 Jan | The Hermit of Devarayandurga | Nine Man-Eaters and One Rogue, pp. 132-140 | planned |
| 27 Jan | Byra, the Poojaree | Nine Man-Eaters and One Rogue, pp. 141-166 | planned |
| 28 Jan | The Tigers of Tagarthy | Nine Man-Eaters and One Rogue, pp. 167-179 | planned |
| 29 Jan | The Marauder of Kempekarai | Man-Eaters and Jungle Killers, pp. 184-209 | planned |
| 30 Jan | Alam Bux and the Big Black Bear | Man-Eaters and Jungle Killers, pp. 210-219 | planned |
| 31 Jan | The Mamandur Man-Eater | Man-Eaters and Jungle Killers, pp. 220-233 | planned |
| 1 Feb | The Crossed-Tusker of Gerhetti | Man-Eaters and Jungle Killers, pp. 234-248 | planned |
| 2 Feb | The Sangam Panther | Man-Eaters and Jungle Killers, pp. 249-264 | planned |
| 3 Feb | The Ramapuram Tiger | Man-Eaters and Jungle Killers, pp. 265-278 | planned |
| 4 Feb | The Great Panther of Mudiyanoor | Man-Eaters and Jungle Killers, pp. 279-289 | planned |
| 5 Feb | The Mauler of Rajnagara | Man-Eaters and Jungle Killers, pp. 290-301 | planned |
| 6 Feb | The Man-eating Panther of the Yellagiri Hills | The Black Panther of Sivanipalli, pp. 317-345 | planned |
| 7 Feb | Old Munuswamy and the Panther of Magadi | The Black Panther of Sivanipalli, pp. 346-361 | planned |
| 8 Feb | The Black Panther of Sivanipalli | The Black Panther of Sivanipalli, pp. 362-387 | planned |
| 9 Feb | The Killer From Hyderabad | The Black Panther of Sivanipalli, pp. 407-452 | planned |
| 10 Feb | The Big Bull Bison of Gedesal | The Black Panther of Sivanipalli, pp. 453-461 | planned |
| 11 Feb | The Maned Tiger of Chordi | The Black Panther of Sivanipalli, pp. 462-492 | planned |
| 12 Feb | Man-eater of Pegepalyam | The Black Panther of Sivanipalli, pp. 493-498 | planned |
| 13 Feb | The Call of the Man-Eater | The Call of the Man-Eater, pp. 503-535 | planned |
| 14 Feb | The Evil One of Umbalmeru | The Call of the Man-Eater, pp. 536-573 | planned |
| 15 Feb | The Black Rogue of the Moyar Valley | The Call of the Man-Eater, pp. 604-622 | planned |
| 16 Feb | The Sulekunta Panther | The Call of the Man-Eater, pp. 687-704 | planned |
| 17 Feb | From Mauler to Man-Eater | The Call of the Man-Eater, pp. 705-729 | planned |
| 18 Feb | The Novice of Manchi | The Tiger Roars, pp. 736-764 | planned |
| 19 Feb | The Lame Horror of Peddacheruvu | The Tiger Roars, pp. 765-793 | planned |
| 20 Feb | The Dumb Man-eater of Talavadi | The Tiger Roars, pp. 826-855 | planned |
| 21 Feb | The Killer of the Wynaad | The Tiger Roars, pp. 856-876 | planned |
| 22 Feb | The Man-Hater of Talainovu | The Tiger Roars, pp. 877-900 | planned |
| 23 Feb | Sher Khan and the Bettamugalam Man-eater | The Tiger Roars, pp. 901-917 | planned |
| 24 Feb | The Bellundur Ogre | Tales from Indian Jungles, pp. 931-962 | planned |
| 25 Feb | The Aristocrat of Amligola | Tales from Indian Jungles, pp. 963-980 | planned |
| 26 Feb | The Assassin of Diguvametta | Tales from Indian Jungles, pp. 981-1001 | planned |
| 27 Feb | The Strange Case of The Gerhetti Leopard | Tales from Indian Jungles, pp. 1030-1048 | planned |
| 28 Feb | The Lakkavalli Man-Eater | Tales from Indian Jungles, pp. 1049-1063 | planned |
| 1 Mar | The Anaibiddahalla Tigress | Jungles Long Ago, pp. 1199-1208 | planned |
| 2 Mar | The Man-Eater of the Crescent Mountains | This is the Jungle, pp. 1239-1271 | planned |
| 3 Mar | Bagh the Tiger | This is the Jungle, pp. 1324-1364 | planned |
| 4 Mar | The Villain of Windy Valley | This is the Jungle, pp. 1365-1386 | planned |
| 5 Mar | The Lonely Panther of Kuppa Gudda Hill | This is the Jungle, pp. 1387-1401 | planned |

Left out of the Anderson plan (not predator stories, the owner decides): the introductions, "A Panther's Way", "Snakes and Other Jungle Creatures", "A Night by the Camp Fire", "Jungle Days and Nights", "The Creatures of the Jungle", "The Queer Side of Things", "Ghooming at Dawn", "Tales of the Supernatural", "What the Thunderstorm Brought", the lore chapters of Jungles Long Ago, "This is the Jungle", "Ghooming by Night and Tracking by Day", "The Swami of Valaithothu", "The One-legged Dutchman of Wild Heritage", Jungle Tales For Children, Tales of Man Singh, The Fires of Passion and The Bond of Love (fiction and people stories).

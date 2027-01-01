# Owner lessons for the wildlife films (read first, before every film; newest wins)

Each correction the owner gives is written here the same day and applies to every later film on Echoes of Time and jungleNama. Where this file and another file (the plan, the production system, a task prompt) disagree, this file wins. If two lessons disagree, the later date wins. Add a line; do not delete one without the owner's word.

## Picture and continuity
1. **Never replay footage** (30 Dec 2026: "why glitchy in continuity"). No shot may show seconds of a clip that were already shown, also not zoomed in. Plan enough clips: runtime in seconds divided by about 6. `episodes/scripts/validate.py` rejects a replay.
2. **No dead stops** (30 Dec). A held comic panel must keep moving slowly, one or two in a film, and never in the middle of an action.
3. **Show what the voice is saying** (30 Dec: "the attack has no tiger"). Every line gets a picture of its own event. An attack shows the tiger and the person it attacks, without blood or wounds. A torn sack or an empty path is not a stand-in.
4. **When the story puts a person and the animal together, show both** (30 Dec: "the 10 foot person ... only shows the tiger"). The hunter above a sleeping tiger is one frame with both. This replaces the old ban for moments that the story itself contains. Still banned: friendly or posed pairs that never happened, blood, a dead or wounded animal.
5. **Show the big cat often** (30 Dec): at least a quarter of the clips, spread through the film, from the first minute.
6. **One colour mood per act**, no cold shot inside a warm scene (30 Dec).
7. **The right place and things** (30 Dec): Kumaoni houses (whitewashed stone and mud, slate roofs, carved wooden doors), Indian tools, clothes and faces, and one fixed description per person and animal, word for word in every prompt.
8. **Night scenes must be readable** (30 Dec): ask for moonlight or lamps; remake a near-black clip.
   Follow objects and people from shot to shot too: animals that ran away must not be back in the next shot (found while remaking the Chuka sample).
8a. **One look per film** (30 Dec: "why are some scenes photorealistic and some comic"). Never mix photo and drawn shots. The style sentence is the same in every prompt and names one look only, never "photorealistic" together with "comic"; a clip that comes out in another look is remade. The owner asked for a **dark noir comic** sample (black ink, blue-black shadows, pale moonlight, amber eyes); its style sentence is in `episodes/chuka-man-eater/noir/clips_job.json`. He then asked for a **2D watercolour graphic novel** sample (leaf green, golden mist, burnt orange tiger, ink outlines): `episodes/chuka-man-eater/watercolour/clips_job.json`, with the finish of `episodes/scripts/watercolour.py`. Fourth sample: **animated cinematic concept art** (stylised 3D animated feature look): `episodes/chuka-man-eater/cinematic/`. **Rejected by the owner on 31 Dec: "looks very cartoonist and for kids, I don't want to go in that direction".** Never again: "animated feature film", "stylised character", "large expressive eyes", round or funny faces. The films are serious thrillers for adults: realistic adult anatomy, small natural eyes, weathered grave faces, in every style. The look for the full films waits for his choice.
8b. **Keep place and light out of the shared style sentence** (30 Dec, found while making the fourth sample): "lush jungle, golden god rays" put palm trees and sunbeams into every shot, even at night. The style sentence names only the look; each shot names its own light, and the setting line says "Himalayan foothills of Kumaon, sal and oak forest, no palm trees".

## Making the clips
9. **VideoExpress Text To Video**, 8 s, Manual Video Length on, **enhance OFF** (29 and 30 Dec). Use the site's own network call, not the screen, after the first clip.
10. **No slow motion** (30 Dec).

## Sound
11. **Narrator Arjun** (`hin-arjun-male`), 30 Dec 2026.
12. **Narration at normal speed and in time with the picture** (30 Dec: it felt slow and late). `voice_tempo` 1.0; each line starts with its own picture.
13. **Clip sound stays well under the voice** (29 Dec): 0.07 in `docfilm`.
14. **Background music:** muted by the owner on the comic Panar (30 Dec). His production document of the same day asks for music that drops under the voice. The Chuka sample follows the document; use no music in other films until he has judged that sample.

## Story
15. **One continuous story** with links between scenes, in our own Hindi words, 10 to 15 minutes, never cut to fit (27 Dec).
16. **His production document** (`strategy/wildlife-production-system.md`, 30 Dec): a question in the first 30 seconds, acts, cliffhangers, silence before a reveal, a quality check.

16a. **Richer narration, and a reviewer** (30 Dec: "a bit more illustrative and longer, also add a narration reviewer"). Paint the place in a few words (light, wind, smoke, dust), then the event. Every script passes `episodes/scripts/narration_review.py text` before it is recorded and `... voice` on the recording (it listens with a speech recogniser and compares the words with the script); nothing is built while it says FIX. Each line is read against its book page and the note is kept in `narration.json`. The opening question ends inside 45 s and a quarter of the film has no voice.

## Publishing
17. **18:00 IST every day**, one long film and one Short on each channel (30 Dec). This replaces "private until released" (28 Dec) for films that passed every check.
18. **Two teaser Shorts for every long film** (30 Dec). Check that each new Short is really private or scheduled: `echoshort.yml` uploads went public at once.
19. **Hindi thumbnail**, no "?" in the big words (26 and 28 Dec), comic style for jungleNama.

## Working with the owner
20. **Check a film in motion before sending it**, not only still frames: cuts, replays, voice against picture (30 Dec).
21. **Send a sample for a new style first**, and make the full film only after his yes.
22. **Never leave a run idle**: start the next step when one ends, and pass `dry_run` false to `videoexpress.yml` (30 Dec: 80 minutes were lost).
- **31 Dec 2026, look approved ('Make it')**: the realistic painted look (`episodes/chuka-man-eater/film/make_clips.py`, `ST` + `EN`) for the whole film, and noir ink only when the man-eater brings death: the colour drains out (`drain.py`) and returns after it. In the ink the only colour left is the tiger's eyes and lamps. Night shots must be readable on a phone.
- **Before recording**: read every fact in the narration against the book pages themselves, not against notes, and check that each person is introduced before the story uses their name.
- **Do not write 'no palm trees' in a prompt**: naming a thing makes the generator draw it. Name the trees that belong there instead.
- **Mute the clips' own sound** (owner, 31 Dec 2026): the film carries only the narration and the background music. No ambience, no clip audio (`docfilm`: `clip_audio` left out; `assemble.py`: `clip_sound` not set). The music therefore never stops completely inside the film.
- **The closing sentence must fit the picture** (31 Dec): 'adult faces, weathered' on every prompt grew a man's face out of a still life and made two boys old. Shots with people, with children and without people each get their own closing sentence (`end()` in the Chuka `make_clips.py`). For a view from behind, start with 'The back of ...' and give no face description.
- Say what villagers wear in every shot that shows them (31 Dec: men without a stated costume came out bare-chested).
- **FINAL LOOK for every coming film (owner, 31 Dec 2026)**: the realistic painted look with noir ink for the man-eater's kills (`episodes/chuka-man-eater/film/`). Do not offer or start other styles unless the owner asks. The flat 2D hand-inked redesign was tried (branch `docs/2026-12-31-chuka-2d`) and rejected: the drawings hardly move.
- **No sound effects** (owner, 31 Dec 2026, after hearing a sample): narration and music only.
- **JungleNama gets the same painted film** (owner, 31 Dec 2026), with its own title, description and thumbnail; reuse the checked film with `episodefilm.yml` (`source_run`, `film_json`).
- **Narrator Kunal for the Talla Des film** (owner, 1 Jan 2027): VideoExpress Text to Speech, job kind `tts` (`shorts/videoexpress/runner.py` `tts_run`), voice Kunal, speed 1, pitch 0. This replaces Arjun for that film.
- **Film score instead of one looped track** (owner asked for a cinematic score, 1 Jan 2027; sample sent, waits for the owner's yes): cues that follow the story (`score` in the scenes file, `assemble.py`). Sample: "Oppressive Gloom" for dread, "The Descent" for the attack, "Majestic Hills" for the aftermath, all by Kevin MacLeod (incompetech.com), CC BY 4.0. Every description must then carry: `Music: "<titles>" Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0, http://creativecommons.org/licenses/by/4.0/`.
- **No Kunal** (owner, 1 Jan 2027: "not liking kunal, use another male voice, this should suit a documentary style"). It replaces the Kunal line above. He heard Arjun, Sanjay Patel and Aditya Gupta with the same opening lines and chose **Sanjay Patel for the Talla Des film** (Videosly voice id `Sanjay Patel`, 1 Jan 2027). A narrator must be a deep, calm documentary voice.
- **Rifle and clothes wording** (1 Jan 2027, found in the Talla Des clips): never write "scope" (it gets drawn); say "plain iron sights". Every woman, girl and boy gets full long winter clothes in the prompt. Rooms need their own setting sentence, otherwise hills appear indoors. Write "nobody looks at the viewer".
- **Film score approved, and it follows the story scene by scene** (owner, 1 Jan 2027: "swap it with the film score, make it according to scene, suspenseful when attack, so that it suits every scene"). Every film gets a `score.json` beside its shot list: one cue per story beat (dread, stalking, attack, grief, relief, chase, aftermath), crossfaded, written in `episodes/talla-des-man-eater/film/score.json` with the reason for each cue. Keep the voice 8 to 12 dB above the music (6 in the attacks). Tracks are fetched at build time, never stored in git; the Kevin MacLeod CC BY 4.0 credit with all titles goes in every description. This replaces the single looped Shadow of Kumaon track.

## What keeps viewers (owner, 1 Jan 2027: the YouTube Studio retention curve of our film "मोहन का आदमख़ोर बाघ", lrAqhTrC_Ao, pasted by him; 58.2% still watching at 1:00, about 30% past 16:00)
**What works, do more of it:** direct speech (the village woman at 5:13 was the highest spike), tracking on a dangerous path with close detail (7:50), a discovery after a quiet night (10:14), the moment the animal is suddenly very near (14:39), and a mystery that is answered at the very end.
**What loses viewers, stop it:** a slow scene-setting opening (42% left in the first minute; the mystery was only named at 1:45), and 20 to 30 seconds of routine detail right after a tense moment (camp, food, checking cartridges: 5:37 and 10:26).
Rules for every script from now on:
1. **The core mystery of the story is asked in the first 15 seconds** ("what was hidden in this tigress's body that made her a man-eater?") and answered only near the end, with the words of the question repeated.
2. **No black title card.** The title stands over a moving picture for about three seconds.
3. **Back-story takes at most 30 seconds** before the hunt begins.
4. **After every tense moment the next line moves the story on.** Travel, food, camp and equipment get one short sentence or none.
5. **Direct speech in at least six lines**, in our own words, and only where the book reports that the person said it.
6. **Few close-ups** (owner, same day: "the film has got more closeups, don't keep so many"): at most about one shot in eight is a close-up of a face or a head. The normal shot is wide or medium with the whole body, the place and the animal in one picture. The generator pushes in on faces: write wide shots "from behind" or "the camera stays far away and does not move", without a face description, and use the early part of a clip.
7. **Background music lower** (owner, same day): about 15 dB under the voice, and quieter in the gaps too.
8. **Every thumbnail is a different PICTURE** (owner, 1 Jan 2027: "each thumbnail must have some distinguishing factor, all look like one, I am not talking about the text"). The 13 thumbnails of December all had the text stack on the left and a big cat's head on the right. From now on each one is a full-frame scene from its own story, made with `shorts/scenethumb.py`, and differs from the last ones in at least three of: place of the animal, size of the animal (whole body, silhouette, eyes only), light and colour (gold day, blue night, red sky, fog, lamp light), people in the picture, angle. At most three big Hindi words, not always in the same corner. Echoes of Time and JungleNama get two different pictures for the same film. `python3 -m shorts.scenethumb check out.jpg name "idea"` compares it with every earlier one (`strategy/thumbnail-record.json`) and refuses a look-alike. This replaces the fixed `posterthumb` layout.
9. **Thumbnails come from JungleThumb** (owner, 1 Jan 2027: his JungleThumb master prompt, "only open source libraries, no API keys or logins", "use existing YouTube APIs"): `junglethumb-ai/` makes five different ideas per film (close-up, scale, encounter, hidden, aftermath) from the film's own clips, measures competitors through the repository's existing YouTube access, scores and compares them. Claude looks at all five, takes two different ones for the two channels and finishes them in `shorts/scenethumb.py` when a better crop or title is needed. Headlines on our channels stay Hindi (`--language hi`); English is only the program's default.

# Hindi documentary editor pass (owner, 22 Dec 2026)

Applies to EVERY documentary script (Echoes of Time history and Shadows of the Jungle, StorySutra history, any future Hindi film) after the first draft and before `curiousdoc check`. It is an editing pass on top of the research gate, never a replacement for it. Historical accuracy always wins over drama.

## Role
Expert Hindi documentary script editor, historical researcher, investigative storyteller and cinematic narration writer.

## Editing requirements
1. Keep the original story and its important facts.
2. Plain, conversational Hindi (words a listener uses at home); short sentences made for voice-over; easy for an AI voice to pronounce; no needless English words; no poetic or inflated language.
3. Cut unnecessary geography, repeated explanations and irrelevant statistics (a fact stays only if it moves the story or explains a cause).
4. Hook in the first 20 seconds; the central mystery or conflict is set early; suspense builds step by step instead of everything being said at once.
5. Historical people and the affected communities are characters, with what the sources actually say about them.
6. Chapter-to-chapter transitions so the story feels continuous; chapter-ending curiosity from a real open question, never an artificial cliffhanger; a new piece of information every few lines; no long static explanations.
7. Never invent conversations, incidents, quotations or events. Mark each statement as documented fact, historical account (who says it), personal opinion or scientific theory; flag unsupported claims instead of presenting them as fact; keep source ids on the claims (`claims` in script.json).
8. Verify dates, places, numbers and names against the research block.

## Story structure
1 cinematic opening hook, 2 background, 3 the central character or mystery, 4 conflict and escalation, 5 failed attempts and complications, 6 the main turning point, 7 climax and resolution, 8 explanation, legacy and present-day relevance, 9 one memorable conclusion and a question to the audience.

## Per-scene production output (for the sample and for the film's `doc` notes)
Scene number, Hindi narration, suggested duration (from the measured pace: Vikram Khanna 11.56 non-space characters a second + 0.3 s, at most about 118 characters a line), visual description, video-generation prompt, camera movement, sound effects and music, transition to the next scene, historical accuracy note.
**Camera movement is "locked camera, no zoom, no pan, no tilt" in every scene** (owner choice 20 Dec 2026, `"motion": "none"`); motion happens inside the frame. If the owner wants camera moves back, that is a decision to take explicitly.

## Final quality check (run before delivering a script)
Facts, repetition, spoken-Hindi readability, timeline consistency, enough build-up before the climax, a visual purpose for every scene, one memorable thought at the end, and no drama paid for with accuracy.

## Deliverables of the pass
1 editorial assessment, 2 list of factual corrections, 3 simplified final Hindi narration, 4 chapter-wise structure, 5 scene-by-scene production prompts, 6 sound and music direction, 7 thumbnail concept and title, 8 sources and fact-check notes (the research files written by `python3 -m shorts.curiousdoc research`).

# Mythology and epics policy (owner request, 5 Dec 2026)

Mythology (Ramayana, Mahabharata, Puranas, Vedic and regional traditions, and comparable stories of other traditions) is now ALLOWED as a content family `Mythology & Stories`, under these rules. It stays out of Myth Busters (rule 16 still bans busting religious beliefs). Research channels in this family (Devdutt Pattanaik, Amish Tripathi) remain topic and craft signals only: never copy their wording, structure or persona.

## What we do
1. **Retell and explain, never judge.** Tell the story, show the symbol, give the cultural context. Voice: "In the Mahabharata ...", "According to the Valmiki Ramayana ...", "In some tellings ...", "Many people see this as a symbol of ...". The video is labelled a story or tradition in the description.
2. **Name the source text** (text, book or section, translation or retelling) and note that tellings differ by region and era where they do. The plan's `research_summary` has a `Mythology:` line (source texts), a `Variants:` line (how the telling differs) and a `Sensitivities:` line (what could offend or be misread, and how the script avoids it).
3. **Meaning, not literal claims.** We present stories as stories and symbols as symbols. Open with the human question the story answers (fear, duty, jealousy, loyalty), the way viewers meet it today.
4. **Native Hindi** (rule 28), respectful register ("आप", honorifics for deities and figures as the tradition uses them), no mocking tone, no slang for sacred figures.
5. **Pictures**: cards, maps, timelines and icons only (the Paper UI). No AI-generated or drawn faces or bodies of deities or sacred figures, no memes, no jokes at a figure's expense.

## What we never do
- Claim a story is literally historical, or that "science proves" scripture, or the reverse (no "myth vs fact" ranking of faiths).
- Debunk, ridicule or compare religions or sects, or say one tradition's belief is right or wrong.
- Touch current disputes: temples and sites in dispute, politics, parties, elections, caste or community conflict, conversions, laws, communal events.
- Give worship, ritual, health, astrology or remedy advice, or promise results.
- Endorse a caste, gender or community hierarchy, or retell a story in a way that presents one as the point.
- Use a living person's name for opinions, or imitate any creator's voice, face or persona.
- Make claims about what believers "should" do.

## Review gate (until the owner lifts it)
The first mythology videos are NOT published automatically: the pipeline uploads them as PRIVATE (they are never scheduled) and the daily summary lists them for the owner's review in YouTube Studio. The owner lifts this gate by editing `shorts/mythology.py` (`REVIEW_FIRST`) through a pull request after reviewing at least three.

## How the plan is checked
`python3 -m shorts.plan validate` (through `shorts/mythology.py`) requires, for a plan whose niche contains "mythology": the `Mythology:`, `Variants:` and `Sensitivities:` lines; an attribution phrase in the narration of both languages; no banned claims words (English and Hindi); and no deity-image props. Failing plans are not rendered by the daily run.

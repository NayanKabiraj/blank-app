"""Paper UI videos (owner choice, 5 Dec 2026): the channel's explainer look for Shorts AND documentaries. Warm cream paper, dark app-window cards, big spring-in
headlines and a word-by-word caption pill with the key word highlighted (patterned on the reference reels the owner shared). The picture is drawn in code by
`scene.html` (one canvas, headless Chromium, frame by frame - no image generator, no stock footage) from the SAME plan schema as every other style: each scene's
`graphic` (title, keyword, stat, steps, flow, build, cycle, race, compare, bars, chat, quiz, myth) becomes a card, `animation_pack` = "paperui".

    python -m shorts.paperui.run --plan-file plan.json                    # Short: render + upload
    python -m shorts.paperui.run --plan-file doc.json --documentary       # documentary (1920x1080)
    python -m shorts.paperui.run --plan-file plan.json --dry-run          # render only
    python -m shorts.paperui.run --plan-file plan.json --validate-only

Narration, music, closing line, thumbnail, upload queue and history are the channel's usual ones (voice strict: Chatterbox calm, rule 9)."""
from __future__ import annotations

PACK = "paperui"

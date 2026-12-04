"""anidoodle chalkboard Shorts (owner request, 3 Dec 2026): EVERY CuriousLoop explainer video is a chalkboard film written as code on the anidoodle engine
(github.com/alexgreensh/anidoodle, Apache-2.0, pinned in anidoodle/ENGINE_PIN). The plan schema is the usual `shorts.plan.Plan`; `animation_pack` = the id of
the film in `anidoodle/films/<id>/film.ts`. Narration, captions, music, closing line, thumbnail, upload queue and history are the channel's usual ones.

    python -m shorts.anidoodle.run --plan-file plan.json              # render + upload
    python -m shorts.anidoodle.run --plan-file plan.json --dry-run    # render only
    python -m shorts.anidoodle.run --plan-file plan.json --validate-only
    python -m shorts.anidoodle.preview plan.json --lang en --out dir   # contact sheet from estimated timing (no TTS needed)

Guide: anidoodle/AUTHORING.md. Shared drawing helpers: anidoodle/chalklib/chalk.ts."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILMS = ROOT / "anidoodle" / "films"


def film_dir(film_id: str) -> Path:
    return FILMS / film_id


def film_exists(film_id: str) -> bool:
    return bool(film_id) and (film_dir(film_id) / "film.ts").exists()


def film_look(film_id: str) -> str:
    """The look a film declares in its `// LOOK: <name>` header ('' if none)."""
    m = __import__("re").search(r"^//\s*LOOK:\s*(\S.*)$", (film_dir(film_id) / "film.ts").read_text(encoding="utf-8"), __import__("re").M)
    return m.group(1).strip() if m else ""


def film_problems(film_id: str, lang: str, n_scenes: int) -> list[str]:
    """Static checks of a film file (the render itself is checked by `shorts.anidoodle.preview`)."""
    src = (film_dir(film_id) / "film.ts").read_text(encoding="utf-8")
    out = []
    if "export const film" not in src:
        out.append(f"film {film_id!r} must `export const film = chalkFilm(timing, (k) => {{ ... }})`")
    if "chalkFilm(" not in src or "./timing.json" not in src:
        out.append(f"film {film_id!r} must `import timing from \"./timing.json\"` and export a Film built with chalkFilm(timing, (k) => ...)")
    if film_look(film_id) != "chalkboard":
        out.append(f"film {film_id!r} must declare `// LOOK: chalkboard` in its header: the chalkboard is the only look (owner decision 4 Dec 2026, rules 27, 29, 31); variety comes from composition, figures and props")
    if lang == "hindi" and "k.L(" not in src:
        out.append(f"hindi: film {film_id!r} has no bilingual text - write every on-screen string with k.L(\"English\", \"हिन्दी\")")
    used = {int(m) for m in __import__("re").findall(r"k\.(?:p|during|scene|on|scoped)\(\s*(\d+)", src)}
    missing = [i + 1 for i in range(n_scenes) if i not in used]
    if missing:
        out.append(f"film {film_id!r}: scenes {missing} are never referenced (k.p(i, ...) / k.during(i)): every narration scene needs its own drawing")
    if "Math.random" in src or "Date.now" in src:
        out.append(f"film {film_id!r}: no Math.random / Date.now - every mark must be a pure function of the frame (use k.rng(seed))")
    return out

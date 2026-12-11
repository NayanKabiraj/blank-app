"""Recipe videos for the VideoExpress pipeline (owner request, 8 Dec 2026): a structured, validated recipe, ingredient scaling, "cook with my ingredients" checks and a recipe card.

Accuracy comes before visuals: `validate_recipe` flags quantities, units, step order, heat/time and food-safety gaps instead of letting uncertain instructions through.
A recipe job is an ordinary VideoExpress job (`kind` = "recipe") with a `recipe` block; each scene has a `label` (the quantities / heat / time shown ON the picture, because the AI pictures cannot spell)."""
from __future__ import annotations

import math
import re

UNITS = {"g", "kg", "ml", "l", "tsp", "tbsp", "cup", "cups", "piece", "pieces", "pinch", "clove", "cloves", "slice", "slices", "sprig", "sprigs", "to taste"}
HEATS = {"none", "low", "medium-low", "medium", "medium-high", "high"}
RAW_MEAT = re.compile(r"\b(chicken|pork|beef|mutton|lamb|fish|prawn|shrimp|turkey|sausage|mince|keema)\b", re.I)
EGG = re.compile(r"\begg(s)?\b", re.I)


def _norm(s: str) -> str:
    return re.sub(r"[^a-z ]", "", s.lower()).strip()


def validate_recipe(r: dict) -> list[str]:
    out: list[str] = []
    if not (r.get("title") or "").strip():
        out.append("recipe.title is required")
    if not isinstance(r.get("servings"), int) or r["servings"] < 1:
        out.append("recipe.servings must be a whole number of at least 1")
    for k in ("prep_min", "cook_min"):
        if not isinstance(r.get(k), (int, float)) or not 0 <= r[k] <= 480:
            out.append(f"recipe.{k} must be a number of minutes (0-480)")
    ings = r.get("ingredients") or []
    if len(ings) < 2:
        out.append("recipe.ingredients needs at least 2 ingredients")
    names = []
    for i, g in enumerate(ings, 1):
        nm = (g.get("name") or "").strip()
        names.append(_norm(nm))
        if not nm:
            out.append(f"ingredient {i} has no name")
        unit = g.get("unit")
        if unit not in UNITS:
            out.append(f"ingredient {nm or i}: unit {unit!r} is not one of {', '.join(sorted(UNITS))}")
        elif unit != "to taste" and not (isinstance(g.get("qty"), (int, float)) and g["qty"] > 0):
            out.append(f"ingredient {nm or i}: qty must be a number above 0 (or unit 'to taste')")
        if isinstance(g.get("qty"), (int, float)) and g.get("unit") in ("g", "ml") and g["qty"] > 5000:
            out.append(f"ingredient {nm}: {g['qty']} {g['unit']} is not plausible for a home recipe")
    steps = r.get("steps") or []
    if len(steps) < 3:
        out.append("recipe.steps needs at least 3 steps")
    used = set()
    for i, st in enumerate(steps, 1):
        txt = (st.get("text") or "").strip()
        if not txt:
            out.append(f"step {i} has no text")
        heat = st.get("heat", "none")
        if heat not in HEATS:
            out.append(f"step {i}: heat must be one of {', '.join(sorted(HEATS))}")
        mins = st.get("minutes")
        if heat != "none" and (not isinstance(mins, (int, float)) or mins <= 0):
            out.append(f"step {i}: a cooking step on heat needs `minutes` (how long)")
        if isinstance(mins, (int, float)) and mins > 240:
            out.append(f"step {i}: {mins} minutes is not plausible for one step")
        for n in st.get("ingredients") or []:
            if _norm(n) not in names:
                out.append(f"step {i} uses {n!r}, which is not in the ingredient list")
            used.add(_norm(n))
        low = _norm(txt)
        for n in names:
            if n and n in low:
                used.add(n)
    for n in names:
        if n and n not in used:
            out.append(f"ingredient {n!r} is listed but no step uses it")
    if steps and re.search(r"\b(serve|plate|garnish)\b", _norm(steps[0].get("text", ""))) and len(steps) > 1:
        out.append("the first step is a serving step: the order of the steps is not logical")
    text_all = " ".join((s.get("text") or "") for s in steps).lower()
    joined = " ".join(names)
    if RAW_MEAT.search(joined):
        sf = r.get("safety") or {}
        if not (sf.get("internal_temp_c") and sf.get("source")):
            out.append("meat, poultry and seafood need recipe.safety {internal_temp_c, source url} from a reliable source (food-safety guidance is never guessed)")
    if EGG.search(joined) and not re.search(r"\b(set|firm|cooked through|no longer runny|cooked)\b", text_all):
        out.append("a recipe with eggs must say when they are cooked (set / firm / cooked through)")
    if r.get("nutrition") and not r["nutrition"].get("estimate"):
        out.append("nutrition must be labelled as an estimate (nutrition.estimate: true) unless calculated from verified data")
    return out


def scale_recipe(r: dict, servings: int) -> dict:
    """The recipe for another number of servings: quantities scaled and rounded sensibly (pieces up to whole numbers, spoons to quarters, grams to 5)."""
    f = servings / r["servings"]
    new = dict(r, servings=servings, ingredients=[])
    for g in r["ingredients"]:
        g2 = dict(g)
        q = g.get("qty")
        if isinstance(q, (int, float)):
            v = q * f
            if g["unit"] in ("piece", "pieces", "clove", "cloves", "slice", "slices", "sprig", "sprigs"):
                v = math.ceil(v - 1e-9)
            elif g["unit"] in ("tsp", "tbsp", "cup", "cups", "pinch"):
                v = round(v * 4) / 4 or 0.25
            elif g["unit"] in ("g", "ml"):
                v = round(v / 5) * 5 or 5
            else:
                v = round(v, 2)
            g2["qty"] = int(v) if float(v).is_integer() else v
        new["ingredients"].append(g2)
    return new


def missing_ingredients(r: dict, have: list[str]) -> dict:
    """Mode B, 'cook with my ingredients': which listed ingredients the user has, which are missing (essential or optional) and the substitutions the recipe offers. Nothing essential is added silently."""
    have_n = {_norm(h) for h in have}
    avail, missing = [], []
    for g in r["ingredients"]:
        (avail if _norm(g["name"]) in have_n else missing).append(g)
    return {"available": [g["name"] for g in avail],
            "missing_essential": [g["name"] for g in missing if not g.get("optional")],
            "missing_optional": [g["name"] for g in missing if g.get("optional")],
            "substitutions": {g["name"]: g["substitute"] for g in missing if g.get("substitute")}}


def fmt_qty(g: dict) -> str:
    if g.get("unit") == "to taste":
        return f"{g['name']} to taste"
    q = g["qty"]
    q = f"{q:g}" if isinstance(q, float) else str(q)
    u = g["unit"]
    return f"{q} {u} {g['name']}" if u not in ("piece", "pieces") else f"{q} {g['name']}"


def card_markdown(r: dict) -> str:
    lines = [f"# {r['title']}", "", r.get("description", ""), "",
             f"Cuisine: {r.get('cuisine', '-')} | Prep {r['prep_min']} min | Cook {r['cook_min']} min | Serves {r['servings']}", "", "## Ingredients"]
    lines += [f"- {fmt_qty(g)}" + (" (optional)" if g.get("optional") else "") for g in r["ingredients"]]
    lines += ["", "## Steps"]
    for i, s in enumerate(r["steps"], 1):
        extra = ""
        if s.get("heat", "none") != "none":
            extra = f" ({s['heat']} heat, {s['minutes']:g} min)"
        lines.append(f"{i}. {s['text']}{extra}")
    if r.get("serving"):
        lines += ["", f"Serving: {r['serving']}"]
    if r.get("storage"):
        lines += ["", f"Storage: {r['storage']}"]
    sf = r.get("safety") or {}
    if sf.get("internal_temp_c"):
        lines += ["", f"Food safety: cook to {sf['internal_temp_c']} C inside (source: {sf.get('source', 'not given')})"]
    if sf.get("note"):
        lines += ["", f"Safety: {sf['note']}"]
    if r.get("nutrition"):
        lines += ["", f"Nutrition (estimate): {r['nutrition']}"]
    return "\n".join(lines) + "\n"


def coverage_problems(job: dict) -> list[str]:
    """Every ingredient must be visible to the viewer: named in a scene's on-screen label, narration or picture prompt."""
    text = " ".join(" ".join((sc.get("label") or "", sc.get("narration") or "", sc.get("image_prompt") or "")) for sc in job.get("scenes", [])).lower()
    out = []
    for g in job["recipe"]["ingredients"]:
        key = _norm(g["name"]).split()
        if key and not any(k in text for k in key[-1:]):
            out.append(f"ingredient {g['name']!r} never appears in a scene label, narration or picture prompt")
    for sc in job.get("scenes", []):
        pass
    return out

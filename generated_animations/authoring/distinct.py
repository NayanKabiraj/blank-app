"""Distinct-animation gate (owner request 29 Nov 2026): every topic gets its own animation, not the same scene structure re-skinned.

    python3 -m generated_animations.authoring.distinct <pack>          # problems (exit 1) or OK, plus the closest recent pack
    python3 -m generated_animations.authoring.distinct --table         # fingerprints of the recent packs (what to avoid)

The audit that started this: every pack from 23-29 Nov had the same skeleton - shots of exactly two scenes, every beat
`backdrop -> one live drawing -> tape strip`, a hard cut and a new gradient on every beat, the camera never moving.
A pack is read statically (shots.json + the AST of its modules), so the gate costs nothing and runs before the preview:

1. Camera: at least one continuous camera move (`Shot(ctx, n).world(make, keys)` with 2+ keyframes) - a push in, pan or pull back.
2. Shot grammar: the shot lengths are not all equal (some one-scene punches, some long one-takes), and not the same
   grouping as a recent pack.
3. Labels: two or more label devices (tape, callout, counter, text), and tape strips on at most half of the beats.
4. Inside the pack: no beat recipe (the ordered helpers a beat uses) on more than half of the beats.
5. Against earlier packs: structural similarity below 0.70 to every one (token profile + beat recipes + grouping), and not the
   same shot grouping as any of the last six.
Grandfathered packs (committed before this gate) are never re-checked; the gate applies to new packs only.
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENES = ROOT / "generated_animations" / "scenes"
DEVICES = {"backdrop", "card", "put", "text", "tape", "live", "mover", "world", "Shot", "transition", "callout", "counter",
           "ring_pings", "marker"}
LABELS = {"tape", "callout", "counter", "text"}
SKIP = {"vox2_demo", "moon_intro_sample", "grammar_demo"}   # samples and the reference pack, not videos
# Packs written before this gate (29 Nov 2026): never re-checked, but new packs are compared with them.
GRANDFATHERED = frozenset("""bh_fall_vox black_box_vox black_hole_doc chatgpt_vox cold_battery_vox earth_stop_vox gps_echo_vox gps_how_it_works gps_short
gps_story_doc ice_melt_doc indoor_find_vox internet_doc last_train_vox lightning_twice_vox mariana_dive_short mirror_rules_vox moon_gone_short
moon_intro_sample moon_lock_vox phone_prox_vox phone_tilt_vox silent_space_vox space_black_vox sun_bh_vox sun_white_vox ten_percent_vox tides_doc
time_flies_short time_flies_vox vox2_demo wireless_charge_vox""".split())
RECENT = 6
MAX_SIMILAR = 0.70


def _calls(node) -> list[str]:
    """Device tokens in source order."""
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            f = n.func
            name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
            if name in DEVICES:
                out.append((getattr(n, "lineno", 0), getattr(n, "col_offset", 0), name, n))
    return [x for x in sorted(out, key=lambda r: (r[0], r[1]))]


def _keys_len(call: ast.Call) -> int:
    arg = call.args[1] if len(call.args) > 1 else next((k.value for k in call.keywords if k.arg == "keys"), None)
    if isinstance(arg, (ast.List, ast.Tuple)):
        return len(arg.elts)
    return 2 if arg is not None else 1          # a computed key list counts as a move


def fingerprint(pack: str) -> dict:
    d = SCENES / pack
    shots = json.loads((d / "shots.json").read_text(encoding="utf-8"))
    groups = [len(s["scenes"]) for s in shots.get("shots", [])]
    tokens, recipes, moves, beats = Counter(), [], 0, 0
    for sh in shots.get("shots", []):
        f = d / f"{sh['module']}.py"
        if not f.exists():
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for _l, _c, name, call in _calls(tree):
            tokens[name] += 1
            if name == "world" and _keys_len(call) >= 2:
                moves += 1
        fns = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name.startswith("beat")]
        for fn in fns:
            recipes.append(tuple(dict.fromkeys(t[2] for t in _calls(fn) if t[2] in DEVICES - {"marker"})))
        beats += max(len(fns), len(sh["scenes"]))
    return {"pack": pack, "groups": groups, "tokens": dict(tokens), "recipes": recipes, "moves": moves, "beats": beats,
            "look": shots.get("look", ""), "stage": shots.get("stage", "")}


def similarity(a: dict, b: dict) -> float:
    ta, tb = Counter(a["tokens"]), Counter(b["tokens"])
    keys = set(ta) | set(tb)
    dot = sum(ta[k] * tb[k] for k in keys)
    na, nb = math.sqrt(sum(v * v for v in ta.values())), math.sqrt(sum(v * v for v in tb.values()))
    cos = dot / (na * nb) if na and nb else 0.0
    ra, rb = Counter(a["recipes"]), Counter(b["recipes"])
    rec = sum((ra & rb).values()) / max(1, max(sum(ra.values()), sum(rb.values())))
    grp = 1.0 if a["groups"] == b["groups"] else (0.5 if sorted(set(a["groups"])) == sorted(set(b["groups"])) else 0.0)
    return round(0.45 * cos + 0.35 * rec + 0.20 * grp, 3)


def _added(pack: str) -> int:
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", f"generated_animations/scenes/{pack}/shots.json"],
                             cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.split()
        return int(out[-1]) if out else 2 ** 40          # not committed yet = newest
    except Exception:  # noqa: BLE001
        return 2 ** 40


def recent(exclude: str = "", n: int = RECENT) -> list[str]:
    packs = [p.name for p in SCENES.iterdir() if (p / "shots.json").exists() and p.name not in SKIP and p.name != exclude]
    return sorted(packs, key=_added)[-n:]


def gated(pack: str) -> bool:
    return pack not in GRANDFATHERED and pack not in SKIP


def all_packs(exclude: str = "") -> list[str]:
    return [p.name for p in SCENES.iterdir() if (p / "shots.json").exists() and p.name not in SKIP and p.name != exclude]


def problems(pack: str) -> tuple[list[str], list[tuple[str, float]]]:
    """Self-checks, similarity to EVERY earlier pack, and the shot grouping against the last six (by commit order)."""
    fp = fingerprint(pack)
    out = []
    if fp["moves"] < 1:
        out.append("camera: no continuous camera move - put at least one shot in Shot(ctx, n).world(make, keys) with 2+ keyframes "
                   "(push in on the detail, pan along the path, pull back to reveal the scale)")
    g = fp["groups"]
    if len(g) >= 3 and len(set(g)) < 2:
        out.append(f"shot grammar: every shot has {g[0]} scenes ({g}) - mix lengths: a one-scene punch for the hook or reveal, a long one-take "
                   "for the mechanism")
    used = LABELS & set(fp["tokens"])
    if len(used) < 2:
        out.append(f"labels: only {sorted(used) or 'none'} - use two or more of tape / callout (points at a part) / counter (a ticking number) / text")
    if fp["tokens"].get("tape", 0) > max(1, fp["beats"] // 2):
        out.append(f"labels: {fp['tokens']['tape']} tape strips on {fp['beats']} beats - at most half the beats get a tape strip")
    if fp["recipes"]:
        top, k = Counter(fp["recipes"]).most_common(1)[0]
        if len(fp["recipes"]) >= 4 and k > len(fp["recipes"]) / 2:
            out.append(f"beats: {k} of {len(fp['recipes'])} beats use the same recipe {' -> '.join(top)} - give each beat its own way of showing its idea")
    near = sorted(((p, similarity(fp, fingerprint(p))) for p in all_packs(pack)), key=lambda r: -r[1])
    for p, s in near:
        if s >= MAX_SIMILAR:
            out.append(f"too close to pack {p} (similarity {s:.2f} >= {MAX_SIMILAR}): change the shot grammar, the camera and the label devices")
    for p in recent(pack):
        if fp["groups"] == fingerprint(p)["groups"] and len(fp["groups"]) >= 3:
            out.append(f"shot grouping {fp['groups']} is the same as recent pack {p}'s - vary where the shots break")
    return out, near


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pack", nargs="?")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    if a.table or not a.pack:
        for p in recent(n=12):
            f = fingerprint(p)
            print(f"{p:22} groups={f['groups']} moves={f['moves']} tokens={f['tokens']}")
        return 0
    probs, near = problems(a.pack)
    if near:
        print("closest recent packs: " + ", ".join(f"{p} {s:.2f}" for p, s in near[:3]))
    if probs:
        print("NOT DISTINCT:\n- " + "\n- ".join(probs))
        return 1
    print(f"OK: {a.pack} is distinct from the earlier packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())

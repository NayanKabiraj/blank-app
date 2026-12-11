"""Contextual hashtags and tags (owner request, 11 Dec 2026): every video's title, description and tags section carry phrases taken from THIS video
(its dish, its hacks, its place and season) that people really type into YouTube search (seo-research.yml autocomplete data), never a generic set.

    python -m shorts.contextual apply job.json data/seo/latest.json [more_seo.json ...]   # rewrites job["upload"]: title (+2 hashtags), tags (5-8), hashtags (3-5)
    python -m shorts.contextual show  job.json seo.json ...                                # prints the package (for a Videosly post: title, description, tags, hashtags)

How a phrase qualifies (no invented demand, rule 4/20):
- it is an autocomplete suggestion for one of the video's own seed queries, and
- every word in it is either a word of the video's `context` list (the dish, ingredients, hacks, setting, season, series) or a plain search word
  (how, make, recipe, kaise, kare, tips ...): so "luchi chicken recipe", "iron kadai price" or another channel's name can never slip in.
If no SEO data is available, the job's own `context` phrases are used and the run says "SEO data NOT AVAILABLE".
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SEARCH_WORDS = set("""how to make recipe recipes easy best style simple homemade in tips tricks and with at home
kaise kare karen karke kaisa banaye banate banana banaen ko ka ki ke se me mein par aur ya ek tarika tarike aasani asani nikale saaf rakhe useful information
for the a of on is way ways quick""".split())                     # plain search words only; languages, places, "asmr", "village" must come from the video's own context
MAX_TAG_CHARS = 450                   # YouTube allows 500 characters across all tags


def words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9ऀ-ॿ]+", s.lower())


def hashtag(phrase: str) -> str:
    """The phrase's own content words (plain search words like how/kaise/ko dropped, 'recipe' kept), joined: 'how to make luchi recipe' -> '#luchirecipe',
    'hari mirch ko store kaise kare' -> '#harimirchstore'. At most 4 words, letters and digits only (YouTube hashtags have no spaces)."""
    ws = [w for w in words(phrase) if w not in SEARCH_WORDS or w == "recipe"]
    return "#" + "".join(ws[:4])[:30]


def suggestions(seo_files: list[str]) -> list[list[tuple[str, float]]]:
    """One list per seed query: its autocomplete phrases with their scores, best first, the seed itself last."""
    out: list[list[tuple[str, float]]] = []
    for f in seo_files:
        try:
            d = json.loads(Path(f).read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        for q, v in (d.get("queries") or {}).items():
            got = sorted(((s["phrase"].lower().strip(), float(s.get("score") or 0)) for s in v.get("suggest") or [] if isinstance(s, dict) and s.get("phrase")), key=lambda x: -x[1])
            out.append(got + [(q.lower().strip(), 0.0)])
    return out


def qualifies(phrase: str, vocab: set[str]) -> bool:
    ws = words(phrase)
    content = [w for w in ws if w not in SEARCH_WORDS]
    return bool(ws) and bool(content) and all(w in vocab or w in SEARCH_WORDS for w in ws) and 2 <= len(ws) <= 7


def package(job: dict, seo_files: list[str], n_tags: int = 8, n_hashtags: int = 5) -> dict:
    """{title, tags, hashtags, description, seo_available} built from the job's `context` (list of phrases about THIS video) and the autocomplete data."""
    up = dict(job.get("upload") or {})
    ctx = [c.lower().strip() for c in (job.get("context") or []) if c.strip()]
    vocab = {w for c in ctx for w in words(c)}
    per_seed = [[p for p, _ in group if qualifies(p, vocab)] for group in suggestions(seo_files)]
    seo_ok = any(per_seed)
    picked, seen = [], set()
    def take(p: str) -> None:
        key = frozenset(w for w in words(p) if w not in SEARCH_WORDS)
        if key and key not in seen:
            seen.add(key)
            picked.append(p)
    for i in range(max((len(g) for g in per_seed), default=0)):      # round robin: the best phrase of every seed first, so each hack or dish is covered
        for g in per_seed:
            if i < len(g):
                take(g[i])
    for c in ctx:
        take(c)
    tags, total = [], 0
    for p in picked:
        if len(tags) >= n_tags or total + len(p) + 1 > MAX_TAG_CHARS:
            break
        tags.append(p)
        total += len(p) + 1
    tags = tags if len(tags) >= 5 else (tags + [c for c in ctx if c not in tags])[:max(5, len(tags))]
    hashtags = []
    for p in ([job["series_hashtag"]] if job.get("series_hashtag") else []) + tags:
        h = p if p.startswith("#") else hashtag(p)
        if h not in hashtags and len(h) > 3:
            hashtags.append(h)
        if len(hashtags) >= n_hashtags:
            break
    base = re.sub(r"\s#\S+", "", up.get("title") or job["title"]).strip()
    title = base
    for h in hashtags[:2]:                                            # two contextual hashtags in the title while it stays within YouTube's 100 (and leaves room for #Shorts)
        if len(title) + 1 + len(h) <= 90:
            title += " " + h
    desc = re.sub(r"\n*(#\S+\s*)+$", "", (up.get("description") or "").rstrip())
    desc = (desc + "\n\n" if desc else "") + " ".join(hashtags)
    return {"title": title, "title_core": base, "description": desc, "tags": tags, "hashtags": hashtags, "seo_available": seo_ok}


def apply(job: dict, seo_files: list[str]) -> dict:
    pk = package(job, seo_files)
    up = dict(job.get("upload") or {})
    up.update(title=pk["title"], description=pk["description"], tags=pk["tags"], hashtags=pk["hashtags"])
    job["upload"] = up
    job["contextual"] = {"seo_available": pk["seo_available"], "seo_files": seo_files}
    return pk


def main() -> int:
    if len(sys.argv) < 3 or sys.argv[1] not in ("apply", "show"):
        print(__doc__)
        return 2
    path, seo = Path(sys.argv[2]), sys.argv[3:]
    job = json.loads(path.read_text(encoding="utf-8"))
    pk = apply(job, seo) if sys.argv[1] == "apply" else package(job, seo)
    if sys.argv[1] == "apply":
        path.write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    if not pk["seo_available"]:
        print("SEO data NOT AVAILABLE: tags come from the video's own context phrases only")
    print(json.dumps(pk, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

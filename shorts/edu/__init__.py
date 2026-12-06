"""All-Domain Educational Video Intelligence Engine (owner request, 6 Dec 2026; CLAUDE.md rule 38, skill `edu-studio`).

The channel is an educational media studio across 30 knowledge domains, not a viral-facts generator. This package is the editorial brain around the existing pipeline: it does NOT render or upload.

    catalog.py   30 domains (visual treatment, sensitivity, seeds), 15 formats, 4 difficulty levels, the 6-stage teaching structure
    planner.py   the daily editorial mix (2 trending, 2 evergreen, 1 experimental for 5 videos), domain/format/level rotation with cooldowns
    check.py     research-quality and teaching-quality gate for a plan's `edu` block (sources, dates, claim status, extra verification for sensitive domains)
    ledger.py    data/edu/ledger.json: category, learning objective, sources, verification, level, performance, viewer comments (understanding vs confusion)

    python -m shorts.edu plan [--date D] [--slots 5] [--trend-domains a,b]
    python -m shorts.edu check plan.json
    python -m shorts.edu record plan.json [--video-id ID]      python -m shorts.edu report
    python -m shorts.edu domains | formats | levels
"""
ROOT = __import__("pathlib").Path(__file__).resolve().parents[2]
LEDGER = ROOT / "data" / "edu" / "ledger.json"

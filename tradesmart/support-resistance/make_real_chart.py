"""Scene 5: a REAL historical chart, Nifty 50 daily candles, with support and resistance ZONES found by a stated, reproducible rule.

Data: Yahoo Finance chart API, symbol ^NSEI, daily, range 3y, retrieved 16 Dec 2026 (a THIRD-PARTY copy of NSE index data; the official
NSE/niftyindices file was not downloaded, so the data status is PARTIALLY VERIFIED until it is cross-checked). Only a COMPLETED past window
is used (never presented as live). The zones are drawn from the data by this rule, nothing is typed in by hand:
  pivots  = candles whose high (low) is the highest (lowest) of the 5 candles on each side;
  window  = the 130-candle stretch with the most pivots that sit within 0.6 % of one level;
  zone    = the band from the lowest to the highest member of that cluster.

    python3 tradesmart/support-resistance/make_real_chart.py /path/to/yahoo_^NSEI.json     (first run: saves chart_data/c5_nifty50_daily.csv)
    python3 tradesmart/support-resistance/make_real_chart.py                              (later runs: reads the saved CSV)
"""
from __future__ import annotations

import csv
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import make_charts as mc  # noqa: E402

HERE = Path(__file__).parent
CSV = HERE / "chart_data" / "c5_nifty50_daily.csv"
SOURCE = "Yahoo Finance chart API, ^NSEI (Nifty 50), daily"
RETRIEVED = "16 Dec 2026"
W, K, TOL = 130, 5, 0.006


def load(json_path: str | None) -> list[tuple]:
    if json_path:
        r = json.load(open(json_path))["chart"]["result"][0]
        q = r["indicators"]["quote"][0]
        rows = [(datetime.fromtimestamp(t, timezone.utc).date().isoformat(), q["open"][i], q["high"][i], q["low"][i], q["close"][i], q["volume"][i])
                for i, t in enumerate(r["timestamp"]) if q["close"][i] is not None]
        return rows
    with CSV.open() as f:
        return [(a, float(o), float(h), float(l), float(c), float(v)) for a, o, h, l, c, v in list(csv.reader(f))[1:]]


def pivots(arr: np.ndarray, hi: bool) -> list[int]:
    out = []
    for i in range(K, len(arr) - K):
        w = arr[i - K:i + K + 1]
        if (hi and arr[i] == w.max()) or (not hi and arr[i] == w.min()):
            out.append(i)
    return out


def best_cluster(idx: list[int], arr: np.ndarray, s: int, e: int):
    v = [(i, arr[i]) for i in idx if s <= i < e]
    best = (0, None)
    for _, c in v:
        members = [x for _, x in v if abs(x - c) / c < TOL]
        if len(members) > best[0]:
            best = (len(members), (min(members), max(members)))
    return best


def find(rows: list[tuple]):
    H = np.array([r[2] for r in rows])
    L = np.array([r[3] for r in rows])
    ph, pl = pivots(H, True), pivots(L, False)
    best = None
    for s in range(0, len(rows) - W - 60):          # the last 60 candles are never used: no recent data is shown as if live
        nh, zh = best_cluster(ph, H, s, s + W)
        nl, zl = best_cluster(pl, L, s, s + W)
        if best is None or nh + nl > best[0]:
            best = (nh + nl, s, nh, zh, nl, zl)
    return best


def main() -> None:
    src = sys.argv[1] if len(sys.argv) > 1 else None
    rows = load(src)
    zones = CSV.with_name("c5_zones.json")
    if src:
        _, s, nh, zh, nl, zl = find(rows)
        win = rows[s:s + W]
        zones.parent.mkdir(exist_ok=True)
        zones.write_text(json.dumps({"pivot_highs": nh, "resistance": list(zh), "pivot_lows": nl, "support": list(zl)}))
    else:                                             # later runs: the saved window and the saved zones (the data is only 130 candles)
        z = json.loads(zones.read_text())
        nh, zh, nl, zl = z["pivot_highs"], tuple(z["resistance"]), z["pivot_lows"], tuple(z["support"])
        win, s = rows, 0
    if src:                                           # keep only the shown window (small, reproducible)
        with CSV.open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["date", "open", "high", "low", "close", "volume"])
            w.writerows([[a, round(o, 2), round(h, 2), round(l, 2), round(c, 2), int(v)] for a, o, h, l, c, v in win])
        win = load(None)
        s = 0
    d = {"open": np.array([r[1] for r in win]), "high": np.array([r[2] for r in win]), "low": np.array([r[3] for r in win]),
         "close": np.array([r[4] for r in win]), "volume": np.array([r[5] for r in win])}
    fig = mc.new_fig()
    ax = fig.add_axes([0.07, 0.33, 0.9, 0.55])
    axv = fig.add_axes([0.07, 0.1, 0.9, 0.2], sharex=ax)
    mc.style(ax, f"Nifty 50, daily: {win[0][0]} to {win[-1][0]} (HISTORICAL, completed period)")
    mc.style(axv, "")
    mc.draw(ax, d)
    mc.zone(ax, zh[0], zh[1], 0, len(win), f"RESISTANCE ZONE {zh[0]:,.0f}-{zh[1]:,.0f}  ({nh} pivot highs)", mc.GOLD)
    mc.zone(ax, zl[0], zl[1], 0, len(win), f"SUPPORT ZONE {zl[0]:,.0f}-{zl[1]:,.0f}  ({nl} pivot lows)", mc.GOLD)
    for i in range(len(win)):
        axv.bar(i, d["volume"][i], color=mc.GREEN if d["close"][i] >= d["open"][i] else mc.RED, width=0.7)
    axv.set_ylabel("Volume", color=mc.TEXT, fontsize=8)
    ticks = list(range(0, len(win), 20))
    axv.set_xticks(ticks)
    axv.set_xticklabels([win[i][0] for i in ticks], color=mc.TEXT, fontsize=8)
    plt = mc.plt
    plt.setp(ax.get_xticklabels(), visible=False)
    ax.set_xlim(-1, len(win))
    ax.set_ylim(d["low"].min() - 200, d["high"].max() + 350)
    fig.text(0.07, 0.035, f"Source: {SOURCE}; retrieved {RETRIEVED}. Third-party copy of NSE index data, not cross-checked. Zones found by a fixed rule (make_real_chart.py).",
             color=mc.TEXT, fontsize=8)
    fig.text(0.07, 0.012, "HISTORICAL DATA for education only. Not a recommendation. Past price behaviour does not predict future prices.", color=mc.GOLD, fontsize=8)
    fig.savefig(HERE / "charts" / "c5_real_nifty.png", facecolor=mc.NAVY)
    print(json.dumps({"window": [win[0][0], win[-1][0]], "candles": len(win), "resistance_zone": [round(zh[0], 2), round(zh[1], 2)], "pivot_highs": nh,
                      "support_zone": [round(zl[0], 2), round(zl[1], 2)], "pivot_lows": nl}))


if __name__ == "__main__":
    main()

"""TradeSmart India - Support and Resistance: SIMULATED teaching charts (reproducible, seeded).

Every price here is SIMULATED. There are no real dates, tickers or index levels: candles are numbered, the unit is "points",
and chart text is English only (matplotlib has no Devanagari shaping: Hindi labels are added in the video with libraqm); every picture carries the watermark "SIMULATED DATA - for education only". Real market data (scene 5) must come from
NSE/BSE downloads and is NOT generated here.

    python3 tradesmart/support-resistance/make_charts.py          # writes charts/*.png and chart_data/*.csv
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

HERE = Path(__file__).parent
NAVY, PANEL, GOLD, GREEN, RED, TEXT, GRID = "#0b1530", "#0f1d3f", "#f5c542", "#22c55e", "#ef4444", "#e5e9f2", "#1c2a52"
WATERMARK = "SIMULATED DATA - for education only"


def swings(n: int, targets: list[float], seed: int, noise: float = 0.55) -> np.ndarray:
    """Close prices that travel through the turning points in `targets` (a swing high or low every few candles) with noise in between:
    a teaching path in which price really does turn around the same zones several times. SIMULATED, not a market."""
    rng = np.random.default_rng(seed)
    legs = len(targets) - 1
    per = n / legs
    pts = []
    for i in range(n):
        k = min(int(i // per), legs - 1)
        t = (i - k * per + 1) / per
        base = targets[k] + (targets[k + 1] - targets[k]) * min(t, 1.0)
        pts.append(base + (0 if t >= 1.0 else rng.normal(0, noise)))
    return np.array(pts)


def candles(close: np.ndarray, seed: int, start: float, vol_base: float = 100.0) -> dict:
    rng = np.random.default_rng(seed + 1000)
    op = np.concatenate([[start], close[:-1]])
    wick_up = np.abs(rng.normal(0.7, 0.4, len(close)))
    wick_dn = np.abs(rng.normal(0.7, 0.4, len(close)))
    high = np.maximum(op, close) + wick_up
    low = np.minimum(op, close) - wick_dn
    volume = vol_base * (0.7 + rng.random(len(close)) * 0.8)
    return {"open": op, "high": high, "low": low, "close": close, "volume": volume}


def force(d: dict, i: int, o: float, h: float, l: float, c: float, v: float | None = None) -> None:
    """Hand-set candle i (used for the teaching moments: a rejection wick, a breakout close)."""
    d["open"][i], d["high"][i], d["low"][i], d["close"][i] = o, h, l, c
    if i + 1 < len(d["open"]):
        d["open"][i + 1] = c
    if v is not None:
        d["volume"][i] = v


def draw(ax, d: dict, x0: int = 0, upto: int | None = None) -> None:
    n = len(d["close"]) if upto is None else upto
    for i in range(n):
        o, h, l, c = d["open"][i], d["high"][i], d["low"][i], d["close"][i]
        col = GREEN if c >= o else RED
        ax.plot([x0 + i, x0 + i], [l, h], color=col, lw=1.1, zorder=3)
        ax.add_patch(Rectangle((x0 + i - 0.32, min(o, c)), 0.64, max(abs(c - o), 0.08), color=col, zorder=4))


def style(ax, title: str, vol: bool = False) -> None:
    ax.set_facecolor(NAVY)
    ax.tick_params(colors=TEXT, labelsize=8)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.grid(color=GRID, lw=0.5, alpha=0.7)
    if title:
        ax.set_title(title, color=GOLD, fontsize=12, loc="left", fontweight="bold")


def zone(ax, lo: float, hi: float, x_from: float, x_to: float, label: str, color: str = GOLD) -> None:
    ax.add_patch(Rectangle((x_from, lo), x_to - x_from, hi - lo, facecolor=color, alpha=0.18, edgecolor=color, lw=1.2, zorder=1))
    ax.text(x_from + 0.5, hi + 0.35, label, color=color, fontsize=9, fontweight="bold", zorder=6)


def mark(ax) -> None:
    ax.text(0.99, 0.02, WATERMARK, transform=ax.transAxes, ha="right", va="bottom", color=TEXT, alpha=0.55, fontsize=8)


def new_fig(w: float = 12.8, h: float = 7.2):
    fig = plt.figure(figsize=(w, h), dpi=100, facecolor=NAVY)
    return fig


def save_csv(name: str, d: dict) -> None:
    with (HERE / "chart_data" / f"{name}.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["candle", "open", "high", "low", "close", "volume"])
        for i in range(len(d["close"])):
            w.writerow([i + 1] + [round(float(d[k][i]), 2) for k in ("open", "high", "low", "close", "volume")])


# ---- datasets -----------------------------------------------------------------------------------------------------------
def data_hook() -> dict:
    c = swings(60, [91, 99.2, 92.5, 99.4, 93.5, 99.3, 95.5, 99.5], seed=11)
    d = candles(c, 11, 91)
    return d


def data_support() -> dict:
    # four swing lows around 92-93 (zone 91-93.5): one wick pokes just below the zone and closes back inside it
    c = swings(72, [100, 92.9, 101.5, 92.4, 101, 93.0, 102, 92.6, 100.5], seed=23, noise=0.45)
    d = candles(c, 23, 100)
    return d


def data_resistance(ending: str) -> dict:
    c = swings(48, [101, 109.0, 103, 109.2, 103.5, 109.3, 107.5, 108.6], seed=37, noise=0.45)
    d = candles(c, 37, 101)
    # the last candles: breakout (strong close above the zone on rising volume) or rejection (wick above, close back inside)
    if ending == "breakout":
        force(d, 45, 108.6, 110.4, 108.2, 110.2, 120)
        force(d, 46, 110.2, 112.9, 110.0, 112.6, 210)
        force(d, 47, 112.6, 114.4, 112.2, 114.0, 230)
    else:
        force(d, 45, 108.6, 110.4, 108.2, 110.2, 120)
        force(d, 46, 110.2, 112.4, 108.6, 108.9, 140)
        force(d, 47, 108.9, 109.6, 107.0, 107.4, 90)
    return d


# ---- figures ------------------------------------------------------------------------------------------------------------
def fig_hook(upto: int | None = None, path: Path | None = None):
    d = data_hook()
    fig = new_fig()
    ax = fig.add_axes([0.06, 0.1, 0.91, 0.78])
    style(ax, "")
    draw(ax, d, upto=upto)
    ax.axhline(100, color=GOLD, lw=1.6, ls="--", zorder=2)
    ax.text(1, 100.4, "RESISTANCE (simulated)", color=GOLD, fontsize=11, fontweight="bold")
    ax.set_xlim(-1, 62)
    ax.set_ylim(min(d["low"]) - 1, 103)
    mark(ax)
    if path:
        fig.savefig(path, facecolor=NAVY)
        plt.close(fig)
    return fig, ax, d


def fig_support(path: Path) -> None:
    d = data_support()
    fig = new_fig()
    ax = fig.add_axes([0.06, 0.1, 0.91, 0.78])
    style(ax, "Support zone: price reacts around an AREA, not one exact price (SIMULATED)")
    draw(ax, d)
    lo, hi = 91.0, 93.5
    zone(ax, lo, hi, 0, 71, "SUPPORT ZONE")
    touches = [i for i in range(len(d["low"])) if d["low"][i] <= hi + 0.4]
    picked, last = [], -10
    for i in touches:                                         # the first four separate touches
        if i - last > 6 and len(picked) < 4:
            picked.append(i)
            last = i
    for k, i in enumerate(picked, 1):
        ax.annotate(f"reaction {k}", xy=(i, d["low"][i]), xytext=(i, d["low"][i] - 3.2), color=TEXT, fontsize=9, ha="center",
                    arrowprops=dict(arrowstyle="->", color=TEXT, lw=1), zorder=7)
    ax.set_xlim(-1, 71)
    ax.set_ylim(min(d["low"]) - 5, max(d["high"]) + 2)
    mark(ax)
    fig.savefig(path, facecolor=NAVY)
    plt.close(fig)
    save_csv("c3_support", d)


def fig_resistance(path: Path) -> None:
    fig = new_fig()
    for col, ending, title in ((0, "breakout", "A) Breakout: strong CLOSE above the zone, volume rises"), (1, "reject", "B) Rejection: wick above, CLOSE back inside, volume fades")):
        d = data_resistance(ending)
        left = 0.05 + col * 0.48
        ax = fig.add_axes([left, 0.33, 0.44, 0.55])
        axv = fig.add_axes([left, 0.1, 0.44, 0.2], sharex=ax)
        style(ax, title)
        style(axv, "")
        draw(ax, d)
        zone(ax, 108.4, 110.4, 0, 48, "RESISTANCE ZONE")
        for i in range(len(d["close"])):
            axv.bar(i, d["volume"][i], color=GREEN if d["close"][i] >= d["open"][i] else RED, width=0.7)
        axv.set_ylabel("Volume", color=TEXT, fontsize=8)
        ax.set_xlim(-1, 48)
        ax.set_ylim(min(d["low"]) - 1, max(d["high"]) + 2)
        plt.setp(ax.get_xticklabels(), visible=False)
        mark(ax)
        save_csv(f"c4_resistance_{ending}", d)
    fig.savefig(path, facecolor=NAVY)
    plt.close(fig)


def fig_mistakes(path: Path) -> None:
    d = data_support()
    fig = new_fig()
    ax1 = fig.add_axes([0.05, 0.1, 0.44, 0.78])
    ax2 = fig.add_axes([0.54, 0.1, 0.44, 0.78])
    style(ax1, "Mistake: too many levels (noise, not a plan)")
    style(ax2, "Better: a few clear ZONES, not exact prices")
    for ax in (ax1, ax2):
        draw(ax, d)
        ax.set_xlim(-1, 71)
        ax.set_ylim(min(d["low"]) - 3, max(d["high"]) + 3)
        mark(ax)
    for y in np.linspace(min(d["low"]), max(d["high"]), 13):
        ax1.axhline(y, color=GOLD, lw=0.8, alpha=0.8)
    zone(ax2, 91.0, 93.5, 0, 71, "SUPPORT ZONE")
    zone(ax2, 100.6, 102.8, 0, 71, "RESISTANCE ZONE")
    fig.savefig(path, facecolor=NAVY)
    plt.close(fig)
    save_csv("c6_mistakes", d)


def main() -> None:
    (HERE / "charts").mkdir(exist_ok=True)
    (HERE / "chart_data").mkdir(exist_ok=True)
    fig_hook(path=HERE / "charts" / "c1_hook.png")
    save_csv("c1_hook", data_hook())
    fig_support(HERE / "charts" / "c3_support.png")
    fig_resistance(HERE / "charts" / "c4_resistance.png")
    fig_mistakes(HERE / "charts" / "c6_mistakes.png")
    print("charts written:", sorted(p.name for p in (HERE / "charts").glob("*.png")))


if __name__ == "__main__":
    main()

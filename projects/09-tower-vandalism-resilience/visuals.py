"""Figures for the tower vandalism study. Run after analysis.py:  python visuals.py"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Polygon, Rectangle

from analysis import LOAD_MW, VOLL_USD_PER_KWH, ens_table, outage_hours, risk_rank
from patrol import towers_in_band

OUT = Path(__file__).parent / "outputs"
BLUE, ORANGE = "#257de0", "#f47230"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
CRIT, SERIOUS, WARN = "#dc3c3d", "#f18a59", "#fbb315"
SEQ = ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

plt.rcParams.update({"font.size": 10, "text.color": TEXT, "axes.labelcolor": TEXT2,
                     "xtick.color": TEXT2, "ytick.color": TEXT2, "axes.edgecolor": GRID,
                     "axes.spines.top": False, "axes.spines.right": False})


def timeline():
    oh = outage_hours()
    fig, ax = plt.subplots(figsize=(9, 2.8))
    labels = ["Theft of bracing, T26 collapses", "Known-weak tower collapses during repair"]
    for i, (row, colour, lab) in enumerate(zip(oh.itertuples(), [BLUE, ORANGE], labels)):
        ax.barh(0, (row.end - row.start).total_seconds() / 86400, left=mdates.date2num(row.start),
                height=0.45, color=colour, edgecolor="white", linewidth=2)
        mid = row.start + (row.end - row.start) / 2
        share = row.hours / oh.hours.sum()
        ax.text(mdates.date2num(mid), 0.42, f"{row.hours:.0f} h ({share:.0%})", ha="center",
                fontsize=11, fontweight="bold")
        ax.text(mdates.date2num(mid), -0.42, lab, ha="center", fontsize=9, color=TEXT2)
    ax.set_ylim(-0.7, 0.7); ax.set_yticks([])
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d Dec"))
    ax.spines["left"].set_visible(False)
    ax.set_title("Rabai–Galu 132 kV: 108 hours without supply, 15–21 December 2026",
                 loc="left", fontsize=12, fontweight="bold")
    fig.tight_layout(); fig.savefig(OUT / "timeline.png", dpi=160); plt.close(fig)


def cost_heatmap():
    total_h = outage_hours().hours.sum()
    t = ens_table(total_h)
    grid = t.cost_usd_m.to_numpy().reshape(len(LOAD_MW), len(VOLL_USD_PER_KWH))
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    bins = np.array([0, 3, 6, 9, 12, 15, 100])
    idx = np.digitize(grid, bins) - 1
    for r in range(grid.shape[0]):
        for c in range(grid.shape[1]):
            colour = SEQ[idx[r, c]]
            ax.add_patch(Rectangle((c, r), 1, 1, facecolor=colour, edgecolor="white", linewidth=2))
            ax.text(c + 0.5, r + 0.5, f"${grid[r, c]:.1f}m", ha="center", va="center", fontsize=11,
                    fontweight="bold", color="white" if idx[r, c] >= 2 else TEXT)
    ax.set_xlim(0, 3); ax.set_ylim(0, 3)
    ax.set_xticks([0.5, 1.5, 2.5], [f"${v:g}/kWh" for v in VOLL_USD_PER_KWH.values()])
    ax.set_yticks([0.5, 1.5, 2.5], [f"{v} MW" for v in LOAD_MW.values()])
    ax.set_xlabel("Value of lost load (assumption)"); ax.set_ylabel("Load lost (assumption)")
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Cost of one week's outage (US dollars)", loc="left", fontweight="bold")
    fig.tight_layout(); fig.savefig(OUT / "cost_heatmap.png", dpi=160); plt.close(fig)


def tower_grades():
    """Schematic lattice tower with the zones that set each severity grade."""
    fig, ax = plt.subplots(figsize=(7.5, 7))
    ax.set_aspect("equal"); ax.axis("off")
    # body: legs taper from base (±3) to waist (±1) over 10 m, then a narrow top section
    levels = [0, 2.5, 5, 7.5, 10]
    half = lambda y: 3 - 0.2 * y
    zone = {0: CRIT, 1: CRIT, 2: SERIOUS, 3: SERIOUS}
    for i in range(4):
        y0, y1 = levels[i], levels[i + 1]
        ax.add_patch(Polygon([(-half(y0), y0), (half(y0), y0), (half(y1), y1), (-half(y1), y1)],
                             closed=True, facecolor=zone[i], alpha=0.18, edgecolor="none"))
        ax.plot([-half(y0), half(y1)], [y0, y1], color=TEXT2, lw=1)
        ax.plot([half(y0), -half(y1)], [y0, y1], color=TEXT2, lw=1)
        ax.plot([-half(y1), half(y1)], [y1, y1], color=TEXT2, lw=1)
    ax.plot([-3, -1], [0, 10], color=CRIT, lw=4); ax.plot([3, 1], [0, 10], color=CRIT, lw=4)
    ax.plot([-1, -0.6, 0.6, 1], [10, 15, 15, 10], color=TEXT2, lw=1.5)
    for y, w in [(11.5, 3.2), (13.5, 2.6)]:
        ax.plot([-w, w], [y, y], color=TEXT2, lw=2)
        for s in (-1, 1):
            ax.plot([s * w, s * w], [y, y - 1.1], color=TEXT2, lw=1)
            ax.plot(s * w, y - 1.2, "o", color=TEXT2, ms=5)
    ax.add_patch(Rectangle((-2.4, 3.0), 4.8, 0.35, facecolor=WARN, edgecolor="none"))
    for s in (-1, 1):
        ax.add_patch(Rectangle((s * 3 - 0.45, -0.8), 0.9, 0.8, facecolor=CRIT, edgecolor="none"))
    ax.plot([-4.5, 4.5], [-0.8, -0.8], color=TEXT2, lw=1)

    notes = [
        (CRIT, 1.2, "A  Critical: legs, stubs, bracing in bottom two panels\n    → exclusion zone, guys/ERS within 24 h, no climbing"),
        (SERIOUS, 7.0, "B  Major: bracing higher up, earthing cut\n    → repair within 7 days, re-inspect every 48 h"),
        (WARN, 3.6, "C  Minor: anti-climb device, plates, bolts\n    → next planned maintenance"),
    ]
    for colour, y, txt in notes:
        ax.plot([3.4, 5.0], [y, y], color=colour, lw=1.5)
        ax.text(5.15, y, txt, va="center", fontsize=9.5, color=TEXT)
    ax.text(-4.6, -1.6, "Schematic only, not to scale", fontsize=8, color=TEXT2)
    ax.set_xlim(-5, 15.5); ax.set_ylim(-2, 16)
    ax.set_title("Where missing members put a tower at risk", loc="left", fontweight="bold", fontsize=12)
    fig.tight_layout(); fig.savefig(OUT / "tower_grades.png", dpi=160); plt.close(fig)


def patrol_band(distance=9.2, line_km=40, span=350):
    lo, hi, band = towers_in_band(distance, line_km, span)
    n = int(line_km * 1000 // span) + 1
    xs = [(i - 1) * span / 1000 for i in range(1, n + 1)]
    fig, ax = plt.subplots(figsize=(10, 2.6))
    ax.axvspan(lo, hi, color=BLUE, alpha=0.12, lw=0)
    ax.plot([0, line_km], [0, 0], color=TEXT2, lw=1.5)
    ax.plot(xs, [0] * n, "|", color=TEXT2, ms=10)
    ax.plot(distance, 0, "v", color=ORANGE, ms=12, transform=ax.transData)
    ax.text(distance, -0.5, f"Relay: fault at {distance} km", ha="center", va="top", color=TEXT, fontsize=10, fontweight="bold")
    order = " → ".join(t for t, _ in band[:5])
    ax.text(hi + 3, 0.55, f"Patrol order, nearest first:\n{order} → …", fontsize=9.5, color=TEXT, va="center")
    ax.text((lo + hi) / 2, 0.95, f"Patrol {len(band)} towers, not {n}", ha="center", color=BLUE, fontsize=10)
    for x, name in [(0, "Sending-end\nsubstation"), (line_km, "Receiving-end\nsubstation")]:
        ax.plot(x, 0, "s", color=TEXT, ms=9)
        ax.text(x, -0.5, name, ha="center", va="top", fontsize=8, color=TEXT2)
    ax.set_ylim(-1.4, 1.3); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("Distance along line (km)")
    ax.set_title("patrol.py: from relay reading to a short patrol list", loc="left", fontweight="bold")
    fig.tight_layout(); fig.savefig(OUT / "patrol_band.png", dpi=160); plt.close(fig)


def risk_chart():
    rk = risk_rank().head(15)[::-1]
    fig, ax = plt.subplots(figsize=(7, 4.6))
    ax.barh(rk.tower, rk.risk_score, color=BLUE, height=0.7, edgecolor="white", linewidth=2)
    for y, v in enumerate(rk.risk_score):
        ax.text(v + 0.8, y, f"{v:.0f}", va="center", fontsize=8, color=TEXT2)
    ax.set_xlabel("Risk score (0–100)")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_title("Top 15 towers for a sensor pilot (simulated tower list)", loc="left", fontweight="bold")
    fig.tight_layout(); fig.savefig(OUT / "risk_top15.png", dpi=160); plt.close(fig)


if __name__ == "__main__":
    timeline(); cost_heatmap(); tower_grades(); patrol_band(); risk_chart()
    print("figures written to", OUT)

"""Field tool: turn a distance-relay fault location into the towers a patrol should check first.

Usage (control room or phone with Python):
    python patrol.py --distance 9.2 --line-km 40 --span 350
    python patrol.py --distance 9.2 --line-km 40 --span 350 --from-end      # relay at the far substation
    python patrol.py --distance 9.2 --line-km 40 --schedule towers.csv      # use the real tower schedule

towers.csv (optional) needs columns: tower, chainage_km  (distance from the sending-end substation)

How it works: a distance relay reports how far along the line the fault is. Its error is a few
percent of line length (set with --error). The tool lists every tower inside that band, nearest
first, so the patrol starts at the most likely tower instead of walking the whole line.
"""
import argparse
import csv


def towers_in_band(distance_km, line_km, span_m=350.0, error_pct=5.0, from_end=False, schedule=None):
    if from_end:  # relay at the receiving end measures from the other side
        distance_km = line_km - distance_km
    err = line_km * error_pct / 100
    lo, hi = max(0.0, distance_km - err), min(line_km, distance_km + err)

    if schedule:
        towers = [(r["tower"], float(r["chainage_km"])) for r in schedule]
    else:
        n = int(line_km * 1000 // span_m) + 1
        towers = [(f"T{i:03d}", (i - 1) * span_m / 1000) for i in range(1, n + 1)]

    band = [(t, c) for t, c in towers if lo <= c <= hi]
    band.sort(key=lambda tc: abs(tc[1] - distance_km))  # nearest to the relay estimate first
    return lo, hi, band


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--distance", type=float, required=True, help="relay fault distance, km")
    ap.add_argument("--line-km", type=float, required=True, help="line length, km")
    ap.add_argument("--span", type=float, default=350, help="average span, m (ignored with --schedule)")
    ap.add_argument("--error", type=float, default=5, help="relay location error, %% of line length")
    ap.add_argument("--from-end", action="store_true", help="relay is at the far-end substation")
    ap.add_argument("--schedule", help="CSV tower schedule with tower, chainage_km")
    a = ap.parse_args()

    sched = list(csv.DictReader(open(a.schedule))) if a.schedule else None
    lo, hi, band = towers_in_band(a.distance, a.line_km, a.span, a.error, a.from_end, sched)
    print(f"Search band: {lo:.1f} km to {hi:.1f} km from sending end ({len(band)} towers)")
    print("Patrol order (nearest to relay estimate first):")
    for i, (t, c) in enumerate(band, 1):
        print(f"  {i:2d}. {t}  at {c:.2f} km")


if __name__ == "__main__":
    main()

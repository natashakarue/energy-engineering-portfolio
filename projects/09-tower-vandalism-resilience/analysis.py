"""Transmission tower vandalism: what an outage costs, and which fixes pay for themselves.

Three parts:
  1. Energy not served (ENS) on the Rabai-Galu 132 kV line, December 2026 (public timeline).
  2. Break-even: how much each mitigation could cost per year and still pay back.
  3. Early warning: detect a weakened tower from a vibration sensor before it collapses
     (synthetic signal, same idea as my cable fault classification project).
  4. Risk ranking: which towers to fit with sensors first (synthetic tower list, method shown).

Load and value of lost load are not published for this line, so they are run as scenarios.
Run:  python analysis.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "outputs"
OUT.mkdir(exist_ok=True)

# ---- Scenarios (assumptions, not published figures) ----------------------------------
LOAD_MW = {"low": 15, "mid": 25, "high": 35}          # average load lost on the radial feed
VOLL_USD_PER_KWH = {"low": 1.0, "mid": 3.0, "high": 5.0}  # value of lost load
EVENTS_PER_YEAR = 2                                   # comparable outages on this line per year

# Restoration time each option achieves for a tower collapse (hours)
OPTIONS = {
    "Today (rebuild in place)": None,                 # uses the actual December 2026 hours
    "Emergency restoration structures (ERS)": 36,     # temporary towers erected while rebuilding
    "Sensors + ERS (collapse caught early)": 12,      # weakened tower found before collapse
    "Second supply path (N-1)": 0,                    # load moved to another line
}


def outage_hours() -> pd.DataFrame:
    inc = pd.read_csv(HERE / "data" / "incidents.csv")
    rg = inc[inc.line.str.startswith("Rabai-Galu")].copy()
    rg["start"] = pd.to_datetime(rg.start, format="%Y-%m-%d %H:%M")
    rg["end"] = pd.to_datetime(rg.end, format="%Y-%m-%d %H:%M")
    rg["hours"] = (rg.end - rg.start).dt.total_seconds() / 3600
    return rg[["incident_id", "start", "end", "hours", "cause"]]


def ens_table(hours: float) -> pd.DataFrame:
    rows = []
    for lname, mw in LOAD_MW.items():
        mwh = mw * hours
        for vname, voll in VOLL_USD_PER_KWH.items():
            rows.append({"load": f"{lname} ({mw} MW)", "voll": f"{vname} (${voll}/kWh)",
                         "ens_mwh": round(mwh), "cost_usd_m": round(mwh * 1000 * voll / 1e6, 2)})
    return pd.DataFrame(rows)


def break_even(hours_today: float) -> pd.DataFrame:
    mw, voll = LOAD_MW["mid"], VOLL_USD_PER_KWH["mid"]
    rows = []
    for name, h in OPTIONS.items():
        h = hours_today if h is None else h
        avoided_h = hours_today - h
        saving = avoided_h * mw * 1000 * voll * EVENTS_PER_YEAR
        rows.append({"option": name, "outage_hours_per_event": round(h, 1),
                     "ens_mwh_per_year": round(h * mw * EVENTS_PER_YEAR),
                     "max_annual_cost_usd_m": round(saving / 1e6, 2)})
    return pd.DataFrame(rows)


def tower_signal(seed: int = 7):
    """Synthetic daily estimate of the tower's first natural frequency (Hz) from an accelerometer.

    Removing bracing lowers stiffness, so the frequency drops (f ~ sqrt(k/m)).
    Day 40: bracing removed (-6% stiffness -> about -3% frequency). Day 55: more members removed.
    """
    rng = np.random.default_rng(seed)
    days = np.arange(90)
    f = 2.00 + 0.01 * np.sin(2 * np.pi * days / 30) + rng.normal(0, 0.008, days.size)  # temperature
    f[40:] *= np.sqrt(0.94)
    f[55:] *= np.sqrt(0.90)
    return days, f


def detect(f: np.ndarray, baseline_days: int = 30, z_limit: float = 4.0) -> int | None:
    """First day the frequency falls below its healthy baseline, two days in a row."""
    base = f[:baseline_days]
    z = (f - base.mean()) / base.std()
    low = np.where(z < -z_limit)[0]
    for d in low:
        if d + 1 in low:
            return int(d)
    return None


def risk_rank(n: int = 120, seed: int = 3) -> pd.DataFrame:
    """Synthetic tower list scored 0-100. Weights are the method; replace inputs with survey data."""
    rng = np.random.default_rng(seed)
    t = pd.DataFrame({
        "tower": [f"T{i:03d}" for i in range(1, n + 1)],
        "km_to_road": rng.uniform(0, 5, n).round(2),
        "km_to_settlement": rng.uniform(0, 8, n).round(2),
        "past_incidents_1km": rng.poisson(0.4, n),
        "radial_line": rng.random(n) < 0.6,           # no alternative supply
        "load_served_mw": rng.choice([10, 25, 60], n),
    })
    access = 1 - t.km_to_road / 5
    exposure = 1 - t.km_to_settlement / 8
    history = np.minimum(t.past_incidents_1km, 3) / 3
    consequence = (t.load_served_mw / 60) * np.where(t.radial_line, 1.0, 0.4)
    likelihood = 0.35 * access + 0.25 * exposure + 0.40 * history
    t["risk_score"] = (100 * likelihood * consequence).round(1)
    return t.sort_values("risk_score", ascending=False).reset_index(drop=True)


def sensor_power(avg_w: float = 0.5, psh: float = 5.0, autonomy_days: int = 3,
                 derate: float = 0.7, dod: float = 0.8) -> dict:
    """Size the solar panel and battery for one tower sensor node (accelerometer + tilt + GSM).

    psh = peak sun hours (Coast/Kwale, assumption); derate covers dust, heat, charge losses.
    """
    wh_day = avg_w * 24
    panel_w = wh_day / (psh * derate)
    battery_wh = wh_day * autonomy_days / dod
    return {"load_wh_per_day": round(wh_day, 1), "panel_w_min": round(panel_w, 1),
            "panel_w_chosen": next(w for w in (5, 10, 20, 30, 50) if w >= 2 * panel_w),  # 2x margin
            "battery_wh": round(battery_wh)}


def fault_to_tower(distance_km: float, span_m: float = 350, error_pct: float = 5,
                   line_km: float = 40) -> tuple[int, int, int]:
    """Turn a distance-relay fault location into a short list of towers for the patrol.

    Distance relays typically locate within a few % of line length. Span and line length are
    assumptions for a 132 kV line; replace with the line's tower schedule.
    """
    err_km = line_km * error_pct / 100
    lo = max(0.0, distance_km - err_km); hi = min(line_km, distance_km + err_km)
    first, last = int(lo * 1000 // span_m) + 1, int(hi * 1000 // span_m) + 1
    return first, last, last - first + 1


if __name__ == "__main__":
    oh = outage_hours()
    total_h = oh.hours.sum()
    print(oh.to_string(index=False))
    print(f"\nTotal hours without supply on Rabai-Galu: {total_h:.1f} h\n")

    ens = ens_table(total_h)
    ens.to_csv(OUT / "ens_scenarios.csv", index=False)
    print(ens.to_string(index=False))

    be = break_even(total_h)
    be.to_csv(OUT / "break_even.csv", index=False)
    print("\n" + be.to_string(index=False))

    days, tilt = tower_signal()
    alarm = detect(tilt)
    print(f"\nMembers removed on day 40; sensor alarm on day {alarm}")
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(days, tilt, color="#257de0", label="Natural frequency (synthetic)")
    ax.axvline(40, color="grey", ls="--", label="Bracing removed")
    if alarm is not None:
        ax.plot(alarm, tilt[alarm], "o", ms=10, color="#f47230", label=f"Alarm (day {alarm})")
    ax.set_xlabel("Day"); ax.set_ylabel("Frequency (Hz)")
    ax.set_title("Bracing removed on day 40, alarm on day 40 (simulated signal)")
    ax.legend(frameon=False); fig.tight_layout(); fig.savefig(OUT / "tilt_alarm.png", dpi=150)

    rk = risk_rank()
    rk.head(15).to_csv(OUT / "top15_towers.csv", index=False)
    print("\nTop 5 towers for sensors:\n" + rk.head(5).to_string(index=False))

    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(be.option[::-1], be.outage_hours_per_event[::-1], color="#257de0")
    for y, h in enumerate(be.outage_hours_per_event[::-1]):
        ax.text(h + 1, y, f"{h:.0f} h", va="center")
    ax.set_xlabel("Hours without supply per event")
    ax.set_title("Rabai-Galu: outage length under each option")
    fig.tight_layout(); fig.savefig(OUT / "options_hours.png", dpi=150)

    sp = sensor_power()
    print(f"\nSensor node power: {sp}")
    first, last, n = fault_to_tower(9.2)
    print(f"Relay says fault at 9.2 km -> patrol towers T{first:03d}-T{last:03d} ({n} towers, not the whole line)")

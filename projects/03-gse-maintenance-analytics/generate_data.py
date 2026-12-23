"""Generate a synthetic maintenance work-order log for a ground support equipment (GSE) fleet.

The data is made up. It copies the structure of a typical maintenance log
(equipment, preventive vs corrective work, downtime, fault category) so the
analysis can be shared publicly. It contains no airline or company data.

Usage:
    python generate_data.py            # writes data/work_orders.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
START = pd.Timestamp("2026-01-01")
END = pd.Timestamp("2026-12-31")

# equipment type -> (units in fleet, mean days between failures, mean repair hours)
FLEET = {
    "Ground Power Unit": (6, 45, 5.0),
    "Tow Tractor": (8, 60, 4.0),
    "Belt Loader": (10, 40, 3.0),
    "Air Conditioning Unit": (4, 35, 6.0),
    "Pushback Tug": (5, 55, 7.0),
}

FAULTS = {
    "Electrical": 0.30,
    "Hydraulic": 0.20,
    "Engine": 0.18,
    "Tyres and brakes": 0.14,
    "Body and structure": 0.10,
    "Controls and sensors": 0.08,
}

PM_INTERVAL_DAYS = 30
PM_HOURS = 2.5
PM_ON_TIME_RATE = 0.88


def generate(seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for eq_type, (units, mtbf_days, mttr_h) in FLEET.items():
        for n in range(1, units + 1):
            unit = f"{eq_type[:3].upper()}-{n:02d}"

            # preventive maintenance, planned every 30 days
            due = START + pd.Timedelta(days=int(rng.integers(0, PM_INTERVAL_DAYS)))
            while due <= END:
                late = 0 if rng.random() < PM_ON_TIME_RATE else int(rng.integers(3, 15))
                done = due + pd.Timedelta(days=late)
                if done <= END:
                    rows.append([unit, eq_type, "Preventive", due, done, "Scheduled service",
                                 round(max(0.5, rng.normal(PM_HOURS, 0.5)), 1)])
                due += pd.Timedelta(days=PM_INTERVAL_DAYS)

            # corrective maintenance: failures arrive as a random (exponential) process
            t = START + pd.Timedelta(days=float(rng.exponential(mtbf_days)))
            while t <= END:
                fault = rng.choice(list(FAULTS), p=list(FAULTS.values()))
                hours = round(max(0.5, rng.lognormal(np.log(mttr_h), 0.5)), 1)
                rows.append([unit, eq_type, "Corrective", pd.NaT, t.normalize(), fault, hours])
                t += pd.Timedelta(days=float(rng.exponential(mtbf_days)))

    df = pd.DataFrame(rows, columns=["unit_id", "equipment_type", "work_type", "due_date",
                                     "completed_date", "fault_category", "downtime_hours"])
    df = df.sort_values("completed_date").reset_index(drop=True)
    df.insert(0, "work_order", [f"WO-{i:05d}" for i in range(1, len(df) + 1)])
    return df


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "work_orders.csv"
    out.parent.mkdir(exist_ok=True)
    df = generate()
    df.to_csv(out, index=False)
    print(f"Wrote {len(df)} work orders to {out}")

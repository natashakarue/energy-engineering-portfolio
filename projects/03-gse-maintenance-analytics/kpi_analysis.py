"""Maintenance KPIs for a GSE fleet: MTBF, MTTR, availability, PM compliance, fault Pareto.

Usage:
    python generate_data.py
    python kpi_analysis.py            # writes outputs/*.csv and outputs/*.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
PERIOD_HOURS = 365 * 24
PM_GRACE_DAYS = 2  # PM counts as on time if done within 2 days of the due date


def fleet_kpis(df: pd.DataFrame) -> pd.DataFrame:
    units = df.groupby("equipment_type")["unit_id"].nunique()
    cm = df[df.work_type == "Corrective"]
    failures = cm.groupby("equipment_type").size()
    repair_h = cm.groupby("equipment_type")["downtime_hours"].sum()
    total_down = df.groupby("equipment_type")["downtime_hours"].sum()

    k = pd.DataFrame({"units": units, "failures": failures, "repair_hours": repair_h,
                      "total_downtime_hours": total_down}).fillna(0)
    fleet_hours = k.units * PERIOD_HOURS
    k["MTBF_hours"] = (fleet_hours - k.total_downtime_hours) / k.failures
    k["MTTR_hours"] = k.repair_hours / k.failures
    k["availability_pct"] = 100 * (1 - k.total_downtime_hours / fleet_hours)
    return k.round(1).sort_values("availability_pct")


def pm_compliance(df: pd.DataFrame) -> float:
    pm = df[df.work_type == "Preventive"].copy()
    late_days = (pd.to_datetime(pm.completed_date) - pd.to_datetime(pm.due_date)).dt.days
    return round(100 * (late_days <= PM_GRACE_DAYS).mean(), 1)


def fault_pareto(df: pd.DataFrame) -> pd.DataFrame:
    cm = df[df.work_type == "Corrective"]
    p = cm.groupby("fault_category")["downtime_hours"].agg(["count", "sum"])
    p = p.sort_values("sum", ascending=False)
    p["cumulative_pct"] = (100 * p["sum"].cumsum() / p["sum"].sum()).round(1)
    return p.rename(columns={"count": "failures", "sum": "downtime_hours"})


def plot_pareto(p: pd.DataFrame, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(p.index, p.downtime_hours, color="#2f6f9f")
    ax.set_ylabel("Corrective downtime (hours)")
    ax.tick_params(axis="x", rotation=25)
    ax2 = ax.twinx()
    ax2.plot(p.index, p.cumulative_pct, color="#d9822b", marker="o")
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("Cumulative share (%)")
    ax.set_title("Where corrective downtime comes from")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def plot_monthly(df: pd.DataFrame, path: Path) -> None:
    d = df.copy()
    d["month"] = pd.to_datetime(d.completed_date).dt.to_period("M").dt.to_timestamp()
    m = d.pivot_table(index="month", columns="work_type", values="work_order",
                      aggfunc="count").fillna(0)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for col, colour in (("Preventive", "#2f6f9f"), ("Corrective", "#d9822b")):
        if col in m:
            ax.plot(m.index, m[col], marker="o", label=col, color=colour)
    ax.set_ylabel("Work orders")
    ax.set_title("Work orders per month")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    df = pd.read_csv(HERE / "data" / "work_orders.csv")
    out = HERE / "outputs"
    out.mkdir(exist_ok=True)

    k = fleet_kpis(df)
    p = fault_pareto(df)
    k.to_csv(out / "fleet_kpis.csv")
    p.to_csv(out / "fault_pareto.csv")
    plot_pareto(p, out / "fault_pareto.png")
    plot_monthly(df, out / "monthly_work_orders.png")

    print(k.to_string())
    print(f"\nPM compliance (done within {PM_GRACE_DAYS} days of due): {pm_compliance(df)}%")
    print("\n" + p.to_string())

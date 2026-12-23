"""Chart: string voltage against the inverter's limits for 6 to 22 modules per string.

Run:  python plot_string_window.py   -> string_window.png
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from pv_sizing import INVERTER_50KW as INV, MODULE_550W as M, NAIROBI_EXAMPLE as S

BLUE, ORANGE, TEXT2, GRID, CRIT = "#257de0", "#f47230", "#666666", "#e6e6e6", "#dc3c3d"

voc_cold = M.voc_v * (1 + M.beta_voc_per_c * (S.t_min_c - 25))
vmp_hot = M.vmp_v * (1 + M.beta_vmp_per_c * (S.t_cell_max_c - 25))
n = list(range(6, 23))

fig, ax = plt.subplots(figsize=(8, 4.2))
ax.axhspan(INV.v_mppt_min, INV.v_mppt_max, color=BLUE, alpha=0.08, lw=0)
ax.axhline(INV.v_dc_max, color=CRIT, lw=1.5)
ax.text(6, INV.v_dc_max + 20, f"Inverter max DC {INV.v_dc_max:.0f} V", color=CRIT, fontsize=9)
ax.text(6, INV.v_mppt_max - 45, f"Inverter MPPT range {INV.v_mppt_min:.0f}–{INV.v_mppt_max:.0f} V", color=BLUE, fontsize=9)
ax.plot(n, [k * voc_cold for k in n], color=ORANGE, lw=2, marker="o", ms=4)
ax.plot(n, [k * vmp_hot for k in n], color=BLUE, lw=2, marker="o", ms=4)
ax.text(22.2, 22 * voc_cold, "Voc at 10 °C\n(cold morning)", va="center", fontsize=9)
ax.text(22.2, 22 * vmp_hot, "Vmp at 70 °C\n(hot module)", va="center", fontsize=9)
ax.plot(21, 21 * voc_cold, "o", ms=11, mfc="none", mec="#191919", mew=1.5)
ax.annotate(f"Chosen: 21 modules\n{21 * voc_cold:.0f} V, 1% under the limit", (21, 21 * voc_cold),
            xytext=(14.5, 1170), fontsize=9, arrowprops=dict(arrowstyle="-", color=TEXT2))
ax.set_xlabel("Modules per string"); ax.set_ylabel("String voltage (V)")
ax.set_xlim(5.5, 25); ax.set_ylim(0, 1300); ax.set_xticks(range(6, 23, 2))
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.set_title("String length window: 550 W modules, 50 kW inverter", loc="left", fontweight="bold")
fig.tight_layout(); fig.savefig("string_window.png", dpi=160)
print("saved string_window.png")

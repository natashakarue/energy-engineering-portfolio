"""First-pass sizing of a grid-tied rooftop solar PV system.

Gives a quick, checkable starting point before a full PVsyst simulation:
system size, module count, inverter size, string length limits, annual
energy (P50 and P90) and share of the site's demand covered.

Usage:
    python pv_sizing.py                      # runs the Nairobi example
"""
from dataclasses import dataclass
import math


@dataclass
class Site:
    annual_demand_kwh: float          # site consumption per year
    daytime_share: float              # share of demand used in daylight hours (0-1)
    roof_area_m2: float               # usable roof area
    specific_yield_kwh_per_kwp: float  # P50 yield, from PVGIS or PVsyst
    p90_factor: float = 0.92          # P90 / P50 ratio (inter-annual and model uncertainty)
    t_min_c: float = 10.0             # record low ambient temperature
    t_cell_max_c: float = 70.0        # hot cell temperature


@dataclass
class Module:
    p_stc_w: float
    voc_v: float
    vmp_v: float
    area_m2: float
    beta_voc_per_c: float   # e.g. -0.0027 means -0.27 %/°C
    beta_vmp_per_c: float


@dataclass
class Inverter:
    p_ac_kw: float
    v_dc_max: float
    v_mppt_min: float
    v_mppt_max: float


ROOF_PACKING = 0.70  # share of roof area usable for modules after access paths and setbacks


def size_system(site: Site, mod: Module, inv: Inverter, dc_ac_ratio: float = 1.2) -> dict:
    # 1. Target size: cover daytime demand, never more than the roof allows
    target_kwp = site.annual_demand_kwh * site.daytime_share / site.specific_yield_kwh_per_kwp
    roof_kwp = site.roof_area_m2 * ROOF_PACKING / mod.area_m2 * mod.p_stc_w / 1000
    kwp = min(target_kwp, roof_kwp)

    # 2. String limits from temperature-corrected voltages
    voc_cold = mod.voc_v * (1 + mod.beta_voc_per_c * (site.t_min_c - 25))
    vmp_hot = mod.vmp_v * (1 + mod.beta_vmp_per_c * (site.t_cell_max_c - 25))
    vmp_cold = mod.vmp_v * (1 + mod.beta_vmp_per_c * (site.t_min_c - 25))
    max_per_string = min(math.floor(inv.v_dc_max / voc_cold),
                         math.floor(inv.v_mppt_max / vmp_cold))
    min_per_string = math.ceil(inv.v_mppt_min / vmp_hot)
    if min_per_string > max_per_string:
        raise ValueError("No valid string length: module and inverter voltages do not match")

    # 3. Round module count to whole strings of the longest valid length
    per_string = max_per_string
    strings = max(1, round(kwp * 1000 / mod.p_stc_w / per_string))
    modules = strings * per_string
    kwp = modules * mod.p_stc_w / 1000

    # 4. Inverters
    n_inverters = max(1, math.ceil(kwp / dc_ac_ratio / inv.p_ac_kw))
    ac_kw = n_inverters * inv.p_ac_kw

    # 5. Energy
    p50 = kwp * site.specific_yield_kwh_per_kwp
    p90 = p50 * site.p90_factor
    daytime_demand = site.annual_demand_kwh * site.daytime_share

    return {
        "dc_kwp": round(kwp, 2),
        "modules": modules,
        "strings": strings,
        "modules_per_string": per_string,
        "string_range": (min_per_string, max_per_string),
        "voc_cold_string_v": round(per_string * voc_cold, 1),
        "inverters": n_inverters,
        "ac_kw": ac_kw,
        "dc_ac_ratio": round(kwp / ac_kw, 2),
        "module_area_m2": round(modules * mod.area_m2, 1),
        "p50_kwh": round(p50),
        "p90_kwh": round(p90),
        "solar_share_of_demand_p90_pct": round(100 * min(p90, daytime_demand) / site.annual_demand_kwh, 1),
        "roof_limited": roof_kwp < target_kwp,
    }


# Example: a commercial building in Nairobi. Replace with real site data.
NAIROBI_EXAMPLE = Site(
    annual_demand_kwh=240_000,
    daytime_share=0.65,
    roof_area_m2=1_000,
    specific_yield_kwh_per_kwp=1_550,  # assumption; confirm with PVGIS / PVsyst
)
MODULE_550W = Module(p_stc_w=550, voc_v=49.9, vmp_v=41.9, area_m2=2.58,
                     beta_voc_per_c=-0.0027, beta_vmp_per_c=-0.0035)
INVERTER_50KW = Inverter(p_ac_kw=50, v_dc_max=1100, v_mppt_min=200, v_mppt_max=1000)


if __name__ == "__main__":
    r = size_system(NAIROBI_EXAMPLE, MODULE_550W, INVERTER_50KW)
    for k, v in r.items():
        print(f"{k:32s} {v}")

import pytest

from pv_sizing import INVERTER_50KW, MODULE_550W, NAIROBI_EXAMPLE, Inverter, Site, size_system


def test_string_voltage_stays_below_inverter_limit():
    r = size_system(NAIROBI_EXAMPLE, MODULE_550W, INVERTER_50KW)
    assert r["voc_cold_string_v"] <= INVERTER_50KW.v_dc_max


def test_modules_are_whole_strings():
    r = size_system(NAIROBI_EXAMPLE, MODULE_550W, INVERTER_50KW)
    assert r["modules"] == r["strings"] * r["modules_per_string"]


def test_p90_below_p50():
    r = size_system(NAIROBI_EXAMPLE, MODULE_550W, INVERTER_50KW)
    assert r["p90_kwh"] < r["p50_kwh"]


def test_small_roof_limits_size():
    small = Site(annual_demand_kwh=240_000, daytime_share=0.65, roof_area_m2=200,
                 specific_yield_kwh_per_kwp=1_550)
    r = size_system(small, MODULE_550W, INVERTER_50KW)
    assert r["roof_limited"]
    assert r["module_area_m2"] <= 200


def test_mismatched_inverter_raises():
    bad = Inverter(p_ac_kw=50, v_dc_max=60, v_mppt_min=200, v_mppt_max=1000)
    with pytest.raises(ValueError):
        size_system(NAIROBI_EXAMPLE, MODULE_550W, bad)

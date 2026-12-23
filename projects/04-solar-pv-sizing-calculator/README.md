# Solar PV sizing calculator

A short Python tool for a first-pass design of a grid-tied rooftop solar system. I use it to get a sensible starting point and check the numbers before I build the full simulation in PVsyst ([project 05](../05-pvsyst-commercial-rooftop)).

## What it works out

- System size (kWp) from the site's daytime demand, limited by the usable roof area
- Number of modules and strings
- String length limits, using module voltages corrected for temperature (cold Voc against the inverter's maximum DC voltage, hot Vmp against the bottom of the MPPT range)
- Number of inverters and the DC/AC ratio
- Annual energy at P50 and P90, and the share of site demand that solar covers

## How to run

```bash
python pv_sizing.py
python plot_string_window.py   # string voltage chart
python -m pytest        # 5 checks: voltage limit, whole strings, P90 < P50, roof limit, bad inverter match
```

## Example: commercial building in Nairobi

Inputs: 240,000 kWh/year demand, 65% used in daytime, 1,000 m² roof, 550 W modules, 50 kW inverters, specific yield of 1,550 kWh/kWp/year (an **assumption** I still need to confirm with PVGIS and PVsyst).

| Output | Value |
|--------|------:|
| DC size | 103.95 kWp |
| Modules | 189 (9 strings × 21) |
| String Voc at 10 °C | 1,090 V (inverter limit 1,100 V) |
| Inverters | 2 × 50 kW |
| Energy P50 / P90 | 161,122 / 148,233 kWh per year |
| Demand covered (P90) | 61.8% |

![String window](string_window.png)

## What I checked and what's still open

- The string Voc is within 1% of the 1,100 V limit. I'd drop to 20 modules per string if the site's record low is under 10 °C.
- 9 strings don't split evenly between 2 inverters. PVsyst will show whether 5 + 4 strings across the MPPT inputs works, or whether 10 strings of 19 or 20 is better.
- The P90 factor of 0.92 is a simple assumption. PVsyst's P50/P90 evaluation will replace it.

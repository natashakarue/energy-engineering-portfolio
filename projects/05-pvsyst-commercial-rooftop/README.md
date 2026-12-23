# PVsyst design: 100 kWp commercial rooftop solar, Nairobi

**Status: in progress.** This is the full simulation of the system sized in [project 04](../04-solar-pv-sizing-calculator). The drawings are in [project 06](../06-autocad-pv-single-line-diagram).

## Brief

Design a grid-tied rooftop PV system of about 100 kWp for a commercial building in Nairobi that uses 240,000 kWh a year. Report the expected energy, the losses and the share of demand covered, at P50 and P90.

## Steps

1. **Site and weather:** create the Nairobi site in PVsyst. Import weather data from Meteonorm (built in) and PVGIS, and compare the two.
2. **Orientation:** low tilt (about 5 to 10°, since Nairobi is near the equator). Compare north-facing, south-facing and east-west layouts.
3. **System:** choose the module and inverter from the PVsyst database. Set the string length from project 04 and check PVsyst's voltage warnings.
4. **Losses:** soiling, module temperature, wiring (DC and AC), mismatch, module quality, inverter efficiency.
5. **Shading:** build a simple 3D scene with parapet walls and any rooftop equipment.
6. **Self-consumption:** load the building's hourly demand profile to see how much solar is used on site and how much is exported.
7. **P50/P90:** run PVsyst's probability evaluation.
8. **Report:** export the PVsyst report (PDF) to `reports/`.

## Results to record

| Result | P50 | P90 |
|--------|----:|----:|
| Annual energy (kWh) | | |
| Specific yield (kWh/kWp/year) | | |
| Performance ratio (%) | | |
| Share of demand covered (%) | | |

Also record the loss diagram (screenshot) and the three biggest losses, with what could reduce each one.

## Files

```
inputs/    module and inverter datasheets, demand profile (CSV), weather data comparison
reports/   PVsyst report (PDF), loss diagram, screenshots
```

## Software

PVsyst has a free 30-day trial and student licences. Do the simulation work in one block so the trial covers it.

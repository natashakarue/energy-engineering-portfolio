# Natasha Karue | Electrical and Energy Engineering Portfolio

Electrical and Electronic Engineering graduate (Dedan Kimathi University of Technology, Second Class Honours Upper Division, 2026). I've done internships in power transmission (KETRACO, 220/66 kV Athi River Substation) and aviation maintenance (Kenya Airways, Ground Support Equipment), and I'm trained in data analysis with Excel and Power BI.

This repository holds my engineering work: finished projects, tools I've built, and the solar PV and design projects I'm working on now (PVsyst, AutoCAD, Python).

[LinkedIn](https://www.linkedin.com/in/natasha-karue-295451381)

## Featured: tower vandalism on Kenya's grid

In December 2026, 13 transmission towers were vandalised in under a week. I traced 77% of the 108-hour Rabai–Galu 132 kV outage to a second, already-weakened tower collapsing during repair. I then built a field toolkit: a weakened-tower protocol, a patrol checklist, a relay-to-tower patrol tool and a sensor pilot spec. [Read the study →](projects/09-tower-vandalism-resilience)

![Outage timeline](projects/09-tower-vandalism-resilience/outputs/timeline.png)

## Projects

| # | Project | Tools | Status |
|---|---------|-------|--------|
| 09 | [**Transmission tower vandalism: cutting a 108-hour outage to hours**](projects/09-tower-vandalism-resilience) | Python, protection, sensors, field procedures | Completed (Dec 2026) |
| 01 | [Fault detection and classification in underground transmission cables](projects/01-cable-fault-classification) | MATLAB, Simulink, machine learning | Completed (final-year project, 2026) |
| 02 | [Substation operations and maintenance notes](projects/02-substation-maintenance-notes) | Protection, testing, permit-to-work | Completed (learning notes) |
| 03 | [Ground support equipment maintenance analytics](projects/03-gse-maintenance-analytics) | Python, Excel, Power BI | Working version |
| 04 | [Solar PV sizing calculator](projects/04-solar-pv-sizing-calculator) | Python | Working version |
| 05 | [PVsyst design: commercial rooftop solar, Nairobi](projects/05-pvsyst-commercial-rooftop) | PVsyst, PVGIS | In progress |
| 06 | [AutoCAD single-line diagram and layout for a rooftop PV system](projects/06-autocad-pv-single-line-diagram) | AutoCAD | In progress |
| 07 | [Walk-through energy audit of a commercial building](projects/07-energy-audit-walkthrough) | Excel, Power BI | Planned |
| 08 | [Load flow and short-circuit study on a test network](projects/08-load-flow-pandapower) | Python (pandapower) | Planned |

## How the projects connect

```mermaid
flowchart LR
    subgraph Grid["Power systems"]
        P01["01 Cable fault<br/>classification"] --> P09["09 Tower vandalism<br/>field toolkit"]
        P02["02 Substation<br/>notes"] --> P09
        P08["08 Load flow<br/>study"]
    end
    subgraph Solar["Solar PV design"]
        P04["04 Sizing<br/>(Python)"] --> P05["05 Simulation<br/>(PVsyst)"] --> P06["06 Drawings<br/>(AutoCAD)"]
    end
    subgraph Data["Maintenance and energy data"]
        P03["03 GSE<br/>analytics"]
        P07["07 Energy<br/>audit"]
    end
    P04 -. "sensor power" .-> P09
    P04 -. "rooftop solar" .-> P07
    style P09 fill:#dbeafe,stroke:#257de0
```

Projects 04, 05 and 06 belong together. One 100 kWp rooftop system is sized in Python, simulated in PVsyst and drawn in AutoCAD.

## Skills

- **Power systems:** substation equipment, protection relays, transmission line inspection, fault analysis
- **Solar PV:** system sizing, string design, energy yield simulation (PVsyst, in progress)
- **Design:** AutoCAD (single-line diagrams, layouts)
- **Simulation and code:** MATLAB, Simulink, Python
- **Data:** Excel, Power BI, data analysis and visualisation
- **Maintenance:** planned preventive maintenance, breakdown response, defect recording, safety procedures

## Repository layout

```
projects/     one folder per project, each with its own README
docs/         setup guide for this repository
templates/    README template for new projects
ROADMAP.md    what I am learning next and the projects that go with it
```

## Contact

Get in touch through [LinkedIn](https://www.linkedin.com/in/natasha-karue-295451381).

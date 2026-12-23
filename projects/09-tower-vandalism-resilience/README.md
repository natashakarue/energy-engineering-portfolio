# Transmission tower vandalism: cutting a 108-hour outage down to hours

**Status:** completed (first version, December 2026) · **Tools:** Python, power systems protection, structural health monitoring, solar sizing · **Data:** public reports only

> Independent study by Natasha Karue, built only from public news reports and statements. It contains no internal data, drawings or readings from KETRACO or anyone else, and doesn't represent KETRACO's views.

## The problem

In under a week in December 2026, vandals damaged **13 transmission towers in Kenya, and 5 collapsed** (Energy CS Opiyo Wandayi, 17 December 2026).

The worst case was the **Rabai–Galu 132 kV line**, which supplies the South Coast (Likoni, Diani, Kwale, Msambweni, Lungalunga):

| Time | Event | Hours without supply |
|------|-------|---------------------:|
| 15 Dec, 08:03 | Line trips after bracing is stolen. Tower T26 collapses. | |
| 16 Dec | Restored after about 25 hours of continuous work | **25** |
| 17 Dec, about 18:00 | A **second, already weakened tower collapses during reinforcement works** | |
| 21 Dec, 05:22 | Fully restored | **83** |
| | **Total** | **108** |

![Outage timeline](outputs/timeline.png)

**Main finding: 77% of the outage came from the second collapse.** That tower was already known to be weak. The biggest loss came from how the repair was sequenced, not from the theft itself, and that's within the maintenance team's control.

## How much it cost

The load on this line and a value of lost load (VoLL) haven't been published, so I ran them as scenarios.

| Load lost | Energy not served | Cost at $1/kWh | Cost at $3/kWh | Cost at $5/kWh |
|-----------|------------------:|---------------:|---------------:|---------------:|
| 15 MW | 1,626 MWh | $1.6m | $4.9m | $8.1m |
| **25 MW** | **2,709 MWh** | $2.7m | **$8.1m** | $13.6m |
| 35 MW | 3,793 MWh | $3.8m | $11.4m | $19.0m |

![Cost heatmap](outputs/cost_heatmap.png)

Even the lowest case is $1.6 million (US dollars) for one line in one week.

## What each fix is worth

Middle case: 25 MW, $3/kWh, two events like this a year. The last column is the most an option could cost per year and still pay for itself. Compare it with supplier quotes.

| Option | Outage per event | Break-even budget per year |
|--------|-----------------:|---------------------------:|
| Today (rebuild in place) | 108 h | |
| Emergency restoration structures (ERS) | 36 h | $10.9m |
| Tower sensors plus ERS (weakness caught early) | 12 h | $14.5m |
| Second supply path to the South Coast (N-1) | 0 h | $16.3m |

![Outage hours by option](outputs/options_hours.png)

Why a radial line hurts: one feed means one failure takes out the whole area.

```mermaid
flowchart LR
    R["Rabai 132 kV substation"] -->|"Rabai–Galu 132 kV<br/>single feed (radial)"| G["Galu substation"]
    G --> L1["Likoni, Diani"]
    G --> L2["Kwale, Msambweni, Lungalunga"]
    X["Second source<br/>(to be studied)"] -. "N-1 path" .-> G
    style X stroke-dasharray: 5 5
```

The 2024 national blackout shows why N-1 matters. On 6 September 2024, a single 220 kV trip at Suswa plus an HVDC trip removed 488 MW (27.3% of generation) and partly collapsed the grid. The Ministry's own list of fixes after that event included alternative evacuation lines. In the December 2026 Kiambu incident, supply moved to other lines, but capacity limits left some customers on low voltage. A second path only helps if it can carry the load.

## Recommendations

1. **Now, at no capital cost:** adopt a weakened-tower protocol. Brace or bypass a damaged tower before replacing members, and inspect two towers either side. This targets the 83 hours. See the [field toolkit](field/FIELD_TOOLKIT.md).
2. **Within 3 months:** keep ERS kits at the Coast and Central regional depots, so a collapse takes about 36 hours to restore instead of days.
3. **Within 6 months:** pilot vibration and lean sensors on the top 15 towers of radial lines, chosen with the risk ranking.
4. **Planning:** study a second supply path for radial loads such as the South Coast.

## From problem to fix

```mermaid
flowchart LR
    A["Theft of bracing"] --> B["Tower weakened"]
    B --> C["Collapse and line trip"]
    C --> D["Long rebuild:<br/>108 h"]
    B -. "Sensor alarm,<br/>same day" .-> E["Brace or bypass<br/>before repair"]
    C -. "patrol.py,<br/>12 towers" .-> F["Fault found fast"]
    F --> G["ERS up in<br/>about 36 h"]
    style D fill:#fde2d6,stroke:#f47230
    style E fill:#dbeafe,stroke:#257de0
    style G fill:#dbeafe,stroke:#257de0
```

## Field toolkit (ready to use)

![Tower severity grades](outputs/tower_grades.png)

![Relay to patrol](outputs/patrol_band.png)


| Tool | File |
|------|------|
| Weakened-tower protocol (first 24 h) | [field/FIELD_TOOLKIT.md](field/FIELD_TOOLKIT.md#1-weakened-tower-protocol-first-24-hours) |
| Patrol checklist with A/B/C severity grades | [field/FIELD_TOOLKIT.md](field/FIELD_TOOLKIT.md#2-patrol-checklist-and-severity-grades) |
| Relay distance to a patrol list of towers | [patrol.py](patrol.py) |
| Inspection log template | [field/tower_inspection_log.csv](field/tower_inspection_log.csv) |
| Sensor pilot specification | [field/FIELD_TOOLKIT.md](field/FIELD_TOOLKIT.md#5-tower-sensor-specification-pilot) |

## Early warning: catching a weakened tower

Removing bracing makes a tower less stiff, so its natural vibration frequency drops (frequency is proportional to √(stiffness/mass)). A low-cost accelerometer on the tower leg picks this up. In a simulated case, members removed on day 40 trigger the alarm on day 40, before any lean is visible.

![Sensor alarm](outputs/tilt_alarm.png)

![Top 15 towers](outputs/risk_top15.png)

I used the same approach as my [cable fault classification project](../01-cable-fault-classification): turn a signal into features, learn what normal looks like, and flag what isn't. Each sensor is solar-powered. Using my [PV sizing method](../04-solar-pv-sizing-calculator), 12 Wh/day needs a 10 W panel and a 45 Wh battery.

## Where my experience comes in

- **Protection relays:** during my attachment at a 220/66 kV substation I took relay readings. `patrol.py` turns a distance relay's fault location into about 12 towers to check, instead of the whole line.
- **Permit-to-work and safe switching:** the protocol keeps isolation and approved method statements in charge of every repair step.
- **Maintenance records:** the inspection log uses the same discipline as defect recording, so incidents become data.

## Files

```
analysis.py        energy not served, break-even, sensor detection, risk ranking, sensor power
visuals.py         all figures in outputs/
patrol.py          field tool: relay fault distance -> towers to patrol, nearest first
data/incidents.csv public incident log with a source for every row
field/             field toolkit and inspection log template
outputs/           tables and charts
```

Run: `pip install numpy pandas matplotlib`, then `python analysis.py` and `python visuals.py`.

## Limits

- Load, VoLL, events per year and restoration times for each option are assumptions. Replace them with utility data.
- The tower list in the risk ranking and the sensor signal are synthetic. They show the method only.
- Sources differ on details. One report gives the Kiambu line as 66 kV and another as 132 kV. The total of 5 collapses doesn't count the second Rabai–Galu collapse. The 16 December restoration time is approximate (KETRACO cited about 25 hours of work).

## Sources

- [KBC: KETRACO announces full restoration of Rabai–Galu 132 kV line](https://www.kbc.co.ke/ketraco-announces-full-restoration-of-rabai-galu-132kv-line/)
- [Business Radar: Rabai–Galu restoration on 21 December](https://businessradar.co.ke/ketraco-rabai-galu-132kv-line-restoration/)
- [Business Radar: 13 towers hit, 5 collapse](https://businessradar.co.ke/transmission-tower-vandalism-kenya/)
- [Kenyans.co.ke: CS Wandayi on enhanced security](https://kenyans.co.ke/news/130371-cs-wandayi-reveals-enhanced-security-electricity-infrastructure-amid-rise-vandalism)
- [The Star: cause of the 6 September 2024 blackout](https://www.the-star.co.ke/news/2024-09-06-why-parts-of-country-experienced-blackout-today-wandayi)

$ = US dollars.

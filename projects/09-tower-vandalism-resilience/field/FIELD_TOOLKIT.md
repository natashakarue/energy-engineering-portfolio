# Field toolkit: vandalised transmission towers

Five tools a line maintenance team can use on the next incident. These are working drafts. They sit **under** the utility's own safety rules, permit-to-work system and approved method statements, and never replace them.

---

## 1. Weakened-tower protocol (first 24 hours)

The Rabai–Galu outage in December 2026 lasted 108 hours. 83 of those hours came from a **second** tower that collapsed during reinforcement works, after it had already been found weakened. This protocol is about stopping that second collapse.

```mermaid
flowchart TD
    S["Tower found damaged"] --> Z["Set exclusion zone<br/>1.5 × tower height"]
    Z --> G{"Grade it<br/>(section 2)"}
    G -- "A: critical" --> A1["Tell control centre<br/>Can the load move?"]
    A1 --> A2["NO climbing<br/>Guys or ERS within 24 h"]
    A2 --> A3["Replace members under<br/>method statement + permit"]
    G -- "B: major" --> B1["Repair within 7 days<br/>Re-inspect every 48 h"]
    G -- "C: minor" --> C1["Next planned maintenance"]
    A3 --> N["Inspect 2 towers either side"]
    B1 --> N
    N --> L["Log, photos, police OB number"]
    style A2 fill:#fde2e2,stroke:#dc3c3d
    style B1 fill:#fde9df,stroke:#f18a59
    style C1 fill:#fef3d6,stroke:#fbb315
```

| Step | Action | Why |
|------|--------|-----|
| 1 | Set an exclusion zone of at least **1.5 × tower height** around the tower. Nobody stands under it. | A tower with missing leg or main bracing members can fail without warning. |
| 2 | Grade the damage with the checklist in section 2. Photograph every face, numbered by panel. | A clear grade decides the next step, and the photos let an engineer judge it remotely. |
| 3 | Tell the control centre: tower number, grade, and whether the line is still energised. Ask whether the load can move to another line. | If the load can move, the repair isn't racing an outage. |
| 4 | **Grade A:** no climbing. Fit temporary guy wires or an emergency restoration structure (ERS) **before** any member is replaced. | Replacing members on an unbraced tower is when a second collapse happens. |
| 5 | Inspect **at least two towers either side**, plus every tower in the same access corridor. | Vandals hit several towers at once (13 towers in under a week, December 2026). |
| 6 | Replace members only under the approved reinforcement method statement, with the line de-energised or the load transferred where the grade calls for it. | Permit-to-work, isolation and earthing come first. |
| 7 | Keep security on site until the tower is back to Grade C or better. | Damaged towers get hit again. |
| 8 | Fill in the inspection log (section 4) and file a police report. Write the OB number in the log. | Builds the incident data that the risk ranking needs. |

## 2. Patrol checklist and severity grades

Check every face of the tower, from the bottom panel up.

![Tower severity grades](../outputs/tower_grades.png)

| Component | What to look for |
|-----------|------------------|
| Leg members | Missing, cut or bent. Bolts missing at leg splices. |
| Primary bracing (lower panels) | Missing or loose members, missing bolts at gusset plates. |
| Secondary / redundant bracing | Missing members. |
| Anti-climbing device, danger and number plates | Missing or damaged. |
| Stubs and foundation | Exposed concrete, soil dug out, stubs cut. |
| Earthing | Earth conductor cut or removed. |
| Insulators and conductor | Broken discs, conductor sag or clearance changed (a sign the tower is leaning). |
| Tower lean | Sight along the line. Any visible lean counts as Grade A. |

| Grade | Condition | Response time |
|-------|-----------|---------------|
| **A (critical)** | Any leg member, any primary bracing in the bottom two panels, or a stub missing or cut. Visible lean. | Start the protocol now. Temporary guys or ERS within **24 h**. |
| **B (major)** | Primary bracing above the bottom two panels, or several secondary members missing. Earthing cut. | Repair within **7 days**. Re-inspect every 48 h until repaired. |
| **C (minor)** | Bolts, plates, anti-climb or single redundant members missing. | Next planned maintenance. |

## 3. From relay reading to patrol plan

When a line trips, the distance relay at the substation records how far along the line the fault is. Use that number to cut the patrol from the whole line down to about a dozen towers.

![Relay to patrol](../outputs/patrol_band.png)

```bash
python patrol.py --distance 9.2 --line-km 40 --span 350
# Search band: 7.2 km to 11.2 km (12 towers)
# Patrol order: T027, T028, T026, T029 ...
```

- Use `--from-end` if the relay reading comes from the far-end substation.
- Use `--schedule towers.csv` to work from the real tower schedule (tower number and chainage) instead of an average span.
- If relays at both ends give a reading, run the tool for each and patrol where the two bands overlap first.

## 4. Inspection log

Use the template in [`tower_inspection_log.csv`](tower_inspection_log.csv), one row per defect. With the same columns used every time, the logs can be merged and fed into the risk ranking in `analysis.py`, which ranks towers by distance to road, distance to settlement, past incidents within 1 km, and whether the line is radial.

## 5. Tower sensor specification (pilot)

For the top-ranked towers on **radial** lines, where there's no other way to supply the customers.

| Item | Specification |
|------|---------------|
| Sensing | 3-axis accelerometer (gives the tower's natural frequency) plus an inclinometer (gives lean). Mounted on a leg member at the first body panel. |
| Alarm logic | Natural frequency drops more than 4 standard deviations below the tower's own 30-day baseline, two readings in a row (see `analysis.py`). Lean change of 2 mrad or more. |
| What it catches | Removing bracing cuts stiffness, so the frequency drops on the day it happens. In the simulation the alarm fires on day 40, the same day the members were removed. |
| Power | 0.5 W average (12 Wh/day). **10 W panel, 45 Wh battery** for 3 days without sun (sized in `analysis.py`). |
| Communications | GSM/SMS to the control centre and the regional maintenance supervisor. LoRa where there's no GSM coverage. |
| Anti-theft | Mounted above the anti-climbing device, tamper switch, no resale value. |

## Reporting

Members of the public can report vandalism on **991** and **97771**.

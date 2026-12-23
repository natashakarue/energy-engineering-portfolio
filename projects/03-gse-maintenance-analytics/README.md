# Ground support equipment maintenance analytics

During my maintenance internship at Kenya Airways (September to December 2026) I supported preventive maintenance, breakdown response and defect recording on ground support equipment. This project shows how a maintenance log like that can be turned into decisions: which equipment fails most, how long repairs take, and where downtime comes from.

> **The data is synthetic.** `generate_data.py` produces a made-up one-year log for a fleet of 33 units. It contains no Kenya Airways data.

## Questions answered

1. Which equipment type has the lowest availability?
2. What are the MTBF (mean time between failures) and MTTR (mean time to repair) for each type?
3. Is preventive maintenance done on time?
4. Which fault categories cause most of the downtime (Pareto)?

## How to run

```bash
pip install -r requirements.txt
python generate_data.py     # creates data/work_orders.csv (662 work orders)
python kpi_analysis.py      # creates outputs/ tables and charts
```

## Results (synthetic data, seed 42)

| Equipment | Units | Failures | MTBF (h) | MTTR (h) | Availability |
|-----------|------:|---------:|---------:|---------:|-------------:|
| Air Conditioning Unit | 4 | 33 | 1,051 | 6.9 | 99.0% |
| Ground Power Unit | 6 | 57 | 913 | 5.9 | 99.0% |
| Belt Loader | 10 | 103 | 844 | 3.7 | 99.2% |
| Pushback Tug | 5 | 29 | 1,498 | 7.3 | 99.2% |
| Tow Tractor | 8 | 38 | 1,834 | 4.5 | 99.4% |

- Preventive maintenance compliance (done within 2 days of the due date): **87.6%**.
- Electrical and hydraulic faults cause **about 50%** of corrective downtime, so they are the first place to look for improvement.

![Fault Pareto](outputs/fault_pareto.png)
![Monthly work orders](outputs/monthly_work_orders.png)

## What I'd recommend to a maintenance team

- Belt loaders fail most often but are quick to fix. Look for a repeat fault, such as a common electrical part.
- Pushback tugs fail less often but take longest to repair. Check spare parts stock and how long parts take to arrive.
- Raise PM compliance above 95% and track whether corrective failures fall afterwards.

## Notes on method

- Availability is calculated on calendar hours (24/7). A real operation would use scheduled operating hours.
- MTBF = (fleet hours − downtime) ÷ number of failures. MTTR = corrective repair hours ÷ number of failures.

## Next step

Rebuild the same KPIs as a **Power BI dashboard** (`powerbi/gse_dashboard.pbix`) using `data/work_orders.csv`, and add a screenshot here.

# Load flow and short-circuit study on a test network

**Status: planned.** Uses my Power Systems I and II and Power System Protection coursework (all grade A) and my substation attachment.

## Scope

1. Load the IEEE 14-bus test network in Python using `pandapower`.
2. Run a load flow. Report bus voltages, line loading and losses, and mark any bus outside 0.95 to 1.05 per unit.
3. Add a solar plant at one bus and show how voltages and losses change.
4. Run a short-circuit study (IEC 60909). Compare fault levels with typical breaker ratings.
5. Write a one-page summary of the findings.

## How to run (once built)

```bash
pip install pandapower matplotlib
python load_flow.py
python short_circuit.py
```

## Why it matters

Utilities, transmission companies and consultants run load flow and fault studies every day, mostly in ETAP, DIgSILENT PowerFactory or PSS/E. Doing the same study in open-source Python shows I understand the method without needing a paid licence.

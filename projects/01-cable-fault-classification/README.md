# Fault detection and classification in underground transmission cables

Final-year project, BSc Electrical and Electronic Engineering, Dedan Kimathi University of Technology (October 2025 to April 2026). Team of three.

## Problem

Faults in underground cables are hard to find and slow to repair. You can't see the cable, so the fault type and location have to be worked out from electrical signals. A fast, automatic classifier cuts down outage time and the time spent searching for the fault.

## What we did

1. Built a model of an underground transmission cable in MATLAB and Simulink.
2. Simulated 11 fault types (for example single line-to-ground, line-to-line, double line-to-ground and three-phase faults).
3. Extracted features from the simulated voltage and current signals.
4. Trained a machine-learning classifier on those features.

## Results

- Average classification accuracy of **99.35%** on the model results.
- In the final prediction check (January 2026 presentation), **9 of 11** fault types were identified correctly.

## What I would improve

- Add measurement noise and varied fault resistance, so the model is tested on less ideal signals.
- Add fault **location** (distance along the cable) as well as fault type.
- Test on a longer cable and on different network configurations.

## Files

```
matlab/    Simulink model (.slx) and MATLAB scripts (.m)
data/      sample of the extracted feature table (CSV)
results/   confusion matrix, accuracy plots, final presentation (PDF)
```

> **To do before publishing:** add the model and scripts, check that the team agrees to publishing the work, and name the other two team members here.

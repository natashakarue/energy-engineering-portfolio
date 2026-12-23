# Fault detection and classification in underground transmission cables

Final-year project, BSc Electrical and Electronic Engineering, Dedan Kimathi University of Technology (report submitted February 2026). Team of three.

**Tools:** MATLAB, Simulink (Simscape Electrical), signal processing (FFT), machine learning (Random Forest).

## Problem

A fault on an underground cable can't be seen. Crews have to work out what kind of fault it is and where it is from the electrical signals, and on a buried 132 kV circuit every hour spent searching is an hour of lost supply. Impedance-based relays also struggle on cables because of the high cable capacitance and sheath effects.

We wanted a method that tells the operator two things within one measurement window: **which phases are faulted** and **which section of the cable the fault is in**.

## Approach

```mermaid
flowchart LR
    A["132 kV, 27 km cable model<br/>3 sections of 9 km"] --> B["Voltage and current<br/>at each section"]
    B --> C["Filter and window,<br/>then FFT"]
    C --> D["Harmonic features<br/>3rd, 5th, 7th + THD"]
    D --> E["Random Forest<br/>fault type (11 classes)"]
    D --> F["Random Forest<br/>fault section (3 classes)"]
    style A fill:#cce3fd,stroke:#257de0,color:#191919
    style E fill:#257de0,stroke:#1757ac,color:#ffffff
    style F fill:#257de0,stroke:#1757ac,color:#ffffff
```

1. Modelled a 132 kV underground XLPE cable link in Simulink: generation step-up, a 27 km cable split into three 9 km sections, step-down and load.
2. Simulated all 11 shunt fault types (single line-to-ground, line-to-line, double line-to-ground, three-phase and three-phase-to-ground) on every section, across a range of fault conditions.
3. Turned each voltage and current waveform into a small set of harmonic features. The key idea: a healthy cable carries a clean 50 Hz wave, while a fault distorts it, and the pattern of distortion differs by fault type and distance.
4. Trained two Random Forest classifiers, one for fault type and one for fault section, and tested them on data held back from training.
5. Ran the trained models live inside the Simulink model to check they work on new faults, not just on the test table.

## Key design decisions

- **Cable:** 800 mm² single-core XLPE with a metallic sheath, a typical choice for 132 kV urban circuits.
- **Measurement chain:** 20 kHz sampling, an anti-aliasing low-pass filter, a 1024-sample Hamming-windowed FFT. That gives clean harmonic bins at 150, 250 and 350 Hz within a few cycles of the fault.
- **Why harmonics instead of impedance:** cable capacitance and sheath currents skew impedance-based distance estimates. Harmonic content is less affected and needs voltage and current only at the section ends.
- **Why Random Forest:** fast to train, handles over 100 correlated inputs, gives feature importance, and runs quickly enough for a relay-style decision. Accuracy levelled off at about 30 trees, which keeps the model small.
- **Two models instead of one:** separating fault type from fault section kept each problem small and made errors easier to diagnose.
- **Validation:** a 70/30 train-test split with normalised features, plus a separate live run inside Simulink.

## Results

**Healthy vs faulted is easy to see.** Total harmonic distortion stayed below about 17% on a healthy cable and rose above 70% for severe faults.

**Fault type: 99.35% accuracy on the test set.** Every class scored above 97%. The two weakest were the ground faults involving several phases (ABCG and ABG).

![Per-class accuracy of the fault type model](results/per_class_accuracy.png)

**Fault section: 99.97% accuracy.** Only 4 of 11,592 test cases were wrong, and each one was placed in the section next door, never two sections away.

![Confusion matrix of the fault section model](results/location_matrix.png)

**Live check: 7 of 11 fault types and 9 of 11 sections correct.** When one fault of each type was run through the live Simulink model, most line-to-line faults (AB, BC, AC) were read as AG. This gap between the test-set score and the live check was the most useful finding of the project: the model had learned the training conditions very well but was not yet robust to a new operating point.

![Live Simulink check, one fault of each type](results/live_check.png)

## What this means in the field

- Harmonic signatures are a cheap, fast way to flag a cable fault and narrow the search to one 9 km section, which saves crew time on long buried circuits.
- A high test-set score is not the same as a field-ready relay. Any model like this needs testing at operating points it has not seen before it goes near a protection scheme.

## What I would do next

- Train on more varied conditions (load levels, fault resistance, measurement noise) to close the gap between test-set and live results.
- Add zero-sequence and phase-angle features so line-to-line faults are not confused with ground faults.
- Hardware-in-the-loop testing, then a trial alongside an existing relay with SCADA alarms.
- Finer location: distance in km rather than section.

## Files

```
results/    per-class accuracy, section confusion matrix, live check
```

The full report, Simulink model and MATLAB code are kept private. Happy to walk through them in an interview.

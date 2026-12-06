# Step 1 walkthrough: are the data fit for the question?

This page explains what step 1 (called "Stage 0" in the brief) checked, why each check matters, and what came out.
The numbers are copied from the tables in `reports/`. The short version is in
[`reports/stage0_report.md`](../reports/stage0_report.md).

## 1. What the project measures

![ECG and EEG with the EEG window that follows each heartbeat](../reports/figures/stage0_overview.png)

*How to read it.* Top: the electrical signal of the heart (ECG). Each orange circle is an R-peak, the sharp spike
of one heartbeat. Bottom: the electrical signal of the brain at one scalp electrode (EEG). The shaded blocks are
the 600 ms after each heartbeat. Both traces are filtered (0.5–40 Hz) so that they are readable.

The **heartbeat-evoked potential (HEP)** is what remains when hundreds of those shaded blocks are averaged.
Activity that is unrelated to the heartbeat averages out; activity that follows each heartbeat stays.

**Why it matters.** The HEP is used as a brain measure of how the heart's signals are processed, in healthy people
and in clinical groups. Any relation between the HEP and a trait or a diagnosis can only be as strong as the
measure is reliable: if the HEP of one person changes a lot between two halves of a recording, or
between two days, it cannot tell people apart. The single-beat EEG in the figure swings by about ±10 µV, and the
HEP is a small difference inside that. So the question of this project is how stable that small average is.

**Why a data check comes first.** Everything later depends on two things being true: the heart and brain
recordings share one clock, and each heartbeat is found at the right moment. If either fails, the average is
blurred or shifted and every reliability number after it is wrong.

## 2. Check: do the heart and brain recordings share one clock?

![Separate ECG file against the EKG channel inside the EEG file](../reports/figures/stage0_dataset_b_alignment.png)

*How to read it.* Top: two seconds of ECG from the separate ECG file (orange) and from the channel stored inside
the EEG file (black). Bottom: how well the two match when one is shifted in time. A single peak at 0 ms means no
shift.

**Why it matters.** In dataset B the ECG is shared as a separate file. If it started even 50 ms before or after
the EEG, every heartbeat would be placed 50 ms off in the brain signal.

**Result.** The two match at a shift of 0 samples in all three sessions checked (correlation 1.0000). The EEG
files already contain the ECG on the same clock. In dataset A, the EEG and ECG files have the same number of
samples and the same event markers in all five participants.

## 3. Check: are the heartbeats found?

![Ten seconds of ECG per recording with the detector's marks](../reports/figures/stage0_ecg_traces.png)

*How to read it.* One row per recording. Orange circles: where the library detector (NeuroKit2) marked a
heartbeat. Blue triangles: where the fastest deflection of the ECG is (the QRS complex).

**Why it matters.** The heartbeat marks are the "time zero" of every EEG window. The usual quality check is the
time between successive marks: intervals shorter than 400 ms or longer than 1500 ms are implausible for a person
at rest and point to missed or extra beats.

**Result, dataset A.** 243–373 heartbeats per participant. 4 of 5 participants have no implausible
intervals. sub-038 has 3.7%, below the 5% limit, but its ECG carries strong 50 Hz noise and the detector found
243 beats where the pulse sensor shows 252.

**Result, dataset B.** The intervals look fine. The marks are not: see check 5.

## 4. Check: does the EEG "see" the heart at time zero?

![Heartbeat-locked EEG averages against random-time averages](../reports/figures/stage0_cfa.png)

*How to read it.* Each panel is one recording. Blue lines: the EEG averaged around the heartbeats, one line per
electrode. Grey band: the same average taken around random moments. A spike at 0 ms that leaves the grey band is
the electrical field of the heart itself reaching the scalp, the cardiac field artifact (CFA).

**Why it matters, twice.** Here the CFA is useful: it can only appear at 0 ms if EEG and ECG are correctly
time-locked. Later it is a problem: it overlaps the HEP and is not brain activity, so the pipelines in step 3
differ in how they remove it.

**Result.** The rule was fixed before the first run: the spike must be larger than every one of 200 random-time
averages. Dataset A: 3 of 5 pass on the EEG as recorded (ratios 0.53–2.77). sub-090 passes once slow drift is
filtered out; sub-038 does not pass either way. Dataset B: all three sessions pass (ratios 3.06–3.34).

**Comment.** The written go criterion for dataset A ("visible CFA in all five") is therefore not met. The filtered
variant was added after seeing the first results and is labelled as supplementary. Whether to accept dataset A
anyway is an open decision in [`docs/decisions.md`](decisions.md).

## 5. The main finding: plausible intervals, wrong wave

![Detector marks in two sessions and both checks across 60 sessions](../reports/figures/stage0_detector_qc.png)

*How to read it.* Top row: the average heartbeat in two sessions of dataset B, with 0 ms set to the QRS complex.
Below each: a count of where the detector put its marks. In session 21 all marks sit at the QRS complex. In
session 09 most sit on an earlier, smaller wave about 130 ms before it. Bottom rows: both quality checks for all
60 sessions. Orange points fail the position check.

**Result.** In 16 of 60 sessions (sessions 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 28, 51), between 5.5% and 99.5% of the marks are over 30 ms away
from the QRS complex (the pass rule allows up to 5%). In 12 of them the typical mark is 120–134 ms early. The interval check fails in 0 of 60 sessions
(largest share of implausible intervals: 3.3%).

**Why it matters.** A detector that marks the wrong wave of every beat still produces a regular series, so the
standard check cannot see the error. For the HEP the consequence is direct: the early time window planned in the
brief is 100–250 ms after the heartbeat, and a 130 ms error is as large as the distance to that window. In
sessions where only some beats are misplaced, the average mixes two alignments.

**A likely cause.** The QRS complex is about four times smaller in sessions 1–14 (about 457 µV) than later
(about 1832 µV), which points to a different ECG electrode placement in the early sessions. The dataset
documentation read so far does not say.

**Limit of this check.** The position of the QRS complex is itself an estimate (the steepest slope of the
filtered ECG). It was inspected by eye in sessions 01, 05, 09 and 21 only, and may be unreliable where the QRS is
very small (sessions 5 and 51).

**What follows.** R-peak detection has to be validated per session by position, not by intervals alone. The
project's own detector (step 2) has these 16 sessions as a test case.

## 6. Has this been done already?

Details and search terms are in [`docs/prior_art.md`](prior_art.md). In short:

- One study measured the HEP in the same 17 people in three sessions and reports very poor reliability over time
  (Verdonk et al. 2021).
- Two reviews from 2026 document that HEP methods differ widely between studies.
- No study was found that reports split-half reliability, a beats-needed curve, or reliability across pipelines.

The search read titles and abstracts, not full texts.

## 7. Where step 1 leaves the project

| Question | Answer |
| --- | --- |
| Dataset A usable? | Yes on timing and intervals. Two of five participants fail the planned CFA check; one of them passes once slow drift is filtered out, one fails either way. The written criterion is not met. |
| Dataset B usable? | Yes on alignment. Heartbeat detection must be validated per session. |
| Already published? | Not found. |

Six decisions are open before step 2 can start; they are listed in [`docs/decisions.md`](decisions.md).

**Not checked in step 1:** the EEG of dataset B beyond sessions 01, 05 and 09; dataset A beyond 5 of its 65
usable participants; the full texts of the prior-art papers.

## Terms

| Term | Meaning |
| --- | --- |
| ECG | Electrical recording of the heart. |
| R-peak, QRS complex | The sharp spike of each heartbeat in the ECG, produced when the ventricles are activated. |
| EEG | Electrical recording of the brain from the scalp. |
| HEP | Heartbeat-evoked potential: the EEG averaged over the time after each heartbeat. |
| CFA | Cardiac field artifact: the heart's own electrical field picked up by the EEG electrodes. |
| Inter-beat interval | Time between two successive heartbeats. |
| PPG | Pulse sensor on the finger; used here as an independent count of heartbeats. |
| Random-time (surrogate) average | The same averaging done around random moments, to show what chance alone produces. |

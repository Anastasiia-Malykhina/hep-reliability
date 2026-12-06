# Stage 0 report: are the two datasets usable?

Date: 2026-11-26. Produced by `scripts/00_download.py` and `scripts/00_check_data.py`. Numbers below are copied from
`reports/stage0_dataset_a.csv`, `reports/stage0_dataset_b.csv` and `reports/stage0_dataset_b_all_ecg.csv`.

## Verdict

| Dataset | Criterion in the brief | Result |
| --- | --- | --- |
| A (ds003838, 5 participants) | under 5% implausible intervals in all five | **Met.** 0% in four participants, 3.7% in sub-038. |
| A | visible cardiac field artifact (CFA) at 0 ms in all five | **Not met as written.** Clear in sub-032, sub-034 and sub-047. Present in sub-090 but hidden by slow drift until the EEG is filtered. Not clearly present in sub-038. |
| B (Liu et al. 2024, sessions 01, 05, 09) | ECG and EEG align in all three sessions | **Met.** Lag 0 samples, correlation 1.0000, CFA at the QRS complex in all three. |
| Prior art | exact analysis already published | **Not found** in the searches run (limits in `docs/prior_art.md`). |

Recommendation: go for both datasets, with two conditions that are yours to accept or reject (section "Recommendation").

## Dataset A (OpenNeuro ds003838 v1.0.6, rest, eyes closed)

The EEG file and the ECG file of every participant have the same number of samples and the same event markers, so they
were merged sample for sample. The R-wave points downward in all five recordings.

R-peaks (NeuroKit2 default detector) and pulse cross-check:

| Participant | Rest (s) | Beats | Mean HR (bpm) | Shortest interval (ms) | Longest interval (ms) | Intervals outside 400–1500 ms | PPG pulses | R–R intervals with exactly one pulse | Marked peaks at the QRS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sub-032 | 227 | 306 | 80.9 | 592 | 1001 | 0.0% | 306 | 100.0% | 100.0% |
| sub-034 | 212 | 268 | 75.7 | 643 | 975 | 0.0% | 268 | 100.0% | 100.0% |
| sub-038 | 221 | 243 | 66.4 | 346 | 3947 | 3.7% | 252 | 86.0% | 94.7% |
| sub-047 | 318 | 373 | 70.5 | 769 | 942 | 0.0% | 373 | 100.0% | 100.0% |
| sub-090 | 245 | 278 | 68.1 | 677 | 1066 | 0.0% | 278 | 100.0% | 100.0% |

Heartbeat-locked average of the EEG, compared with averages locked to the same number of random times:

| Participant | Beats averaged | Latency of largest deflection (ms) | Size at 0 ms (µV) | Largest of 200 random-time averages (µV) | Ratio | Passes, EEG as recorded | Ratio after 0.5–40 Hz filter | Passes after filter |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sub-032 | 305 | 3 | 5.70 | 2.17 | 2.63 | yes | 3.57 | yes |
| sub-034 | 267 | 5 | 2.29 | 1.71 | 1.34 | yes | 1.57 | yes |
| sub-038 | 243 | 6 | 1.76 | 2.28 | 0.77 | no | 0.89 | no |
| sub-047 | 373 | 7 | 2.34 | 0.85 | 2.77 | yes | 2.63 | yes |
| sub-090 | 278 | 0 | 2.31 | 4.35 | 0.53 | no | 1.28 | yes |

"Size" is the spread across the 63 channels (global field power) of the averaged EEG, at its maximum within ±50 ms of
the R-peak. "Passes" means it is larger than every one of 200 random-time averages. That rule was fixed before the first
run. The 0.5–40 Hz column was added after seeing the first results and is a supplementary check only.

## Dataset B (Liu et al. 2024, figshare 10.6084/m9.figshare.24877770, CC BY 4.0, rest, eyes open)

The EEG file of each session already contains an `EKG` channel recorded on the same clock. The separate file in
`ECG/ECG_rawData` is the same signal: it matches the embedded channel at a lag of 0 samples and is 499 samples longer
at the end.

| Session | Samples, EEG file | Samples, ECG file | Lag (samples) | Correlation at lag 0 | Largest difference (µV) | Beats | Mean HR (bpm) | Intervals outside 400–1500 ms | Marked peaks at the QRS |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 180001 | 180500 | 0 | 1.0000 | 0.011 | 386 | 64.3 | 0.0% | 30.6% |
| 05 | 180001 | 180500 | 0 | 1.0000 | 0.006 | 354 | 59.1 | 0.0% | 4.5% |
| 09 | 180001 | 180500 | 0 | 1.0000 | 0.007 | 364 | 60.7 | 0.0% | 37.1% |

| Session | Beats averaged | Latency of largest deflection (ms) | Size at 0 ms (µV) | Largest of 200 random-time averages (µV) | Ratio | Passes | 50 Hz power vs neighbours | EEG and ECG aligned |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | 385 | 6 | 4.40 | 1.37 | 3.20 | yes | 159.9 | yes |
| 05 | 353 | 16 | 4.11 | 1.35 | 3.06 | yes | 3.3 | yes |
| 09 | 363 | 4 | 4.48 | 1.34 | 3.34 | yes | 2.0 | yes |

The CFA check for dataset B is locked to the QRS complex (the steepest slope of the ECG), not to the peak that the
library detector marked. The reason is surprise 1 below.

## Plots

- `reports/figures/stage0_ecg_traces.png`: 10 s of ECG per recording with the detector's marks.
- `reports/figures/stage0_cfa.png`: heartbeat-locked EEG averages against random-time averages.
- `reports/figures/stage0_dataset_b_alignment.png`: separate ECG file against the embedded EKG channel.

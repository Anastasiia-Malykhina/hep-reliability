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

## Surprises

1. **Dataset B: the default detector marks the wrong wave in 16 of 60 sessions** (sessions 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 28, 51). In those
   sessions between 5% and 99% of the marks are more than 30 ms away from the QRS complex. In 12 of
   them the typical mark sits on an earlier, smaller wave 120–134 ms before it. The QRS position used as the
   reference here is the steepest slope of the ECG; it was checked by eye in sessions 01, 05 and 09 only, and it may
   itself be unreliable where the QRS is very small (sessions 5 and 51). The inter-beat intervals still look normal
   (at most 3.3% outside 400–1500 ms in any session), so the interval check in the brief does not catch this.
   A heartbeat-evoked potential locked to these marks would mix two time alignments about 130 ms apart.
2. **Dataset B: the ECG looks different in sessions 1–14.** The QRS complex is about 457 µV peak to peak there
   (range 87–686) and about 1832 µV from session 15 on. The likely cause is a change in ECG
   electrode placement; the dataset documentation I read does not say. Sessions 28 and 51 are also small.
3. **Dataset B: the three sessions checked are 01, 05 and 09**, all from the early block. They were chosen because the
   archive stores them together, which kept the download to 864 MB of 3997 MB. ECG was checked in all 60 sessions; EEG
   only in these three.
4. **Dataset B has no TP9/TP10 electrodes** (it has FT9/FT10 and PO9/PO10). The linked-mastoid branch of the pipeline
   grid cannot be run on it as specified.
5. **Dataset B is already high-pass filtered.** Power below 0.1 Hz is strongly reduced compared with dataset A, so a
   0.1 Hz high-pass branch would change little there. Power between 0.1 and 0.5 Hz is still present, so the 0.5 Hz and
   1 Hz branches would still act on it. Session 01 also carries strong 50 Hz line noise (160 times the
   neighbouring frequencies).
6. **Dataset B session dates are not in the files.** All 60 ECG headers carry the same date (2023-11-15) and times
   within two minutes of each other. The spacing of the 60 sessions has to come from the paper.
7. **Dataset A, sub-038: noisy ECG.** The ECG carries strong 50 Hz noise. The detector found 243 beats where the
   pulse sensor shows 252, which suggests that the intervals outside 400–1500 ms are missed or misplaced beats and not real pauses. The CFA is weak:
   4% of random-time averages were as large or larger.
8. **Dataset A: CFA size varies about threefold between people** (1.8–5.7 µV), and rest recordings give
   243–373 beats per person. A split-half analysis therefore works with about 120–185 beats per half.

## Recommendation

**Dataset A: go, if you accept a departure from the written criterion.** The CFA check was there to show that EEG and
ECG are time-locked. The files have identical sample counts and event markers in all five participants, and the CFA is
clear in three. Two participants fail the check as planned: sub-090 passes only after filtering (a supplementary check
added after the first run), and sub-038 fails either way. For sub-038 I cannot tell from Stage 0 whether that
is a property of this person's heart orientation or of the noisy ECG. A cheap way to settle how common this is: check
five more participants (about 300 MB).

**Dataset B: go on alignment, with one condition.** R-peak detection must be validated per session before any
heartbeat-locked analysis, because the default library detector fails silently in 16 sessions. This is one of the
four functions you are writing, and these sessions are a ready-made test for it.

**Prior art: no stop.** No study found that reports split-half reliability of the HEP, a beats-needed curve, or
reliability across preprocessing pipelines. Verdonk et al. (2021) report poor reliability across three sessions; the
ICC value of 0.25 in the brief is not in the abstract and I could not open the full text, so it is still unverified.

## Not checked in Stage 0

- EEG of dataset B sessions other than 01, 05 and 09.
- Dataset A participants other than the five listed (60 usable participants remain).
- `environment.yml` has not been used to build a fresh environment; its versions were copied from the working one.
- Full texts of the prior-art papers; the search used titles and abstracts.

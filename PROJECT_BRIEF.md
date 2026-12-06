# HEP reliability: project brief

**For Claude Science: read this whole file first. Then do Stage 0 only (section 6) and stop with the go/no-go report. Do not start Stage 1 until I say so.**

Last updated: 2026-11-26. Repo: `hep-reliability` (GitHub, private until the first figure exists).

---

## 1. Goal

**Question.** Is the heartbeat-evoked potential (HEP) stable enough to use as a neural marker of interoception?

Three sub-questions:

- **Q1, pipelines.** How much does HEP *reliability* change across defensible preprocessing choices?
- **Q2, heartbeats.** How internally consistent is the HEP within one recording, and how many heartbeats are needed for an acceptable estimate?
- **Q3, days.** How much does one person's HEP move from day to day, compared with the measurement noise inside a session?

**Deliverables.**

- A reproducible Python pipeline: raw EEG + ECG in, HEP and reliability metrics out.
- Four figures (section 11).
- A README that states the findings plainly, including null or fragile ones.
- Secondary: the public repo should work as a portfolio piece (clean structure, one-command reproduction of figures).

---

## 2. How I want to work

About me:

- Undergraduate researcher. Comfortable in Python and R.
- First project with git and GitHub.
- Treat MNE-Python and EEG preprocessing as new to me unless I say otherwise.

Working agreements:

- **I write the core pieces myself.** For the four core functions (R-peak detection, HEP epoching, split-half reliability, the pipeline grid): explain the idea, let me write the first version, then review and test it.
- **You write the plumbing.** Downloads, file I/O, plotting helpers, tests, environment files.
- **Explain each preprocessing choice** in two or three lines, with the reference that supports it.
- **Decisions before results.** Time windows, electrode groups and exclusion rules go into `docs/decisions.md` *before* any reliability number is computed. Changes after that are logged with a reason.
- **No tuning toward a nicer-looking HEP.** If the result is "fragile", that is the result.
- **Git.** I commit and push from GitHub Desktop. Do not push. At the end of each step, list the changed files and suggest a one-line commit message.
- **Data never goes into git.** `data/` and `derivatives/` are gitignored. Confirm this before the first download.
- **Never download a whole dataset.** Download selectively (section 4).
- **Log.** Append a dated entry to `docs/log.md` after every stage: what ran, what was found, what is open.
- **Reproducibility.** Fixed random seeds, parameters in one config file, every script runnable from a clean checkout.

---

## 3. Background in brief

- The HEP is the EEG average time-locked to the ECG R-peak. It is the most used neural readout of cardiac interoception.
- It is small, and it overlaps in time with the cardiac field artifact (CFA) and the T-wave.
- Methods are inconsistent across the field, and key details often go unreported (Steinfath et al. 2026, 132 studies; the number of heartbeats averaged is missing in about half of them).
- A methods review already ran a sensitivity analysis of HEP *amplitude* to window, electrodes, filters, ICA and ASR (SCAN 2026, preprint 2024). **So pipeline sensitivity of amplitude is not new.**
- Test–retest reliability is not untouched either. One study reported very poor across-session reliability of mean HEP amplitude (ICC = 0.25, 95% CI 0.01–0.53; 17 participants, three sessions; Verdonk et al. 2021, verify details).
- **Where this project can add something:** reliability as the outcome of a pipeline grid, an explicit beats-needed curve, and dense within-person sampling (60 sessions).
- Before claiming novelty, run the prior-art check in Stage 0.

---

## 4. Datasets

Legend: ✔ = read from the dataset's own metadata on 2026-11-26. ? = not yet verified. No signal file has been opened yet.

### 4.1 Dataset A: OpenNeuro ds003838 (between-person, Q1 and Q2)

Pavlov et al. 2022, *Scientific Data*. <https://openneuro.org/datasets/ds003838> (v1.0.6).

- ✔ License: CC0.
- ✔ 86 participants in total, ages 18–44, 74 female and 12 male.
- ✔ **Only 65 have both EEG and ECG.** No EEG for sub-013 to sub-031, sub-037, sub-066. No ECG for sub-017, sub-037, sub-066. `participants.tsv` has `EEG_excluded` and `ECG_excluded` columns.
- ✔ EEG: Brain Products actiCHamp, 63 recorded channels, 1000 Hz, online reference **FCz**, ground Fpz, no online filters.
- ✔ ECG: one channel, in a **separate file** from the EEG. `sub-XXX/ecg/*_ecg.set` holds two channels, `PPG` and `ECG`. EEG is in `sub-XXX/eeg/*_eeg.set`.
- ✔ ECG lead (from the data paper): active electrode on the right wrist, reference on the left wrist. Recorded through the auxiliary inputs of the same amplifier.
- ✔ EEG and ECG files report identical duration, sampling rate and event files for all 65 participants (rest and task). Sample-level alignment still needs checking on the signals.
- ✔ Files are EEGLAB `.set` with the data embedded (no `.fdt`).
- ✔ Two recordings per participant:
  - `task-rest`: eyes closed, median 248 s (range 186–318 s). At the reported mean heart rate of about 79 bpm this is roughly **250–400 heartbeats per person**.
  - `task-memory`: auditory digit span, median 7,420 s (about 2 hours, max about 3 hours), roughly 10,000 heartbeats. 162 trials, digits every 2 s.
- ✔ Sizes for the 65 usable participants:

| Subset | EEG | ECG | Total |
| --- | --- | --- | --- |
| Rest | 3.4 GB | 0.6 GB | **4.0 GB** |
| Task | 104.2 GB | 4.1 GB | 108.3 GB |
| Whole dataset (all modalities) | | | 272 GB |

- ✔ Every rest file starts with a `boundary` event, which usually means the start of the recording was trimmed. Check that EEG and ECG were trimmed identically.
- ? ECG signal quality, R-peak polarity and amplitude with the wrist lead.

Download selectively, for example with `openneuro-py` and `--include` patterns, or from the public S3 bucket `s3://openneuro.org/ds003838/`. **Start with rest only (4 GB).**

### 4.2 Dataset B: single-person, 60 sessions (within-person, Q3)

Liu et al. 2024, *Scientific Data*. Data on figshare: <https://doi.org/10.6084/m9.figshare.24877770> (3.7 GB).

- One healthy 39-year-old man, 60 simultaneous EEG + ECG sessions over about three months.
- Each session: 6 minutes eyes open, fixation. Roughly 350–450 heartbeats per session.
- EEG: 32-electrode Easycap, NeurOne amplifier, reference FCz, ground AFz. Acquired at 20 kHz, shared at 500 Hz.
- **The shared EEG is already processed.** Two versions: `EEG_Filtered_Data` (0.5–70 Hz, continuous) and `EEG_Cleaned_data` (2–30 Hz, average reference, bad epochs removed, manual ICA).
- ECG: two skin electrodes on the same system. Raw ECG sits in a separate folder, `ECG/ECG_rawData`.
- ? Whether `ECG_rawData` can be aligned sample-for-sample with `EEG_Filtered_Data`. **This decides whether dataset B is usable at all.** The cleaned version is not suitable for HEP (bad epochs were removed, so it is no longer continuous, and the manual ICA may have removed cardiac components).
- ? ECG sampling rate, lead placement, file format.
- ? Dataset license (check the figshare page).
- ? Time of day of sessions.

### 4.3 Checked and ruled out

- OpenNeuro ds004148 (60 people, three sessions, test–retest EEG): **no ECG channel** in its metadata. Not usable.
- A multi-person, multi-session open dataset with EEG *and* ECG would be the ideal design for Q3. Finding one is an open to-do (Stage 0).

---

## 5. Known problems to design around

1. **Few beats at rest.** About 300 per person in dataset A means at most about 150 per half for split-half. The beats-needed curve cannot go past that with rest data alone.
2. **Task data has overlapping evoked activity.** Digits arrive every 2 s, so heartbeat-locked and sound-locked responses mix. Options: use only stimulus-free stretches (count how many beats that leaves), or show that task-based estimates match rest at matched beat counts. Do not pool rest and task silently.
3. **Task files are large.** About 1.6 GB each on disk and about 4 GB in memory as float64. Process one participant at a time: detect R-peaks at 1000 Hz, epoch, save epochs to `derivatives/`, delete the raw file.
4. **FCz is the online reference in both datasets.** The HEP is fronto-central. Re-reference and restore FCz as a channel before picking electrode groups.
5. **Dataset B is one person.** An ICC is undefined with N = 1. What can be estimated: session-to-session SD of HEP amplitude, within-session standard error, waveform and topography similarity between sessions, drift over three months. All descriptive.
6. **Datasets A and B are not directly comparable.** Different amplifiers, 63 vs 32 channels, eyes closed vs eyes open. Any A-versus-B comparison is rough context, not a result.
7. **Dataset B is pre-filtered at 0.5 Hz.** High-pass choices below 0.5 Hz cannot be tested there.
8. **Circularity.** Do not choose windows or electrodes from the same data used to estimate reliability. Take them from the literature (section 8).
9. **CFA.** Any heartbeat-locked scalp signal can be artifact. Every HEP figure needs a surrogate control (section 8).

---

## 6. Stage 0: data check and go/no-go

**Stop after this stage and report.**

Setup:

1. Add `data/`, `derivatives/`, `*.set`, `*.fdt`, `*.edf` to `.gitignore`. Confirm with `git status`.
2. Create the environment (section 10) and the folder layout.

Dataset A (download rest EEG + ECG for sub-032 and four more participants, about 300 MB):

3. Load EEG and ECG `.set` files with MNE, confirm equal sample counts, merge into one `Raw`.
4. Plot 10 s of ECG per participant. Run a library R-peak detector (NeuroKit2). Report beat count, mean heart rate, and the share of inter-beat intervals outside 400–1500 ms.
5. Cross-check beat counts against the PPG channel.
6. Average the EEG around R-peaks with no cleaning. A clear cardiac field artifact at 0 ms confirms time-locking.

Dataset B (download three sessions):

7. Find out how EEG and ECG files correspond: durations, sampling rates, any shared marker.
8. Repeat steps 4 and 6.
9. Record the license from the figshare page.

Prior art (30–45 minutes):

10. Search for HEP reliability or psychometric studies from 2021 onward (test–retest, split-half, internal consistency, number of heartbeats). Add what you find to `docs/prior_art.md`.
11. Look for an open multi-person, multi-session EEG + ECG dataset.

**Go/no-go criteria.**

- Dataset A is a go if all five test participants give clean R-peaks (under 5% implausible intervals) and a visible CFA at 0 ms.
- Dataset B is a go if ECG and EEG align in all three test sessions. If not, drop Q3 or replace the dataset. Say so plainly.
- If the prior-art check finds this exact analysis already published, stop and tell me before anything else.

Report format: one table per dataset, the three plots, a short list of surprises, and a recommendation.

---

## 7. Plan after Stage 0

Weeks are stages, not deadlines. If time runs short, cut in this order: model component, then the task-data extension, then dataset B.

**Week 1.** Stage 0 and repo setup.

**Week 2. Core pipeline on all 65 rest recordings.**

- R-peak detection: I write a simple detector (band-pass, derivative, squaring, moving window, adaptive threshold). Benchmark it against NeuroKit2 and report agreement.
- Default preprocessing pipeline (section 8, defaults in bold).
- HEP epochs, grand average, scalp maps.
- Surrogate control.
- Write `docs/decisions.md` now. Lock windows and electrode groups.
- Output: Figure 1.

**Week 3. Reliability and pipeline grid.**

- Split-half reliability and standardized measurement error per window (section 9).
- Beats-needed curve from rest data.
- Optional extension with task data for a subset of about 20 participants, if Stage 0 and problem 2 allow.
- Run the pipeline grid. Outcome per pipeline: reliability, not just amplitude.
- Output: Figures 2 and 3.

**Week 4. Across-day stability, model component, write-up.**

- Dataset B analysis if it passed Stage 0. Output: Figure 4.
- One model component from section 9.4.
- README with findings and limits. Make the repo public.

---

## 8. Analysis specification

**Epoching.** −200 to +600 ms around the R-peak. Detect R-peaks at the native sampling rate, then downsample EEG to 250 Hz.

**A priori windows and electrode groups.** Take them from Gautier, Latinus & Briend (2025):

- Early component: 100–250 ms, fronto-central, negative.
- Late component: 250–500 ms, more posterior, positive.
- Read the exact electrodes from the paper and write them into `docs/decisions.md`.

**Pipeline grid (Q1).** Five choices, 48 pipelines. Defaults in bold. Check each level against the recommendations in Steinfath et al. (2026) before running, and adjust if a level is indefensible.

| Choice | Levels |
| --- | --- |
| High-pass filter | 0.1 Hz, **0.5 Hz**, 1 Hz |
| Reference | **average**, linked mastoids (TP9/TP10) |
| CFA handling | none, **ICA removal of ECG-correlated components** |
| Baseline correction | **none**, pre-R baseline (−150 to −50 ms) |
| Short-interval exclusion | off, **on** (drop beats whose next R-peak falls inside the epoch) |

Fixed across pipelines: low-pass 30 Hz, 50 Hz line-noise handling, amplitude-based epoch rejection threshold (set once in `docs/decisions.md`).

**Surrogate control.** Recompute every HEP with R-peak times shifted or shuffled within the recording. A real heartbeat-locked signal should disappear. Reference: the pseudotrial and surrogate procedures paper (*Imaging Neuroscience*, 2025).

---

## 9. Reliability methods

### 9.1 Internal consistency (Q2)

- Unit: mean amplitude in each a priori window and electrode group, per participant.
- Permutation split-half: split each participant's beats at random into two halves, correlate half-means across participants, apply Spearman–Brown. Repeat at least 1,000 times and report the distribution.
- Also report the **standardized measurement error (SME)** per participant by bootstrapping beats (Luck et al. 2021). SME does not depend on between-person variance, so it works for dataset B too.

### 9.2 Beats-needed curve (Q2)

- Subsample k beats per half, for k from 10 up to the maximum the data allow.
- Plot corrected reliability against k, with a band from the permutations.
- Report the k at which reliability first reaches 0.7 and 0.8, or state that it never does.

### 9.3 Across-day stability (Q3, dataset B)

- One HEP per session, same windows.
- Session-to-session SD of amplitude versus within-session SME. The ratio says how much of the day-to-day movement is measurement noise.
- Waveform and topography correlation between all session pairs, as a function of days apart.
- Trend over the three months.
- Relation between a session's HEP amplitude and its mean heart rate and heart-rate variability.

### 9.4 Model component (pick one)

The two-component account in Gautier et al. (2025) is a descriptive result (two spatiotemporal clusters). It is not a computational model. Options that involve building one:

- **A. Simulation with ground truth.** Add a known heartbeat-locked waveform to EEG with surrogate R-peak timing, plus a synthetic CFA. Run it through the pipeline. Check how well amplitude and reliability are recovered at each beat count. This validates sections 9.1 and 9.2.
- **B. Replication of the two components.** Confirmatory cluster tests in dataset A rest for the early and late components, then reliability per component.
- **C. Cardiac prediction-error model (stretch).** A 2026 preprint fits a Kalman filter to beat-to-beat intervals and relates signed prediction errors to single-beat HEP amplitude at 215–250 ms (21 participants). Implementing this on dataset A rest would be a replication in a larger open sample. Read the preprint in full first.

Recommendation: A is the most useful for this project. C is the most interesting scientifically.

---

## 10. Repository and environment

```
hep-reliability/
├── README.md
├── PROJECT_BRIEF.md
├── LICENSE
├── .gitignore
├── environment.yml
├── config.yaml
├── data/                 # gitignored
├── derivatives/          # gitignored
├── docs/
│   ├── decisions.md
│   ├── log.md
│   └── prior_art.md
├── src/hep/
│   ├── io.py             # load and merge EEG + ECG
│   ├── rpeaks.py         # detection and quality checks
│   ├── preprocess.py
│   ├── epochs.py
│   ├── reliability.py
│   ├── pipelines.py      # the grid
│   └── plotting.py
├── scripts/              # 00_check_data.py, 01_rpeaks.py, ...
├── notebooks/
├── reports/figures/
└── tests/
```

Environment: Python 3.11 or later, `mne`, `pymatreader` (for EEGLAB files), `neurokit2`, `numpy`, `scipy`, `pandas`, `matplotlib`, `pingouin`, `openneuro-py`, `pytest`.

---

## 11. Figures and definition of done

- **Figure 1.** Grand-average HEP waveforms and scalp maps, real versus surrogate R-peaks.
- **Figure 2.** Reliability against number of heartbeats, with the 0.7 and 0.8 lines.
- **Figure 3.** Pipeline grid: reliability for all 48 pipelines, sorted, with the choices shown underneath.
- **Figure 4.** Dataset B: HEP amplitude across 60 sessions, with within-session error bars.

Done means:

- `scripts/` reproduces all four figures from downloaded data with one command each.
- Tests pass for R-peak detection and split-half on synthetic input.
- README states the question, data, methods, results and limits in under two pages.
- `docs/decisions.md` and `docs/log.md` are complete.

---

## 12. Out of scope

- Source localization.
- Clinical or diagnostic claims.
- Group comparisons or links to behavior, questionnaires or working-memory load.
- Collecting new data.

---

## 13. References

Datasets

- Pavlov, Kasanov, Kosachenko, Kotyusov & Busch (2022). Pupillometry and electroencephalography in the digit span task. *Scientific Data* 9, 325. <https://doi.org/10.1038/s41597-022-01414-2>
- Liu et al. (2024). Open access EEG dataset of repeated measurements from a single subject for microstate analysis. *Scientific Data*. <https://doi.org/10.1038/s41597-024-03241-z>

Methods and reviews

- Steinfath et al. (2026). Heartbeat-evoked responses in M/EEG: a systematic review of methods with suggestions for analysis and reporting. *Psychophysiology* 63(4), e70297. <https://doi.org/10.1111/psyp.70297>. Interactive version: <https://paulsteinfath.shinyapps.io/her-systematic-review/>
- Review of methods to derive the heartbeat-evoked potential: past practices and future directions. *Social Cognitive and Affective Neuroscience* (2026). <https://academic.oup.com/scan/article/21/1/nsag057/8736178>. Preprint: <https://doi.org/10.1101/2024.07.23.604405>
- Validating genuine changes in heartbeat-evoked potentials using pseudotrials and surrogate procedures. *Imaging Neuroscience* (2025). <https://direct.mit.edu/imag/article/doi/10.1162/IMAG.a.30/130942/>
- Park & Blanke (2019). Heartbeat-evoked cortical responses: underlying mechanisms, functional roles, and methodological considerations. *NeuroImage* 197, 502–511. <https://doi.org/10.1016/j.neuroimage.2019.04.081>
- Luck, Stewart, Simmons & Rhemtulla (2021). Standardized measurement error: a universal metric of data quality for averaged event-related potentials. *Psychophysiology*. (verify details)

HEP findings

- Gautier, Latinus & Briend (2025). Characterizing the heartbeat-evoked potential: a two-component model of cardiac signal processing? *Psychophysiology* 62(12), e70206. <https://doi.org/10.1111/psyp.70206>
- Coll, Hobson, Bird & Murphy (2021). Systematic review and meta-analysis of the relationship between the heartbeat-evoked potential and interoception. *Neuroscience & Biobehavioral Reviews* 122, 190–200. <https://doi.org/10.1016/j.neubiorev.2020.12.012>
- Verdonk et al. (2021). The heartbeat evoked potential does not support strong interoceptive sensibility in trait mindfulness. *Psychophysiology*. (verify details)
- Strohman, Isaac, Payne, Verdonk, Khalsa & Legon (2024). Low-intensity focused ultrasound to the insula differentially modulates the heartbeat-evoked potential: a proof-of-concept study. *Clinical Neurophysiology* 167, 267–281.
- Resting-state heartbeat-evoked potentials are associated with Kalman-derived cardiac prediction errors. bioRxiv preprint (2026). <https://www.biorxiv.org/content/10.64898/2026.05.13.724845v1>
- Silent brains isolate the heartbeat-evoked potential. bioRxiv preprint (2026). <https://www.biorxiv.org/content/10.64898/2026.07.22.740079v2>

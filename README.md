# hep-reliability

**Can a brain response to the heartbeat be measured reliably enough to be used as a marker?**
An open, reproducible EEG + ECG analysis project in Python.

**Status (6 December 2026):** step 1 of 4 is complete (data checks and go/no-go). No reliability results exist yet.

![A few seconds of ECG and EEG with the EEG window that follows each heartbeat](reports/figures/stage0_overview.png)

*Six seconds from one participant (dataset A, sub-047, filtered 0.5–40 Hz for display). Raw traces, not a result.*

## The question

The heartbeat-evoked potential (HEP) is the average of the EEG in the fraction of a second after each heartbeat.
It is the most used brain measure of cardiac interoception, the sensing of the heart's signals, and it is studied
in healthy people and in clinical groups, for example in depression. A measure can only separate people, or track change in one
person, as well as it is reliable. For the HEP that has rarely been tested. This project asks three things:

| | Question | Data |
| --- | --- | --- |
| Q1 | How much does HEP reliability change across defensible preprocessing pipelines? | 65 people, one session each |
| Q2 | How consistent is the HEP within one recording, and how many heartbeats does a stable estimate need? | the same 65 people |
| Q3 | How much does one person's HEP move from day to day? | one person, 60 sessions |

**What is new and what is not.** That HEP *amplitude* depends on the pipeline has been shown before, and one study
reports poor reliability across three sessions (Verdonk et al. 2021). This project treats *reliability* as the
outcome of the pipeline comparison, adds a beats-needed curve, and uses 60 sessions from one person.

## Progress

| Step | What | Status | Where to look |
| --- | --- | --- | --- |
| 1 | Repository, data access, data checks, prior-art search | **Done** | [walkthrough](docs/stage0_walkthrough.md), [report](reports/stage0_report.md) |
| 2 | R-peak detector, default pipeline, HEP epochs, surrogate control | Not started | |
| 3 | Split-half reliability, beats-needed curve, pipeline grid | Not started | |
| 4 | Across-day stability, write-up | Not started | |

## What step 1 found

- **Both datasets are usable, with conditions.** EEG and ECG are on the same clock in every recording checked
  (5 participants of dataset A, 3 sessions of dataset B).
- **A standard heartbeat detector fails silently on part of dataset B.** In 16 of 60 sessions it places 5% or more
  of its marks away from the main spike of the heartbeat; in 12 of them the typical mark is about 130 ms too early. The usual quality check
  (plausible time between beats) passes in all 60 sessions, so it does not catch this.
- **Two of five participants in dataset A do not pass the planned sanity check** (a cardiac artifact in the EEG at
  the moment of the heartbeat, larger than in 200 random-time averages). One of the two (sub-090) passes a
  supplementary version of the check, added after the first results, in which slow drift is filtered out; the other
  (sub-038) passes neither. The planned criterion was not changed and is not met.
- **No published study was found** that reports split-half reliability of the HEP, a beats-needed curve, or
  reliability across pipelines. The search covered titles and abstracts only.

![Where the library detector placed its marks in two sessions, and both checks across all 60 sessions](reports/figures/stage0_detector_qc.png)

*Top: average ECG and the detector's marks in two sessions of dataset B. Bottom: share of marks at the QRS complex
and share of implausible intervals, for all 60 sessions.*

The full reasoning, figure by figure, is in **[docs/stage0_walkthrough.md](docs/stage0_walkthrough.md)**.

## How the project is run

- **Decisions before results.** Analysis choices are written to [docs/decisions.md](docs/decisions.md) before any
  reliability number is computed. Changes made after seeing data are logged in [docs/log.md](docs/log.md).
- **One config file.** All parameters and the random seed are in `config.yaml`.
- **Small downloads.** The scripts fetch only the files they need (about 0.5 GB on disk; the two datasets together
  are larger than 100 GB).
  Data never enter the repository.
- **Tests.** `pytest` covers the helper functions, including a test that the detector check flags marks placed on
  the wrong wave.
- **Negative and fragile results are reported**, not tuned away.

## Reproduce step 1

```
conda env create -f environment.yml
conda activate hep-reliability
python scripts/00_download.py              # about 300 MB (A); about 860 MB transferred for 170 MB on disk (B)
python scripts/00_check_data.py            # tables in reports/, three figures in reports/figures/
python scripts/00_walkthrough_figures.py   # the two figures on this page
pytest
```

`environment.yml` has not yet been tested from a clean install.

## Repository layout

```
config.yaml          parameters and random seed
src/hep/             package: download, io, rpeaks, plotting
scripts/             numbered entry points, one per step
tests/               pytest tests
docs/                walkthroughs, decisions, log, prior art
reports/             tables, figures, step reports
PROJECT_BRIEF.md     the full plan
data/, derivatives/  created locally, not in git
```

## Data

| | Dataset A | Dataset B |
| --- | --- | --- |
| Source | OpenNeuro ds003838 v1.0.6 (Pavlov et al. 2022) | Liu et al. 2024, figshare doi:10.6084/m9.figshare.24877770 |
| Content | 86 participants, 65 with usable EEG and ECG; 63 channels; rest, eyes closed | one man, 60 sessions; 32 channels; rest, eyes open |
| License | CC0 | CC BY 4.0 |

## Who wrote what

The four core functions (R-peak detection, HEP epoching, split-half reliability, the pipeline grid) are written by
the project author, Anastasiia Malykhina. None of them exists yet; `src/hep/rpeaks.py::detect_rpeaks` is an empty
stub. Everything in step 1 (downloads, file reading, data checks, plotting, tests, this page) was written with an
AI assistant. Step 1 used the NeuroKit2 library detector as a stand-in.

## License

Code: MIT (see `LICENSE`). The datasets keep their own licenses, listed above.

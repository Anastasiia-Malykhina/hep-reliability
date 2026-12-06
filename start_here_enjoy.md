# Is the brain's response to the heartbeat a reliable measure?

An open, reproducible EEG + ECG project in Python, by Anastasiia Malykhina.
**In progress:** step 1 of 4 is done (6 December 2026). There are no reliability results yet.

![Project roadmap: step 1 done, steps 2 to 4 planned](reports/figures/readme_roadmap.png)

## The idea in one picture

![Six seconds of ECG and EEG, with the EEG after each heartbeat shaded](reports/figures/stage0_overview.png)

Average the shaded EEG windows over hundreds of heartbeats and a small brain response remains: the
**heartbeat-evoked potential (HEP)**. It is the most used brain measure of how we sense our own heart.

Its reliability has rarely been tested. One study found it poor across three sessions (Verdonk et al. 2021).
This project measures it in three ways:

| | Question | Planned data |
| --- | --- | --- |
| **Q1** | Does reliability depend on how the EEG is cleaned? | 65 people, 48 pipelines |
| **Q2** | How many heartbeats does a stable estimate need? | the same 65 people |
| **Q3** | How much does one person's HEP change from day to day? | 1 person, 60 sessions |

## First finding: the usual quality check misses misplaced heartbeats

![Detector marks in two sessions, and two quality checks across 60 sessions](reports/figures/readme_finding.png)

The default heartbeat detector of the NeuroKit2 library was run on all 60 sessions of the one-person dataset.

- **The usual check passes everywhere.** The time between marked beats is plausible in 60 of 60 sessions.
- **The marks are still misplaced in 16 sessions.** In 12 of them the typical mark is about 130 ms too early.
- **That is large for this measure.** The first HEP window in the plan starts 100 ms after the heartbeat.

## Step 1 at a glance

| Check | Result |
| --- | --- |
| Heart and brain recordings share one clock | **Yes**, in all 8 recordings checked |
| Time between heartbeats is plausible | **Yes**, in all 8 recordings and all 60 ECG files |
| Heartbeats are marked at the right moment | **No** in 16 of 60 sessions, with the library detector |
| The heart's artifact shows in the EEG at time zero | 3 of 5 people, 3 of 3 sessions. **Planned criterion (5 of 5) not met.** |
| Same analysis already published | **Not found** (titles and abstracts searched) |

**Read more:** [figure-by-figure walkthrough](docs/stage0_walkthrough.md) ·
[full report](reports/stage0_report.md) · [prior work](docs/prior_art.md)

## Who wrote what

The four core functions (heartbeat detection, HEP epoching, split-half reliability, the pipeline grid) are written
by the author. None exists yet. Step 1 (downloads, data checks, plots, tests, this page) was written with an AI
assistant.

<details>
<summary><b>How the project is run</b></summary>

- Analysis choices are fixed before any reliability number is computed.
- Failed checks are reported, not tuned away.
- All parameters and the random seed are in one file, `config.yaml`.
- Scripts download only the files they need. Data never enter the repository.
- `pytest` covers the helper functions.

</details>

<details>
<summary><b>Reproduce step 1</b></summary>

```
conda env create -f environment.yml
conda activate hep-reliability
python scripts/00_download.py              # about 0.5 GB on disk
python scripts/00_check_data.py            # tables and three figures in reports/
python scripts/00_walkthrough_figures.py   # the figures on this page
pytest
```

`environment.yml` has not yet been tested from a clean install.

</details>

<details>
<summary><b>Repository layout</b></summary>

```
config.yaml          parameters and random seed
src/hep/             package: download, io, rpeaks, plotting
scripts/             numbered entry points, one per step
tests/               pytest tests
docs/                walkthrough, prior work
reports/             tables, figures, step reports
PROJECT_BRIEF.md     the full plan
```

</details>

<details>
<summary><b>Data and licenses</b></summary>

| | Dataset A | Dataset B |
| --- | --- | --- |
| Source | OpenNeuro ds003838 v1.0.6 (Pavlov et al. 2022) | Liu et al. 2024, figshare doi:10.6084/m9.figshare.24877770 |
| Content | 65 people with usable EEG and ECG; rest, eyes closed | one man, 60 sessions; rest, eyes open |
| License | CC0 | CC BY 4.0 |

Code: MIT (see `LICENSE`).

</details>

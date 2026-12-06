# Is the brain's response to the heartbeat a reliable measure?

I'm Anastasiia Malykhina, and this is my open EEG + ECG project in Python.
**In progress:** step 1 of 4 is done (6 December 2026). There are no reliability results yet.

![Project roadmap: step 1 done, steps 2 to 4 planned](reports/figures/readme_roadmap.png)

## The idea in one picture

![Six seconds of ECG and EEG, with the EEG after each heartbeat shaded](reports/figures/stage0_overview.png)

Take the shaded EEG windows and average them over hundreds of heartbeats. What is left is a small brain response,
the **heartbeat-evoked potential (HEP)**. It is the most used brain measure of how we sense our own heart.

It is used a lot, but step 1 turned up almost no work on how stable it is. One study found poor reliability
across three sessions (Verdonk et al. 2021). So I want to measure that, in three ways:

| | Question | Planned data |
| --- | --- | --- |
| **Q1** | Does reliability depend on how the EEG is cleaned? | 65 people, 48 pipelines |
| **Q2** | How many heartbeats does a stable estimate need? | the same 65 people |
| **Q3** | How much does one person's HEP change from day to day? | 1 person, 60 sessions |

## First finding: the usual quality check misses misplaced heartbeats

![Detector marks in two sessions, and two quality checks across 60 sessions](reports/figures/readme_finding.png)

Step 1 ran the default heartbeat detector of the NeuroKit2 library on all 60 sessions of the one-person dataset.

- **The usual check passes everywhere.** The time between marked beats is plausible in 60 of 60 sessions.
- **The marks are still misplaced in 16 sessions.** In 12 of them the typical mark is about 130 ms too early.
- **That is large for this measure.** The first HEP window in my plan starts 100 ms after the heartbeat.

## Step 1 at a glance

| Check | Result |
| --- | --- |
| Heart and brain recordings share one clock | **Yes**, in all 8 recordings checked |
| Time between heartbeats is plausible | **Yes**, in all 8 recordings and all 60 ECG files |
| Heartbeats are marked at the right moment | **No** in 16 of 60 sessions, with the library detector |
| The heart's artifact shows in the EEG at time zero | 3 of 5 people, 3 of 3 sessions. **Planned criterion (5 of 5) not met.** |
| Same analysis already published | **Not found** (titles and abstracts searched) |

One planned criterion was missed: the artifact check passed in 3 of 5 people, not 5 of 5. I decided to go
ahead with that dataset, because the timing check passed in all five. The criterion stays as written.

**Read more:** [figure-by-figure walkthrough](docs/stage0_walkthrough.md) ·
[full report](reports/stage0_report.md) · [prior work](docs/prior_art.md)

## What's next

Step 2 is the heartbeat detector. I write it myself and compare it with NeuroKit2. A session is only used once
its heartbeat marks pass the position check.

<details>
<summary><b>How I run the project</b></summary>

- I fix analysis choices before I compute any reliability number.
- I report failed checks. I don't tune them away.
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

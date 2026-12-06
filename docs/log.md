# Project log

## 2026-11-26: Stage 0, data checks

**Done**
- Project folder, `.gitignore`, `environment.yml`, `config.yaml`, package skeleton. Checked in a scratch
  repository that `data/`, `derivatives/` and stray EEG files are ignored.
- Dataset A: downloaded rest EEG + ECG for 5 participants (299 MB of the 4.0 GB rest subset).
- Dataset B: read the index of the 4.0 GB archive remotely and extracted all 60 ECG files, all 60 EEG headers
  and the EEG of sessions 01, 05, 09 (864 MB transferred, 167 MB on disk). License: CC BY 4.0.
- `scripts/00_check_data.py`: R-peaks with NeuroKit2, interval statistics, pulse cross-check, heartbeat-locked
  EEG averages against random-time averages, EEG–ECG alignment for dataset B.
- Prior-art search (`docs/prior_art.md`).

**Found**
- Dataset A: EEG and ECG files match sample for sample in all five. Intervals are plausible (0% outside
  400–1500 ms in four, 3.7% in sub-038). CFA clear in three, hidden by drift in sub-090, unclear in sub-038.
- Dataset B: the EEG files contain the ECG on the same clock; the separate ECG files are identical at lag 0.
- Dataset B: the NeuroKit2 detector marks a wave about 130 ms before the QRS in many beats of 16 sessions,
  while the intervals look normal.

**Changed along the way** (after seeing first results; recorded so that nothing is hidden)
- First run: the dataset B averages showed two sharp deflections, at 0 ms and about +130 ms. Cause: the
  detector's marks. Added `qrs_slope_offsets` and `qrs_lock_summary` to `src/hep/rpeaks.py`, locked the
  dataset B check to the QRS complex, and kept the detector-locked result in the table as `cfa_detector_*`.
- Added a supplementary CFA check after a 0.5–40 Hz filter. The pass rule on the EEG as recorded was not changed.
- `config.yaml` held a mistyped archive size; the download script now reads the size from the figshare API.

**Not done**
- `detect_rpeaks` (yours) is a stub. `environment.yml` has not been tested from scratch.
- Verdonk et al. 2021: the ICC of 0.25 could not be verified (no full-text access).

**Next:** your go/no-go decision and the open items in `docs/decisions.md`. Stage 1 has not started.

## 2026-12-01: presentation of step 1 (no new analysis)

**Done**
- `README.md` rewritten as the repository landing page (question, progress table, findings of step 1, how to reproduce).
- `docs/stage0_walkthrough.md`: figure-by-figure explanation of step 1 and why each check matters.
- `scripts/00_walkthrough_figures.py` and two plotting functions: `stage0_overview.png` (raw ECG and EEG with the
  post-heartbeat windows) and `stage0_detector_qc.png` (detector marks in sessions 09 and 21; both checks in all 60).
- The pass threshold of the position check (0.95) moved from the script into `config.yaml`
  (`min_peaks_at_qrs_frac`). The three result tables were regenerated and are byte-identical to before.

**Working agreement changed by the author:** the "Do not push" rule in the brief is overridden; the assistant may
commit and push to the GitHub repository. Not yet used: no GitHub credential was visible in the workspace on this date.

**Not done:** step 2 has not started. The six open decisions in `docs/decisions.md` are unchanged.

## 2026-12-06: first push to GitHub

**Done**
- The project folder was made a git repository on top of the existing first commit on GitHub (`8b630d3`).
  GitHub's `LICENSE` was kept; `README.md` and `.gitignore` were replaced by the project versions.
- Checked before committing: 30 files staged, none under `data/` or `derivatives/`, no recording files, 1.8 MB in total.
- Corrected on 2026-12-01 after the landing page was drafted: two of five dataset A participants (sub-038, sub-090)
  fail the planned CFA check, not one. `README.md`, `docs/stage0_walkthrough.md`, `docs/decisions.md` and
  `reports/stage0_report.md` now say so.
- Pushed by the assistant with the author's permission (see the entry of 2026-12-01).

**Not done:** step 2 has not started. The six open decisions in `docs/decisions.md` are unchanged.

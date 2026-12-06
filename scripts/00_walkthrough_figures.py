"""Stage 0, step 3: explanatory figures for README.md and docs/stage0_walkthrough.md.

Run after scripts/00_check_data.py (it reads reports/stage0_dataset_b_all_ecg.csv).

    python scripts/00_walkthrough_figures.py

Figure 1 (stage0_overview.png) shows what the project measures: a few seconds of ECG and EEG from
one participant, with the EEG window that follows each heartbeat. It shows raw traces only; it is
not an HEP estimate.

Figure 2 (stage0_detector_qc.png) shows why inter-beat intervals are not enough to validate R-peak
detection: in some sessions of dataset B the library detector marks an earlier wave of the heartbeat.

Figure 3 (readme_finding.png) is a shorter version of figure 2 for the landing page, built from the same data.

Figure 4 (readme_roadmap.png) is the project roadmap; the step statuses are set in ROADMAP below.
"""
from __future__ import annotations

import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import mne
import numpy as np
import pandas as pd
import yaml

from hep import io, plotting, rpeaks

ROOT = Path(__file__).resolve().parents[1]
OVERVIEW_SUBJECT = "sub-047"     # cleanest ECG of the five Stage 0 participants (no implausible intervals)
OVERVIEW_CHANNEL = "Cz"
OVERVIEW_DUR_S = 6.0
QC_SESSIONS = (9, 21)            # one session from the early block (1-14) and one from the later block
QC_HALF_WINDOW_S = 0.3
ROADMAP = [                      # update the status when a step is finished: "Done", "Next" or "Planned"
    {"title": "Check the data", "what": "timing, heartbeats,\nprior work", "status": "Done"},
    {"title": "Build the HEP", "what": "own heartbeat detector,\ndefault pipeline", "status": "Next"},
    {"title": "Measure reliability", "what": "48 pipelines,\nheartbeats needed", "status": "Planned"},
    {"title": "Track one person", "what": "60 sessions,\nday to day", "status": "Planned"},
]


def overview_record(cfg: dict) -> dict:
    s0 = cfg["stage0"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        raw, _ = io.load_ds003838(ROOT / cfg["paths"]["data"], OVERVIEW_SUBJECT)
    sf = raw.info["sfreq"]
    ecg = raw.get_data(picks=["ECG"])[0]
    peaks, _ = rpeaks.detect_rpeaks_neurokit(ecg, sf)     # detection runs on the ECG as recorded
    # 0.5-40 Hz for display only: removes slow drift and 50 Hz line noise so both traces are readable.
    lo, hi = s0["cfa_filter_hz"]
    ecg_show = mne.filter.filter_data(ecg, sf, lo, hi, verbose="ERROR")
    eeg_show = mne.filter.filter_data(raw.get_data(picks=[OVERVIEW_CHANNEL])[0] * 1e6, sf, lo, hi, verbose="ERROR")
    a = int(s0["ecg_plot_start_s"] * sf)
    b = a + int(OVERVIEW_DUR_S * sf)
    inside = peaks[(peaks >= a) & (peaks < b)]
    return {"t": (np.arange(a, b) - a) / sf, "ecg": ecg_show[a:b], "eeg": eeg_show[a:b], "peak_t": (inside - a) / sf,
            "window_s": s0["epoch_tmax"], "channel": OVERVIEW_CHANNEL}


def qc_example(cfg: dict, session: int) -> dict:
    s0 = cfg["stage0"]
    raw = io.load_liu2024_raw_ecg(ROOT / cfg["paths"]["data"], session)
    sf = raw.info["sfreq"]
    ecg = raw.get_data(picks=["2EKG"])[0] * 1e6
    peaks, _ = rpeaks.detect_rpeaks_neurokit(ecg, sf)
    offsets, qrs = rpeaks.qrs_slope_offsets(ecg, peaks, sf)      # QRS position minus detector mark, in ms
    half = int(QC_HALF_WINDOW_S * sf)
    qrs = qrs[(qrs - half >= 0) & (qrs + half < len(ecg))]
    window = np.arange(-half, half + 1)
    avg = ecg[qrs[:, None] + window].mean(axis=0)
    return {"session": session, "t_ms": window / sf * 1000.0, "ecg_avg": avg - np.median(avg),
            "mark_ms": -offsets, "at_qrs_frac": float((np.abs(offsets) <= s0["qrs_tolerance_ms"]).mean())}


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    figdir = ROOT / cfg["paths"]["figures"]
    plotting.plot_overview(overview_record(cfg), figdir / "stage0_overview.png")
    table = pd.read_csv(ROOT / cfg["paths"]["reports"] / "stage0_dataset_b_all_ecg.csv")
    limits = {"at_qrs_min": cfg["stage0"]["min_peaks_at_qrs_frac"], "bad_ibi_max": cfg["stage0"]["max_bad_ibi_frac"]}
    examples = [qc_example(cfg, s) for s in QC_SESSIONS]
    plotting.plot_detector_qc(examples, table, limits, figdir / "stage0_detector_qc.png")
    plotting.plot_finding(examples[::-1], table, limits, figdir / "readme_finding.png")
    plotting.plot_roadmap(ROADMAP, figdir / "readme_roadmap.png")
    print("wrote 4 figures to", figdir)


if __name__ == "__main__":
    main()

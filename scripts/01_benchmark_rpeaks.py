"""Step 2a: benchmark the project's own R-peak detector against NeuroKit2.

    python scripts/01_benchmark_rpeaks.py

Runs both detectors on every ECG that scripts/00_download.py fetched (the dataset A participants
listed in config.yaml and all 60 sessions of dataset B) and applies the usability rule from
config.yaml (step2). Writes reports/step2_rpeak_benchmark.csv and
reports/figures/step2_rpeak_benchmark.png.
"""
from __future__ import annotations

import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
import yaml

from hep import io, plotting, rpeaks

ROOT = Path(__file__).resolve().parents[1]


def own_detector(ecg: np.ndarray, sfreq: float) -> np.ndarray:
    return np.asarray(rpeaks.detect_rpeaks(ecg, sfreq), dtype=int)


def reference_detector(ecg: np.ndarray, sfreq: float) -> np.ndarray:
    return rpeaks.detect_rpeaks_neurokit(ecg, sfreq)[0]


def matched_frac(a: np.ndarray, b: np.ndarray, sfreq: float, tol_ms: float) -> float:
    """Share of the events in ``a`` that have an event in ``b`` within ``tol_ms``."""
    if len(a) == 0 or len(b) == 0:
        return 0.0
    nearest = np.abs(a[:, None] - b[None, :]).min(axis=1)
    return float((nearest <= tol_ms / 1000.0 * sfreq).mean())


def describe(ecg: np.ndarray, peaks: np.ndarray, sfreq: float, s0: dict) -> dict:
    """Beat count, both quality checks and the usability verdict for one detector on one recording."""
    if len(peaks) < 3:
        return {"n_beats": int(len(peaks)), "bad_ibi_frac": np.nan, "peak_to_qrs_median_ms": np.nan,
                "peaks_at_qrs_frac": np.nan, "usable": False}
    ibi = rpeaks.ibi_summary(peaks, sfreq, s0["ibi_min_ms"], s0["ibi_max_ms"])
    lock = rpeaks.qrs_lock_summary(ecg, peaks, sfreq, s0["qrs_tolerance_ms"])
    usable = ibi["bad_ibi_frac"] < s0["max_bad_ibi_frac"] and lock["peaks_at_qrs_frac"] > s0["min_peaks_at_qrs_frac"]
    return {"n_beats": ibi["n_beats"], "bad_ibi_frac": ibi["bad_ibi_frac"],
            "peak_to_qrs_median_ms": lock["peak_to_qrs_median_ms"],
            "peaks_at_qrs_frac": lock["peaks_at_qrs_frac"], "usable": bool(usable)}


def recordings(cfg: dict):
    """Yield (dataset, recording label, ECG, sampling rate) for every ECG available locally."""
    data_root = ROOT / cfg["paths"]["data"]
    for subject in cfg["dataset_a"]["stage0_subjects"]:
        raw, _ = io.load_ds003838(data_root, subject)
        yield "A", subject, raw.get_data(picks=["ECG"])[0], raw.info["sfreq"]
    ecg_dir = data_root / cfg["dataset_b"]["name"] / "ECG" / "ECG_rawData"
    for session in sorted(int(p.name.split("_")[1]) for p in ecg_dir.glob("ECG_*")):
        raw = io.load_liu2024_raw_ecg(data_root, session)
        yield "B", f"{session:02d}", raw.get_data(picks=["2EKG"])[0], raw.info["sfreq"]


def run(cfg: dict, detector=own_detector) -> pd.DataFrame:
    s0, s2 = cfg["stage0"], cfg["step2"]
    lo, hi = s2["dataset_b_early_block"]
    rows = []
    for dataset, label, ecg, sfreq in recordings(cfg):
        own = np.asarray(detector(ecg, sfreq), dtype=int)
        ref = reference_detector(ecg, sfreq)
        row = {"dataset": dataset, "recording": label,
               "early_block": bool(dataset == "B" and lo <= int(label) <= hi)}
        row.update({f"own_{k}": v for k, v in describe(ecg, own, sfreq, s0).items()})
        row.update({f"ref_{k}": v for k, v in describe(ecg, ref, sfreq, s0).items()})
        row["own_matched_in_ref_frac"] = matched_frac(own, ref, sfreq, s2["rpeak_match_tolerance_ms"])
        row["ref_matched_in_own_frac"] = matched_frac(ref, own, sfreq, s2["rpeak_match_tolerance_ms"])
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    try:
        table = run(cfg)
    except NotImplementedError:
        sys.exit("hep.rpeaks.detect_rpeaks is not written yet. Write it, then run this script again.")
    out = ROOT / cfg["paths"]["reports"] / "step2_rpeak_benchmark.csv"
    table.to_csv(out, index=False)
    limits = {"at_qrs_min": cfg["stage0"]["min_peaks_at_qrs_frac"]}
    plotting.plot_rpeak_benchmark(table, limits, ROOT / cfg["paths"]["figures"] / "step2_rpeak_benchmark.png")
    for name, part in table.groupby("dataset"):
        print(f"dataset {name}: own detector usable in {int(part.own_usable.sum())} of {len(part)}, "
              f"NeuroKit2 in {int(part.ref_usable.sum())} of {len(part)}")
    print("wrote", out)


if __name__ == "__main__":
    main()

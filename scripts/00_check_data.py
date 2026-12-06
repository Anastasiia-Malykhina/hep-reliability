#!/usr/bin/env python
"""Stage 0 data check (PROJECT_BRIEF.md, section 6).

For each test recording: confirm that EEG and ECG can be merged sample by sample, detect
R-peaks with NeuroKit2, summarise inter-beat intervals, and average the uncleaned EEG
around the R-peaks. A sharp deflection at 0 ms (the cardiac field artifact, CFA) shows
that EEG and ECG are time-locked. Each detected peak is also compared with the position of
the QRS complex (steepest ECG slope), because plausible inter-beat intervals alone do not
show whether the detector marked the right wave of the heartbeat.

Writes reports/stage0_*.csv and reports/figures/stage0_*.png.
Usage:  python scripts/00_check_data.py      (after scripts/00_download.py)
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import mne
import numpy as np
import pandas as pd
import yaml
from scipy import signal

from hep import io, plotting, rpeaks

ROOT = Path(__file__).resolve().parents[1]


def rlocked_average(data, events, sfreq, tmin, tmax, baseline):
    """Average ``data`` (channels x samples) around ``events``.

    Stage 0 sanity check only. This is not the project's HEP epoching, which belongs in
    src/hep/epochs.py and is still to be written.
    """
    n0, n1 = int(round(tmin * sfreq)), int(round(tmax * sfreq))
    events = events[(events + n0 >= 0) & (events + n1 < data.shape[1])]
    avg = data[:, events[:, None] + np.arange(n0, n1 + 1)[None, :]].mean(axis=1)
    times = np.arange(n0, n1 + 1) / sfreq
    in_base = (times >= baseline[0]) & (times < baseline[1])
    return times, avg - avg[:, in_base].mean(axis=1, keepdims=True), len(events)


def cfa_check(eeg_uv, peaks, sfreq, s0, rng):
    """Compare the R-peak-locked average with averages around uniformly random times."""
    tmin, tmax, base = s0["epoch_tmin"], s0["epoch_tmax"], s0["display_baseline"]
    times, avg, n_used = rlocked_average(eeg_uv, peaks, sfreq, tmin, tmax, base)
    lo, hi = int(round(-tmin * sfreq)), eeg_uv.shape[1] - int(round(tmax * sfreq))
    sur = np.stack([rlocked_average(eeg_uv, np.sort(rng.integers(lo, hi, size=n_used)), sfreq, tmin, tmax, base)[1]
                    for _ in range(s0["n_surrogates"])])
    win = (times >= s0["cfa_window"][0]) & (times <= s0["cfa_window"][1])
    gfp = avg.std(axis=0)                                  # spread over channels at each time point
    sur_peak = sur.std(axis=1)[:, win].max(axis=1)         # same statistic for each surrogate
    k = np.argmax(gfp[win])
    stats = {
        "n_epochs": n_used,
        "cfa_latency_ms": float(times[win][k] * 1000),
        "cfa_gfp_uv": float(gfp[win][k]),
        "surrogate_gfp_max_uv": float(sur_peak.max()),
        "cfa_to_surrogate_max": float(gfp[win][k] / sur_peak.max()),
        "surrogates_at_or_above_frac": float((sur_peak >= gfp[win][k]).mean()),
        "cfa_ok": bool(gfp[win][k] > sur_peak.max()),
    }
    band = np.percentile(sur, [2.5, 97.5], axis=(0, 1))
    return stats, {"times": times, "avg": avg, "sur_lo": band[0], "sur_hi": band[1]}


def cfa_check_filtered(eeg_uv, peaks, sfreq, s0, rng):
    """Supplementary: the same check after a 0.5-40 Hz band-pass (removes drift and line noise)."""
    lo, hi = s0["cfa_filter_hz"]
    filt = mne.filter.filter_data(eeg_uv, sfreq, lo, hi, verbose="ERROR")
    stats, _ = cfa_check(filt, peaks, sfreq, s0, rng)
    return {"cfa_filt_latency_ms": stats["cfa_latency_ms"], "cfa_filt_gfp_uv": stats["cfa_gfp_uv"],
            "cfa_filt_to_surrogate_max": stats["cfa_to_surrogate_max"],
            "cfa_filt_surrogates_at_or_above_frac": stats["surrogates_at_or_above_frac"], "cfa_filt_ok": stats["cfa_ok"]}


def ecg_excerpt(ecg, peaks, qrs, sfreq, s0, label):
    a = int(s0["ecg_plot_start_s"] * sfreq)
    b = a + int(s0["ecg_plot_dur_s"] * sfreq)
    inside = peaks[(peaks >= a) & (peaks < b)]
    qrs_in = qrs[(qrs >= a) & (qrs < b)]
    return {"label": label, "t": (np.arange(a, b) - a) / sfreq, "ecg": ecg[a:b],
            "peak_t": (inside - a) / sfreq, "qrs_t": (qrs_in - a) / sfreq}


def line_ratio(eeg_uv, sfreq, f0):
    """Mean power in f0 +/- 0.5 Hz relative to the neighbouring bands (1 = no line peak)."""
    f, pxx = signal.welch(eeg_uv, fs=sfreq, nperseg=int(4 * sfreq))
    pxx = pxx.mean(axis=0)
    peak = pxx[(f >= f0 - 0.5) & (f <= f0 + 0.5)].mean()
    side = pxx[((f >= f0 - 4) & (f <= f0 - 2)) | ((f >= f0 + 2) & (f <= f0 + 4))].mean()
    return float(peak / side)


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    s0 = cfg["stage0"]
    data_root = ROOT / cfg["paths"]["data"]
    fig_dir = ROOT / cfg["paths"]["figures"]
    rep_dir = ROOT / cfg["paths"]["reports"]
    fig_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(cfg["seed"])
    traces, cfa_a, cfa_b, align = [], [], [], []

    # ---------------- dataset A ----------------
    rows = []
    sf = cfg["dataset_a"]["sfreq"]
    for subject in cfg["dataset_a"]["stage0_subjects"]:
        raw, checks = io.load_ds003838(data_root, subject)
        assert raw.info["sfreq"] == sf
        ecg = raw.get_data(picks=["ECG"])[0]
        ppg = raw.get_data(picks=["PPG"])[0]
        eeg_uv = raw.get_data(picks="eeg") * 1e6
        peaks, inverted = rpeaks.detect_rpeaks_neurokit(ecg, sf)
        row = {"participant": subject, "duration_s": raw.n_times / sf, "n_eeg_channels": eeg_uv.shape[0], **checks,
               "r_wave_points_down": inverted, **rpeaks.ibi_summary(peaks, sf, s0["ibi_min_ms"], s0["ibi_max_ms"]),
               **rpeaks.ppg_crosscheck(ppg, peaks, sf),
               **rpeaks.qrs_lock_summary(ecg, peaks, sf, s0["qrs_tolerance_ms"])}
        _, qrs = rpeaks.qrs_slope_offsets(ecg, peaks, sf)
        stats, curves = cfa_check(eeg_uv, peaks, sf, s0, rng)
        row.update(stats)
        row.update(cfa_check_filtered(eeg_uv, peaks, sf, s0, rng))
        row["rpeaks_ok"] = row["bad_ibi_frac"] < s0["max_bad_ibi_frac"]
        rows.append(row)
        traces.append(ecg_excerpt(ecg, peaks, qrs, sf, s0, f"A  {subject}"))
        cfa_a.append({"label": f"{subject} ({stats['n_epochs']} beats)", **curves})
        print(subject, "done")
    table_a = pd.DataFrame(rows)
    table_a.to_csv(rep_dir / "stage0_dataset_a.csv", index=False)

    # ---------------- dataset B ----------------
    rows = []
    sf = cfg["dataset_b"]["sfreq"]
    for session in cfg["dataset_b"]["stage0_sessions"]:
        raw = io.load_liu2024(data_root, session)
        assert raw.info["sfreq"] == sf
        raw_ecg = io.load_liu2024_raw_ecg(data_root, session)
        assert raw_ecg.info["sfreq"] == sf
        emb = raw.get_data(picks=["EKG"])[0] * 1e6
        sep = raw_ecg.get_data(picks=["2EKG"])[0] * 1e6
        eeg_uv = raw.get_data(picks="eeg") * 1e6
        # lag of the separate ECG file relative to the EKG channel inside the EEG file
        za, zb = (sep - sep.mean()) / sep.std(), (emb - emb.mean()) / emb.std()
        xc = signal.correlate(za, zb, mode="full", method="fft") / len(zb)
        lags = signal.correlation_lags(len(za), len(zb), mode="full")
        lag = int(lags[np.argmax(xc)])
        n = min(len(emb), len(sep) - lag) if lag >= 0 else 0
        diff = np.abs(sep[lag:lag + n] - emb[:n]) if n else np.array([np.nan])
        peaks, inverted = rpeaks.detect_rpeaks_neurokit(emb, sf)
        row = {"session": session, "duration_s": raw.n_times / sf, "n_eeg_channels": eeg_uv.shape[0],
               "n_samples_eeg_file": raw.n_times, "n_samples_ecg_file": raw_ecg.n_times,
               "ecg_file_lag_samples": lag, "ecg_file_vs_embedded_r": float(np.corrcoef(sep[lag:lag + n], emb[:n])[0, 1]),
               "ecg_file_vs_embedded_max_abs_diff_uv": float(diff.max()),
               "r_wave_points_down": inverted, **rpeaks.ibi_summary(peaks, sf, s0["ibi_min_ms"], s0["ibi_max_ms"]),
               **rpeaks.qrs_lock_summary(emb, peaks, sf, s0["qrs_tolerance_ms"]),
               "line_50hz_ratio": line_ratio(eeg_uv, sf, 50), "line_60hz_ratio": line_ratio(eeg_uv, sf, 60)}
        # In these sessions the library detector often marks a wave about 130 ms before the
        # QRS. The CFA check therefore uses the QRS position (steepest ECG slope) as time 0;
        # the detector's own events are checked separately (cfa_detector_*).
        _, qrs = rpeaks.qrs_slope_offsets(emb, peaks, sf)
        stats, curves = cfa_check(eeg_uv, qrs, sf, s0, rng)
        row.update(stats)
        row.update(cfa_check_filtered(eeg_uv, qrs, sf, s0, rng))
        det, _ = cfa_check(eeg_uv, peaks, sf, s0, rng)
        row.update({"cfa_detector_gfp_uv": det["cfa_gfp_uv"], "cfa_detector_ok": det["cfa_ok"]})
        row["rpeaks_ok"] = bool(row["bad_ibi_frac"] < s0["max_bad_ibi_frac"] and row["peaks_at_qrs_frac"] > s0["min_peaks_at_qrs_frac"])
        row["aligned"] = bool(lag == 0 and row["ecg_file_vs_embedded_r"] > 0.999 and row["cfa_ok"])
        rows.append(row)
        traces.append(ecg_excerpt(emb, peaks, qrs, sf, s0, f"B  session {session:02d}"))
        cfa_b.append({"label": f"session {session:02d} ({stats['n_epochs']} beats)", **curves})
        a = int(s0["ecg_plot_start_s"] * sf)
        b = a + 2 * sf
        near = np.abs(lags) <= sf
        align.append({"label": f"session {session:02d}", "t": np.arange(a, b) / sf, "raw_file": sep[a:b], "embedded": emb[a:b],
                      "lags_ms": lags[near] / sf * 1000, "xcorr": xc[near], "lag_ms": lag / sf * 1000})
        print("session", session, "done")
    table_b = pd.DataFrame(rows)
    table_b.to_csv(rep_dir / "stage0_dataset_b.csv", index=False)

    # ---------------- dataset B: ECG of all 60 sessions (files are small, so all were extracted) ----------------
    rows = []
    for path in sorted((data_root / "liu2024" / "ECG" / "ECG_rawData").glob("ECG_*")):
        session = int(path.name.split("_")[1])
        raw_ecg = io.load_liu2024_raw_ecg(data_root, session)
        x = raw_ecg.get_data(picks=["2EKG"])[0] * 1e6
        peaks, inverted = rpeaks.detect_rpeaks_neurokit(x, sf)
        _, qrs = rpeaks.qrs_slope_offsets(x, peaks, sf)
        _, avg, _ = rlocked_average(x[None, :], qrs, sf, -0.05, 0.05, (-0.05, -0.04))
        rows.append({"session": session, "n_samples": raw_ecg.n_times, "header_start": str(raw_ecg.info["meas_date"]),
                     "r_wave_points_down": inverted, **rpeaks.ibi_summary(peaks, sf, s0["ibi_min_ms"], s0["ibi_max_ms"]),
                     **rpeaks.qrs_lock_summary(x, peaks, sf, s0["qrs_tolerance_ms"]),
                     "qrs_peak_to_peak_uv": float(np.ptp(avg))})
    pd.DataFrame(rows).to_csv(rep_dir / "stage0_dataset_b_all_ecg.csv", index=False)

    plotting.plot_ecg_traces(traces, fig_dir / "stage0_ecg_traces.png")
    plotting.plot_cfa(cfa_a, cfa_b, fig_dir / "stage0_cfa.png")
    plotting.plot_alignment(align, fig_dir / "stage0_dataset_b_alignment.png")
    print(table_a.to_string())
    print(table_b.to_string())


if __name__ == "__main__":
    main()

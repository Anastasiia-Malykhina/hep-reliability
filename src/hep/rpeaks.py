"""R-peak detection and quality checks.

``detect_rpeaks`` is the project's own detector and is still to be written (week 2,
by Anastasiia). ``detect_rpeaks_neurokit`` wraps the library detector that it will be
benchmarked against, and that Stage 0 uses.
"""
from __future__ import annotations

import mne
import neurokit2 as nk
import numpy as np


def detect_rpeaks(ecg: np.ndarray, sfreq: float) -> np.ndarray:
    """Own detector: band-pass, derivative, squaring, moving window, adaptive threshold."""
    raise NotImplementedError("to be written in week 2")


def detect_rpeaks_neurokit(ecg: np.ndarray, sfreq: float, powerline: float = 50.0):
    """Reference detector (NeuroKit2, method 'neurokit', no artifact correction).

    Returns ``(peaks, inverted)``: sample indices of the R-peaks, and whether the trace
    had to be flipped because the R-wave points downward in the recording.
    """
    clean = nk.ecg_clean(ecg, sampling_rate=int(sfreq), method="neurokit", powerline=powerline)
    clean, inverted = nk.ecg_invert(clean, sampling_rate=int(sfreq))
    _, info = nk.ecg_peaks(clean, sampling_rate=int(sfreq), method="neurokit", correct_artifacts=False)
    return np.asarray(info["ECG_R_Peaks"], dtype=int), bool(inverted)


def ibi_summary(peaks: np.ndarray, sfreq: float, ibi_min_ms: float, ibi_max_ms: float) -> dict:
    """Beat count, mean heart rate and the share of implausible inter-beat intervals."""
    ibi_ms = np.diff(peaks) / sfreq * 1000.0
    bad = (ibi_ms < ibi_min_ms) | (ibi_ms > ibi_max_ms)
    return {
        "n_beats": int(len(peaks)),
        "mean_hr_bpm": float(60000.0 / ibi_ms.mean()),
        "ibi_min_ms": float(ibi_ms.min()),
        "ibi_max_ms": float(ibi_ms.max()),
        "n_bad_ibi": int(bad.sum()),
        "bad_ibi_frac": float(bad.mean()),
    }


def ppg_crosscheck(ppg: np.ndarray, rpeaks: np.ndarray, sfreq: float) -> dict:
    """Count pulse waves in the PPG channel and match them to R-R intervals.

    A correct R-peak series has exactly one pulse wave between consecutive R-peaks.
    """
    clean = nk.ppg_clean(ppg, sampling_rate=int(sfreq))
    pulses = np.asarray(nk.ppg_findpeaks(clean, sampling_rate=int(sfreq))["PPG_Peaks"], dtype=int)
    per_interval = np.histogram(pulses, bins=rpeaks)[0]
    return {
        "n_ppg_peaks": int(len(pulses)),
        "rr_with_one_pulse_frac": float((per_interval == 1).mean()),
    }


def qrs_slope_offsets(ecg: np.ndarray, peaks: np.ndarray, sfreq: float, search_s: float = 0.3,
                      band=(0.5, 40.0)) -> tuple[np.ndarray, np.ndarray]:
    """Where is the QRS complex relative to each detected peak?

    For every detected peak, find the steepest slope of the band-passed ECG within
    +/- ``search_s``. The QRS complex is the fastest deflection of the cardiac cycle, so
    this point marks it without relying on the detector. Returns ``(offsets_ms,
    qrs_samples)``; an offset near 0 means the detector marked the QRS, an offset of
    100-200 ms means it marked an earlier wave of the same beat.

    Plausible inter-beat intervals do not show this problem: a detector that marks the
    wrong wave of every beat still yields a regular series.
    """
    filt = mne.filter.filter_data(ecg.astype(float), sfreq, band[0], band[1], verbose="ERROR")
    slope = np.abs(np.diff(filt))
    half = int(search_s * sfreq)
    keep = peaks[(peaks - half >= 0) & (peaks + half < len(slope))]
    qrs = np.array([p - half + np.argmax(slope[p - half:p + half]) for p in keep], dtype=int)
    return (qrs - keep) / sfreq * 1000.0, np.unique(qrs)


def qrs_lock_summary(ecg, peaks, sfreq, tol_ms: float = 30.0) -> dict:
    offsets, qrs = qrs_slope_offsets(ecg, peaks, sfreq)
    return {
        "peak_to_qrs_median_ms": float(np.median(offsets)),
        "peaks_at_qrs_frac": float((np.abs(offsets) <= tol_ms).mean()),
    }

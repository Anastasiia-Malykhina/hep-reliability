"""Tests for the project's own R-peak detector, on synthetic ECG. Skipped until it is written."""
import neurokit2 as nk
import numpy as np
import pytest

from hep import rpeaks

HEART_RATE = 70
DURATION_S = 60
TOLERANCE_MS = 30


def detect(ecg, sfreq):
    try:
        return rpeaks.detect_rpeaks(ecg, sfreq)
    except NotImplementedError:
        pytest.skip("detect_rpeaks is not written yet")


def simulate(sfreq, noise=0.02):
    return nk.ecg_simulate(duration=DURATION_S, sampling_rate=sfreq, heart_rate=HEART_RATE, noise=noise, random_state=1)


@pytest.mark.parametrize("sfreq", [500, 1000])
def test_output_is_sorted_sample_indices(sfreq):
    ecg = simulate(sfreq)
    peaks = detect(ecg, sfreq)
    assert isinstance(peaks, np.ndarray) and peaks.ndim == 1
    assert np.issubdtype(peaks.dtype, np.integer)
    assert np.all(np.diff(peaks) > 0)
    assert peaks.min() >= 0 and peaks.max() < len(ecg)


@pytest.mark.parametrize("sfreq", [500, 1000])
def test_finds_every_beat_at_both_sampling_rates(sfreq):
    peaks = detect(simulate(sfreq), sfreq)
    assert abs(len(peaks) - HEART_RATE * DURATION_S / 60) <= 2
    assert rpeaks.ibi_summary(peaks, sfreq, 400, 1500)["bad_ibi_frac"] == 0


@pytest.mark.parametrize("sign", [1, -1])
def test_marks_sit_on_the_qrs_for_both_polarities(sign):
    ecg = sign * simulate(500)
    peaks = detect(ecg, 500)
    assert rpeaks.qrs_lock_summary(ecg, peaks, 500, TOLERANCE_MS)["peaks_at_qrs_frac"] > 0.95


def test_survives_drift_and_line_noise():
    sfreq = 500
    t = np.arange(DURATION_S * sfreq) / sfreq
    ecg = simulate(sfreq) + 0.5 * np.sin(2 * np.pi * 0.3 * t) + 0.1 * np.sin(2 * np.pi * 50 * t)
    peaks = detect(ecg, sfreq)
    assert abs(len(peaks) - HEART_RATE * DURATION_S / 60) <= 2
    assert rpeaks.qrs_lock_summary(ecg, peaks, sfreq, TOLERANCE_MS)["peaks_at_qrs_frac"] > 0.95


def test_agrees_with_the_reference_detector():
    sfreq = 500
    ecg = simulate(sfreq)
    own = detect(ecg, sfreq)
    ref, _ = rpeaks.detect_rpeaks_neurokit(ecg, sfreq)
    nearest = np.abs(ref[:, None] - own[None, :]).min(axis=1)
    assert (nearest <= TOLERANCE_MS / 1000 * sfreq).mean() > 0.95

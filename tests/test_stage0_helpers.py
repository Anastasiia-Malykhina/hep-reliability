"""Tests for the plumbing used in Stage 0, on synthetic input."""
import neurokit2 as nk
import numpy as np
import pytest

from hep import rpeaks

SFREQ = 500


@pytest.fixture(scope="module")
def synthetic_ecg():
    return nk.ecg_simulate(duration=60, sampling_rate=SFREQ, heart_rate=70, noise=0.02, random_state=1)


def test_ibi_summary_counts_implausible_intervals():
    # intervals: 800, 800, 300 (too short), 1600 (too long), 800 ms
    peaks = np.cumsum([1000, 800, 800, 300, 1600, 800])
    out = rpeaks.ibi_summary(peaks, 1000, ibi_min_ms=400, ibi_max_ms=1500)
    assert out["n_beats"] == 6
    assert out["n_bad_ibi"] == 2
    assert out["bad_ibi_frac"] == pytest.approx(2 / 5)
    assert out["mean_hr_bpm"] == pytest.approx(60000 / np.mean([800, 800, 300, 1600, 800]))


@pytest.mark.parametrize("sign", [1, -1])
def test_neurokit_wrapper_finds_beats_for_both_polarities(synthetic_ecg, sign):
    peaks, inverted = rpeaks.detect_rpeaks_neurokit(sign * synthetic_ecg, SFREQ)
    assert inverted == (sign == -1)
    assert abs(len(peaks) - 70) <= 2
    out = rpeaks.ibi_summary(peaks, SFREQ, 400, 1500)
    assert out["bad_ibi_frac"] == 0
    assert out["mean_hr_bpm"] == pytest.approx(70, abs=2)


def test_polarity_does_not_move_the_peaks(synthetic_ecg):
    up, _ = rpeaks.detect_rpeaks_neurokit(synthetic_ecg, SFREQ)
    down, _ = rpeaks.detect_rpeaks_neurokit(-synthetic_ecg, SFREQ)
    assert len(up) == len(down)
    assert np.max(np.abs(up - down)) <= 2    # samples


def test_ppg_crosscheck_one_pulse_per_interval():
    ppg = nk.ppg_simulate(duration=60, sampling_rate=SFREQ, heart_rate=70, random_state=1)
    pulses = np.asarray(nk.ppg_findpeaks(nk.ppg_clean(ppg, sampling_rate=SFREQ), sampling_rate=SFREQ)["PPG_Peaks"])
    fake_r = pulses - int(0.25 * SFREQ)       # an R-peak 250 ms before every pulse wave
    out = rpeaks.ppg_crosscheck(ppg, fake_r[fake_r > 0], SFREQ)
    assert out["rr_with_one_pulse_frac"] == 1.0


def test_qrs_lock_flags_events_on_the_wrong_wave(synthetic_ecg):
    peaks, _ = rpeaks.detect_rpeaks_neurokit(synthetic_ecg, SFREQ)
    good = rpeaks.qrs_lock_summary(synthetic_ecg, peaks, SFREQ, tol_ms=30)
    assert good["peaks_at_qrs_frac"] == 1.0
    shifted = peaks - int(0.13 * SFREQ)          # events 130 ms before every R-peak
    bad = rpeaks.qrs_lock_summary(synthetic_ecg, shifted, SFREQ, tol_ms=30)
    assert bad["peaks_at_qrs_frac"] == 0.0
    # the steepest slope sits on the flank of the R-wave, a few ms from its peak, so compare the shift
    assert bad["peak_to_qrs_median_ms"] - good["peak_to_qrs_median_ms"] == pytest.approx(130, abs=4)
    # the shifted series still has perfectly plausible inter-beat intervals
    assert rpeaks.ibi_summary(shifted, SFREQ, 400, 1500)["bad_ibi_frac"] == 0

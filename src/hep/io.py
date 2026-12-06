"""Load EEG and ECG for both datasets and return one MNE ``Raw`` per recording."""
from __future__ import annotations

import shutil
import tempfile
import warnings
from pathlib import Path

import mne
import numpy as np


def _read_eeglab(path) -> mne.io.BaseRaw:
    with warnings.catch_warnings():
        # pymatreader warns about MATLAB objects in the EEGLAB header; the data are unaffected.
        warnings.simplefilter("ignore")
        return mne.io.read_raw_eeglab(path, preload=True, verbose="ERROR")


def _same_annotations(a: mne.io.BaseRaw, b: mne.io.BaseRaw) -> bool:
    return (len(a.annotations) == len(b.annotations)
            and np.allclose(a.annotations.onset, b.annotations.onset)
            and np.allclose(a.annotations.duration, b.annotations.duration)
            and list(a.annotations.description) == list(b.annotations.description))


def load_ds003838(data_root, subject: str, task: str = "rest"):
    """Dataset A: merge the separate EEG and ECG files of one participant.

    Returns ``(raw, checks)``. ``raw`` holds the 63 EEG channels (online reference FCz,
    which is therefore not a channel), ``PPG`` (type misc) and ``ECG`` (type ecg).
    ``checks`` records whether the two files agree in sample count, sampling rate and
    events. A mismatch raises, because the files could then not be merged sample by sample.
    """
    root = Path(data_root) / "ds003838" / subject
    eeg = _read_eeglab(root / "eeg" / f"{subject}_task-{task}_eeg.set")
    ecg = _read_eeglab(root / "ecg" / f"{subject}_task-{task}_ecg.set")
    checks = {
        "n_samples_eeg": eeg.n_times,
        "n_samples_ecg": ecg.n_times,
        "same_n_samples": eeg.n_times == ecg.n_times,
        "same_sfreq": eeg.info["sfreq"] == ecg.info["sfreq"],
        "same_events": _same_annotations(eeg, ecg),
    }
    if not (checks["same_n_samples"] and checks["same_sfreq"]):
        raise ValueError(f"{subject}: EEG and ECG files differ: {checks}")
    ecg.set_channel_types({"ECG": "ecg", "PPG": "misc"})
    eeg.add_channels([ecg], force_update_info=True)
    return eeg, checks


def load_liu2024(data_root, session: int) -> mne.io.BaseRaw:
    """Dataset B: one session of ``EEG_Filtered_Data`` (0.5-70 Hz, 500 Hz, reference FCz).

    The file holds 32 EEG channels plus ``HEOG``, ``VEOG`` and ``EKG``. The ECG is thus
    already inside the EEG file, on the same sample clock.
    """
    path = Path(data_root) / "liu2024" / "EEG" / "EEG_Filtered_Data" / f"D_{session:02d}.set"
    raw = _read_eeglab(path)
    raw.set_channel_types({"HEOG": "eog", "VEOG": "eog", "EKG": "ecg"})
    return raw


def load_liu2024_raw_ecg(data_root, session: int) -> mne.io.BaseRaw:
    """Dataset B: the separate raw ECG file (EDF without a file extension)."""
    src = Path(data_root) / "liu2024" / "ECG" / "ECG_rawData" / f"ECG_{session:02d}"
    with tempfile.TemporaryDirectory() as tmp:
        # MNE selects the reader by extension, so read from a temporary copy named *.edf.
        dst = Path(tmp) / f"{src.name}.edf"
        shutil.copy(src, dst)
        return mne.io.read_raw_edf(dst, preload=True, verbose="ERROR")

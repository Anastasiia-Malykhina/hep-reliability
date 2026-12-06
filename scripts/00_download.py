#!/usr/bin/env python
"""Stage 0 downloads: a small, explicit subset of both datasets into data/ (gitignored).

Dataset A: rest EEG + ECG for the five participants in config.yaml (about 300 MB).
Dataset B: three sessions plus all small files (about 170 MB on disk).

Usage:  python scripts/00_download.py
"""
from pathlib import Path

import yaml

from hep import download

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    cfg = yaml.safe_load((ROOT / "config.yaml").read_text())
    data_root = ROOT / cfg["paths"]["data"]
    gitignore = (ROOT / ".gitignore").read_text().splitlines()
    assert "data/" in gitignore and "derivatives/" in gitignore, "data/ and derivatives/ must be gitignored"

    a = cfg["dataset_a"]
    for subject in a["stage0_subjects"]:
        files = download.download_ds003838(a["s3_base"], a["name"], subject, data_root)
        print(f"{subject}: {len(files)} files, {sum(s for _, s in files) / 1e6:.1f} MB")

    b = cfg["dataset_b"]
    url, size, license_name = download.figshare_file(b["figshare_article_id"])
    targets, fetched = download.download_liu2024(url, size, b["stage0_sessions"], data_root, b["name"])
    print(f"dataset B ({license_name}): {len(targets)} files present, {fetched / 1e6:.0f} MB fetched in this run")


if __name__ == "__main__":
    main()

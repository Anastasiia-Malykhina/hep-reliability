"""Selective downloads. Nothing here ever fetches a whole dataset."""
from __future__ import annotations

import io
import re
import time
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter

S3_CERT_NAME = "s3.amazonaws.com"


class _DottedBucketAdapter(HTTPAdapter):
    """TLS adapter for S3 buckets whose name contains a dot (here: ``openneuro.org``).

    ``openneuro.org.s3.amazonaws.com`` cannot match the ``*.s3.amazonaws.com`` wildcard
    certificate, because a wildcard covers one label only. The certificate chain is still
    validated in full; the only change is that the certificate must be valid for
    ``s3.amazonaws.com`` instead of the bucket hostname.
    """

    def init_poolmanager(self, *args, **kwargs):
        kwargs["assert_hostname"] = S3_CERT_NAME
        return super().init_poolmanager(*args, **kwargs)

    def proxy_manager_for(self, proxy, **kwargs):
        kwargs["assert_hostname"] = S3_CERT_NAME
        return super().proxy_manager_for(proxy, **kwargs)


def s3_session(base_url: str) -> requests.Session:
    session = requests.Session()
    session.mount(base_url, _DottedBucketAdapter())
    return session


def list_s3(session: requests.Session, base_url: str, prefix: str) -> list[tuple[str, int]]:
    """Return (key, size in bytes) for every object under ``prefix``."""
    out, token = [], None
    while True:
        params = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
        if token:
            params["continuation-token"] = token
        r = session.get(base_url, params=params, timeout=60)
        r.raise_for_status()
        out += [(k, int(s)) for k, s in re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>", r.text)]
        m = re.search(r"<NextContinuationToken>([^<]+)</NextContinuationToken>", r.text)
        if not m:
            return out
        token = m.group(1)


def download_ds003838(base_url, dataset, subject, data_root, task="rest", modalities=("eeg", "ecg")):
    """Download one participant's files for one task and the given modalities only."""
    session = s3_session(base_url)
    keys = list_s3(session, base_url, f"{dataset}/{subject}/")
    wanted = [(k, s) for k, s in keys
              if f"task-{task}_" in k and any(f"/{m}/" in k for m in modalities)]
    if not wanted:
        raise FileNotFoundError(f"no {task} files found for {subject}")
    for key, size in wanted:
        dst = Path(data_root) / key
        dst.parent.mkdir(parents=True, exist_ok=True)
        if dst.exists() and dst.stat().st_size == size:
            continue
        with session.get(base_url + key, stream=True, timeout=300) as r:
            r.raise_for_status()
            with open(dst, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
        if dst.stat().st_size != size:
            raise IOError(f"{key}: got {dst.stat().st_size} bytes, expected {size}")
    return wanted


class HTTPRangeFile(io.RawIOBase):
    """Read-only, seekable view of a remote file through HTTP Range requests.

    Lets py7zr read the index of a remote archive and decompress selected members
    while fetching only the byte ranges it touches.
    """

    def __init__(self, url: str, size: int, block: int = 4 << 20, max_blocks: int = 64):
        self.url, self.size, self.block, self.max_blocks = url, size, block, max_blocks
        self.pos, self.bytes_fetched = 0, 0
        self._cache: dict[int, bytes] = {}
        self._session = requests.Session()

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = {0: offset, 1: self.pos + offset, 2: self.size + offset}[whence]
        return self.pos

    def _block(self, i: int) -> bytes:
        if i not in self._cache:
            start = i * self.block
            end = min(start + self.block, self.size) - 1
            for attempt in range(5):
                r = self._session.get(self.url, headers={"Range": f"bytes={start}-{end}"}, timeout=120)
                if r.status_code == 206 and len(r.content) == end - start + 1:
                    break
                time.sleep(1 + attempt)
            else:
                raise IOError(f"range request {start}-{end} failed with status {r.status_code}")
            self._cache[i] = r.content
            self.bytes_fetched += len(r.content)
            if len(self._cache) > self.max_blocks:
                self._cache.pop(next(iter(self._cache)))
        return self._cache[i]

    def read(self, n=-1):
        if n < 0:
            n = self.size - self.pos
        n = min(n, self.size - self.pos)
        out = bytearray()
        while n > 0:
            i, offset = divmod(self.pos, self.block)
            chunk = self._block(i)[offset:offset + n]
            out += chunk
            self.pos += len(chunk)
            n -= len(chunk)
        return bytes(out)


def figshare_file(article_id: int) -> tuple[str, int, str]:
    """Return (download URL, size in bytes, license name) of the single file of a figshare article."""
    meta = requests.get(f"https://api.figshare.com/v2/articles/{article_id}", timeout=60).json()
    if len(meta["files"]) != 1:
        raise ValueError(f"expected one file, found {len(meta['files'])}")
    return meta["files"][0]["download_url"], int(meta["files"][0]["size"]), meta["license"]["name"]


def download_liu2024(archive_url, archive_bytes, sessions, data_root, name="liu2024"):
    """Extract selected sessions from the remote 7z archive of Liu et al. (2024).

    Always extracted (small, 91 MB together): all 60 raw ECG files, the 60 ``.set``
    headers of ``EEG_Filtered_Data``, the README, the participant sheet and the
    authors' preprocessing script. For each requested session the 25 MB ``.fdt``
    signal file is added.

    The archive is compressed in 7 solid blocks, so reading one file means
    decompressing its block from the start. Sessions 1-9 sit in the first block.
    """
    import py7zr

    remote = HTTPRangeFile(archive_url, archive_bytes)
    archive = py7zr.SevenZipFile(remote, "r")
    names = [f.filename for f in archive.list() if not f.is_directory]
    targets = [n for n in names if n.startswith("ECG/ECG_rawData/")]
    targets += [n for n in names if n.startswith("EEG/EEG_Filtered_Data/") and n.endswith(".set")]
    targets += [n for n in names if "/" not in n] + ["EEG/preprocessing.m"]
    targets += [f"EEG/EEG_Filtered_Data/D_{s:02d}.fdt" for s in sessions]
    dest = Path(data_root) / name
    todo = [t for t in targets if not (dest / t).exists()]
    if todo:
        dest.mkdir(parents=True, exist_ok=True)
        archive.extract(path=str(dest), targets=todo)
    missing = [t for t in targets if not (dest / t).exists()]
    if missing:
        raise FileNotFoundError(f"not extracted: {missing}")
    return targets, remote.bytes_fetched

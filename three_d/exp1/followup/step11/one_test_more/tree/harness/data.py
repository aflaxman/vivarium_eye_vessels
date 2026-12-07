"""What the harness reads of the cache: scans, truth files and pictures, as arrays.

A file of a test eye (6007, 6008) is handed out for the purpose ``score`` only, and only
in a process whose role is ``score`` (``places.guard``) and that the queue started as one
of its jobs: the test eyes are read by step 9 of the queue and by nothing else (amendment
A14). numpy alone; no PyTorch and no instrument.
"""

from __future__ import annotations

import csv
import io
import json
import zipfile
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

import places

SHAPE = (places.SAMPLES, places.A_SCANS, places.A_SCANS)
BOOLEAN = ("both", "shown", "under", "label_lumen", "label_large", "label_capillary")


def allowed(field: int, purpose: str) -> None:
    """Raise ``PermissionError`` where a field may not be read for this purpose."""
    if purpose not in ("train", "threshold", "score"):
        raise ValueError(f"A purpose is train, threshold or score; got {purpose!r}.")
    if field in places.EYES_TEST and (
        purpose != "score" or places.ROLE != "score" or not places.is_a_job_of_the_queue()
    ):
        raise PermissionError(
            f"Field {field} is a test eye: it is read for scoring, by a process of the role "
            f"'score' that the queue started as its step 9 (this one: purpose {purpose!r}, "
            f"role {places.ROLE!r}, a job of the queue: {places.is_a_job_of_the_queue()})."
        )


def volume(field: int, family: str, q: int, purpose: str) -> dict[str, Any]:
    """One scan: ``volume`` (bytes, (16, 304, 304)), ``tail`` (the tail label, truth
    values) and ``physics`` (what was drawn for the scan)."""
    allowed(field, purpose)
    with np.load(places.volume_path(field, family, q), allow_pickle=False) as held:
        bits = np.unpackbits(held["tail_bits"])[: int(np.prod(SHAPE))]
        return {
            "volume": held["volume"],
            "tail": bits.reshape(SHAPE).astype(bool),
            "physics": json.loads(str(held["physics"])),
        }


@lru_cache(maxsize=16)
def _truth(path: str) -> dict[str, np.ndarray]:
    with np.load(path, allow_pickle=False) as held:
        found = {name: held[name] for name in held.files}
    for name in BOOLEAN:
        found[name] = found[name].astype(bool)
    return found


def truth(field: int, purpose: str) -> dict[str, np.ndarray]:
    """The truth arrays of a field (protocol, 12.4), by their names."""
    allowed(field, purpose)
    return _truth(str(places.truth_path(field)))


def picture(field: int, q: int, purpose: str) -> np.ndarray:
    """The instrument's own picture of the slab ``all`` of a scan, bytes (304, 304)."""
    allowed(field, purpose)
    return np.load(places.picture_path(field, q), allow_pickle=False)


def projection(volume_bytes: np.ndarray) -> np.ndarray:
    """The largest value over the 16 samples: what the reference 2D-V sees."""
    return volume_bytes.max(axis=0)


def index() -> dict[str, dict[str, str]]:
    """The rows of the cache's index by the name of their file."""
    with open(places.cache_root() / "index.csv", newline="") as handle:
        return {row["file"]: row for row in csv.DictReader(handle)}


def save_npz(path: str | Path, arrays: dict[str, np.ndarray]) -> None:
    """A compressed .npz file without a time in it: the same arrays give the same bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for name, array in arrays.items():
            entry = io.BytesIO()
            np.lib.format.write_array(entry, np.asanyarray(array), allow_pickle=False)
            info = zipfile.ZipInfo(name + ".npy", date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, entry.getvalue())
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(buffer.getvalue())


def save_answers(path: str | Path, answer: dict[str, np.ndarray]) -> None:
    """The marks of one volume as packed bits, compressed (protocol, 12.7)."""
    save_npz(
        path,
        {name: np.packbits(np.asarray(marks, dtype=bool)) for name, marks in answer.items()},
    )


def load_answers(path: str | Path) -> dict[str, np.ndarray]:
    plane = SHAPE[1] * SHAPE[2]
    found = {}
    with np.load(path, allow_pickle=False) as held:
        for name in held.files:
            bits = np.unpackbits(held[name])
            if len(bits) >= SHAPE[0] * plane:
                found[name] = bits[: SHAPE[0] * plane].reshape(SHAPE).astype(bool)
            else:
                found[name] = bits[:plane].reshape(SHAPE[1:]).astype(bool)
    return found

"""One door for a scan with its truth: the signal volume of ``volumes.py`` and the truth
arrays of the field on the same grid.

    made, truth = scan(prefix, "random", 0)
    save(made, truth, path)                 # one compact .npz for the harness

The volume maker itself imports nothing of the truth (check C5 of the protocol), so the
two are joined here and nowhere else. The truth of a field is read from
``truth/arrays/field{e}.npz`` where that file exists (protocol, 12.4); where it does not,
it is drawn by the truth raster (``field_truth.arrays``). Either way it is made once and
kept with the opened eye.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

import volumes

TRUTH_ARRAYS = Path(__file__).resolve().parents[1] / "truth" / "arrays"


def truth_of(eye: volumes.Eye, arrays: str | Path | None = None) -> dict[str, np.ndarray]:
    """The truth arrays of an opened field (protocol, 12.4), by their names.

    ``arrays`` is the directory of the truth files, by default ``truth/arrays``. A file
    whose ``shown`` is not what the instrument's cells give this field raises
    ``ValueError``: it was made for another field or by another rule."""

    def make() -> dict[str, np.ndarray]:
        could = volumes.shown(eye)
        path = Path(TRUTH_ARRAYS if arrays is None else arrays) / f"field{eye.field}.npz"
        if not path.exists():
            import field_truth

            return field_truth.arrays(eye.scene, could)
        with np.load(path, allow_pickle=False) as held:
            truth = {name: held[name] for name in held.files}
        if not np.array_equal(truth["shown"], could):
            raise ValueError(
                f"{path} holds another 'shown' than the instrument's cells give field "
                f"{eye.field}: the file is not the truth of this field."
            )
        return truth

    return eye.once("truth", make)


def scan(
    eye: volumes.Eye | str | Path, family: str, q: int, field: int | None = None
) -> tuple[volumes.Scan, dict[str, np.ndarray]]:
    """Scan ``q`` of an eye in a family, and the truth of its field."""
    if not isinstance(eye, volumes.Eye):
        eye = volumes.open_eye(eye, field)
    return volumes.scan(eye, family, q), truth_of(eye)


def save(made: volumes.Scan, truth: dict[str, np.ndarray], path: str | Path) -> str:
    """Write a scan with its truth as one compact .npz file: the arrays of the volume
    file (``volume``, ``tail_bits``, ``physics``), ``shown_bits`` and the truth arrays
    under their names with ``truth_`` before them. Returns the SHA-256 of the file."""
    arrays: dict[str, np.ndarray] = {
        "volume": made.volume,
        "tail_bits": np.packbits(made.tail_label),
        "physics": np.array(json.dumps(made.physics, sort_keys=True)),
        "shown_bits": np.packbits(made.shown),
    }
    for name, array in truth.items():
        arrays["truth_" + name] = array
    data = volumes.npz_bytes(arrays)
    Path(path).write_bytes(data)
    return hashlib.sha256(data).hexdigest()

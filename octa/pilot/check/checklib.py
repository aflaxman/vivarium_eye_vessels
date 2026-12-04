"""Shared by the scripts of the check: where the sets are, how a sample is read, small tools.

Nothing here imports the colleague's code or a prototype: the check reads the stored files with code
of its own (numpy, scipy, Pillow, scikit-image).
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
PILOT = OCTA / "pilot"
SETS = PILOT / "sets"
CHECK = PILOT / "check"
OUT = CHECK / "out"
SHEETS = CHECK / "sheets"  # no ROSE image may be written here
RESTRICTED_SHEETS = OCTA / "restricted" / "_sheets" / "pilot"  # the only place for a picture that shows ROSE
RECORDS = PILOT / "work" / "records"
EVAL_CODE = OCTA / "eval" / "code"  # read only

PIXELS = 304
UM = 3000.0 / PIXELS  # 9.868 um per pixel
NETWORKS = ("mesh", "units", "growth", "trees", "meshnotwigs")
INSTRUMENTS = ("physics", "export")
SVC_LABELS = ("all", "large", "thick", "thin")
SEEDS = tuple(range(6001, 6033))
ACQUISITIONS = 4
NAME = re.compile(r"^e(\d{4})_a(\d)$")


def set_names() -> list[str]:
    return sorted(p.name for p in SETS.iterdir() if p.is_dir())


def parts(name: str) -> tuple[str, str, str]:
    network, instrument, slab = name.split("_")
    return network, instrument, slab


def labels_of(name: str) -> tuple[str, ...]:
    return SVC_LABELS if name.endswith("_svc") else ("thin",)


def ids(name: str) -> list[str]:
    return sorted(p.stem for p in (SETS / name / "images").glob("*.png"))


def seed_of(sample: str) -> int:
    return int(NAME.match(sample).group(1))


def acquisition_of(sample: str) -> int:
    return int(NAME.match(sample).group(2))


def image(name: str, sample: str) -> np.ndarray:
    """The stored picture as float grey 0..255."""
    return np.asarray(Image.open(SETS / name / "images" / f"{sample}.png").convert("L"), dtype=np.float64)


def label(name: str, kind: str, sample: str) -> np.ndarray:
    """The stored label as the harness reads it: vessel where the value is above 127."""
    return np.asarray(Image.open(SETS / name / "labels" / kind / f"{sample}.png").convert("L")) > 127


def record(name: str, sample: str) -> dict:
    network, instrument, _ = parts(name)
    return json.loads((RECORDS / f"render_{instrument}_{network}_{sample}.json").read_text())


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, indent=1, default=_plain) + "\n")
    os.replace(tmp, path)


def _plain(value: object) -> object:
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.bool_):
        return bool(value)
    return str(value)


def line_length_px(lines: np.ndarray) -> float:
    """Length of a one-pixel-wide pattern in pixels: every pair of 4-neighbours counts 1, every pair of
    diagonal neighbours counts sqrt(2) unless the two are already joined through a shared 4-neighbour."""
    a = np.asarray(lines, bool)
    straight = int((a[:, 1:] & a[:, :-1]).sum()) + int((a[1:, :] & a[:-1, :]).sum())
    down_right = a[1:, 1:] & a[:-1, :-1] & ~a[1:, :-1] & ~a[:-1, 1:]
    down_left = a[1:, :-1] & a[:-1, 1:] & ~a[1:, 1:] & ~a[:-1, :-1]
    return float(straight + np.sqrt(2.0) * (int(down_right.sum()) + int(down_left.sum())))


def mm_per_mm2(length_px: float, pixels: int, um: float = UM) -> float:
    """mm of line per mm2 of picture."""
    return length_px * (um / 1000.0) / (pixels * (um / 1000.0) ** 2)

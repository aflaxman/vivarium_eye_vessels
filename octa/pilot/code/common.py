"""What every stage of the pilot shares: where things are, which eyes, which acquisitions, how a
sample is named, and small tools (atomic writes, a log line, peak memory).

Nothing here imports a prototype, so the stages that must run with ``python -I`` can use it too.
"""

from __future__ import annotations

import json
import os
import resource
import time
from pathlib import Path

import numpy as np

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
PILOT = OCTA / "pilot"
CODE = PILOT / "code"
PROTO = CODE / "proto"  # the copies of the five prototypes (sha256 at the copy: proto_sha256_at_copy.txt)
WORK = PILOT / "work"  # eyes, networks, records of the runs; can be deleted when the sets are made
EYES = WORK / "eyes"
NETWORKS = WORK / "networks"
RECORDS = WORK / "records"
LOGS = WORK / "logs"
SETS = PILOT / "sets"
SHEETS = PILOT / "sheets"
RESTRICTED_SHEETS = OCTA / "restricted" / "_sheets" / "pilot"  # the only place for a picture that shows ROSE

SEEDS = tuple(range(6001, 6033))  # 32 eyes that nobody has used
ACQUISITIONS = 4  # randomised acquisitions per eye
CENTRE = (0.0, 0.0)  # the fovea
SIDE_MM = 3.0
PIXELS = 304
PIXEL_UM = 1000.0 * SIDE_MM / PIXELS  # 9.868
TWIG_UM = 12.0  # ablation b: the node table without twigs thinner than this

# capillary designs as the networks are called here; "trees" and "meshnotwigs" are the ablations
DESIGNS = ("mesh", "units", "growth")
NETWORK_NAMES = ("mesh", "units", "growth", "trees", "meshnotwigs")
INSTRUMENTS = ("physics", "export")
# which instrument renders which network (ablation b: the thin-volume instrument only)
COMBINATIONS = tuple((n, i) for n in NETWORK_NAMES for i in INSTRUMENTS if not (n == "meshnotwigs" and i == "export"))
SLABS = ("svc", "dvc")
SVC_LABELS = ("all", "large", "thick", "thin")
DVC_LABELS = ("thin",)


def mirrored(seed: int) -> bool:
    """Every second eye is shown as the other eye (picture and labels flipped left to right)."""
    return seed % 2 == 0


def sample_id(seed: int, acquisition: int) -> str:
    """Sorting by name keeps an eye together; the last tenth of 128 names (12) are eyes 6030 to 6032."""
    return f"e{seed}_a{acquisition}"


def acquisition_seed(seed: int, acquisition: int) -> int:
    """Seed of the sampler and of the noise of one acquisition: the same for every design and
    both instruments, different for every eye and acquisition."""
    return 10 * seed + acquisition


def set_name(network: str, instrument: str, slab: str) -> str:
    return f"{network}_{instrument}_{slab}"


def network_prefix(network: str, seed: int) -> Path:
    return NETWORKS / network / f"e{seed}"


def peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def cpu_s() -> float:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


def say(*parts: object) -> None:
    print(time.strftime("%H:%M:%S"), *parts, flush=True)


def write_json(path: Path, record: dict) -> None:
    """Written whole or not at all, so that a restart never leaves half a record."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(record, indent=1, default=_plain) + "\n")
    os.replace(tmp, path)


def _plain(value: object) -> object:
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.bool_):
        return bool(value)
    return str(value)


def save_png(path: Path, array: np.ndarray) -> None:
    """An 8-bit grey PNG, written whole or not at all. Masks are stored as 0 and 255."""
    from PIL import Image

    if array.dtype == bool:
        array = array.astype(np.uint8) * 255
    if array.dtype != np.uint8:
        raise ValueError(f"{path}: expected uint8 or bool, got {array.dtype}")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    Image.fromarray(array).save(tmp, format="PNG", optimize=True)  # two-dimensional uint8: an 8-bit grey picture
    os.replace(tmp, path)

"""What every stage of the round 2 sets shares: where things are, which designs, eyes, forms and
slabs, how a sample and a set are named, and small tools (atomic writes, a log line, the load rule).

Nothing here imports a prototype, the renderer or the harness, so every stage can use it, also those
that run with ``python -I``.

A FORM is a name. The renderer has two of its own ("loss", "all"); a further one is added by name in
forms.py and passed with ``--forms``; nothing else in this folder knows the names.
"""

from __future__ import annotations

import hashlib
import json
import os
import resource
import time
from pathlib import Path

import numpy as np

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
OCTA = SCRATCH / "octa"
HOME = OCTA / "round2" / "judging" / "sets"  # everything of this task is written under here
CODE = HOME / "code"
WORK = HOME / "work"
EYES = WORK / "eyes"  # grown eyes, shared by the four prototypes (their grow.CACHE is pointed here)
NETWORKS = WORK / "networks"  # built networks; each is deleted when its pictures and labels are made
RECORDS = WORK / "records"  # one JSON per eye, build and render: from these a network can be built again
KEPT = WORK / "kept"  # per network: the wide vessels' pieces and the noise-free pictures (for label rules set later)
LOGS = WORK / "logs"
SHEETS = HOME / "sheets"
RESTRICTED_SHEETS = OCTA / "restricted" / "_sheets" / "round2_judging"  # the only place for a picture that shows ROSE

RENDER = OCTA / "round2" / "judging" / "render"  # the renderer, used as it is
PILOT_CODE = OCTA / "pilot" / "code"  # label_rules.py is imported from here as it stands
ENGINE = SCRATCH / "wt" / "engine_pin" / "src"  # the pinned copy of the engine that the prototypes run on
KIT = OCTA / "design" / "kit"
MEASURE_CODE = OCTA / "design" / "judging_instrument" / "measure_code"
EVAL = OCTA / "eval"
EVAL_PY = EVAL / "venv" / "bin" / "python"

# design -> the prototype's folder and the margin with which its own driver builds a 3 mm field
DESIGNS = {
    "units": dict(proto=OCTA / "design" / "units" / "proto", margin=0.6, source="round 1, make_networks.py (MARGIN = 0.6)"),
    "lobules": dict(proto=OCTA / "round2" / "lobules" / "proto", margin=0.4, source="round 2, proto/README.txt and make_one.py (margin 0.4)"),
    "sprouts": dict(proto=OCTA / "round2" / "sprouts" / "proto", margin=0.4, source="round 2, proto/README.txt and make_networks.py (margin 0.4)"),
    "fitted": dict(proto=OCTA / "round2" / "fitted" / "proto", margin=0.6, source="round 2, proto/README.txt and make_networks.py (MARGIN = 0.6)"),
}
SEEDS = tuple(range(6301, 6325))  # 24 eyes that nobody has used
CENTRE = (0.0, 0.0)  # the fovea
SIDE_MM = 3.0
DEVICE = "angiovue_3mm"  # the renderer's device: 304 px at 9.87 um
PIXELS = 304
PIXEL_UM = 1000.0 * SIDE_MM / PIXELS
FORMS = ("loss", "all")  # the two forms of the renderer; a third is added by name (forms.py)
# set suffix -> (the renderer's slab, "slab" of the harness's meta.json, label folders)
SLABS = {
    "svc": dict(render="superficial", harness="svc", labels=("all", "large", "thick", "thin")),
    "inner": dict(render="all", harness="inner_retina", labels=("large",)),
    "dvc": dict(render="deep", harness="dvc", labels=("thin",)),
}
HARNESS_DEVICE = "optovue_rtvue_xr"


def acquisitions_of(seed: int) -> tuple[int, ...]:
    """Noise seeds (acquisitions) of an eye. Four per eye, but for two eyes: the harness takes the last
    96 // 10 = 9 sorted names for the threshold, and with four pictures of every eye those would be two
    eyes and one picture of a third. Eye 6322 has three and eye 6324 five, so that the last nine names are
    exactly eyes 6323 and 6324 and a set still holds 96 pictures."""
    if seed == 6322:
        return (0, 1, 2)
    if seed == 6324:
        return (0, 1, 2, 3, 4)
    return (0, 1, 2, 3)


def mirrored(seed: int) -> bool:
    """Every second eye is shown as the other eye (picture and labels flipped left to right), as in the pilot."""
    return seed % 2 == 0


def sample_id(seed: int, acquisition: int) -> str:
    return f"e{seed}_a{acquisition}"


def noise_seed(seed: int, acquisition: int) -> int:
    """Noise seed of one acquisition: the same for every design and form (the pilot's rule)."""
    return 10 * seed + acquisition


def set_name(design: str, form: str, slab: str) -> str:
    return f"r2_{design}_{form}_{slab}"


def set_dir(design: str, form: str, slab: str) -> Path:
    return HOME / set_name(design, form, slab)


def network_prefix(design: str, seed: int) -> Path:
    return NETWORKS / design / f"e{seed}"


def all_samples() -> list[str]:
    return [sample_id(seed, a) for seed in SEEDS for a in acquisitions_of(seed)]


# ----------------------------------------------------------------------------- small tools


def peak_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


def cpu_s() -> float:
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return usage.ru_utime + usage.ru_stime


def say(*parts: object) -> None:
    print(time.strftime("%H:%M:%S", time.gmtime()), *parts, flush=True)


PAUSE = WORK / "PAUSE"  # while this file exists the queue starts nothing new (so that another job of this task can run alone)


def wait_for_load(limit: float = 4.0, pause_s: float = 10.0, what: str = "", pause_file: bool = True) -> float:
    """The rules of the machine: nothing heavy is started while the load average is above 4, and this task
    runs one process at a time: while work/PAUSE exists the queue waits (pause_file). Returns the seconds
    waited."""
    waited = 0.0
    while (pause_file and PAUSE.exists()) or os.getloadavg()[0] > limit:
        if waited == 0.0:
            say(f"load {os.getloadavg()[0]:.1f}" + (", paused by work/PAUSE" if pause_file and PAUSE.exists() else f" above {limit:g}") + ": waiting", what)
        time.sleep(pause_s if not (pause_file and PAUSE.exists()) else 5.0)
        waited += pause_s if not (pause_file and PAUSE.exists()) else 5.0
    if waited:
        say(f"load {os.getloadavg()[0]:.1f}: going on after {waited:.0f} s", what)
    return waited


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
    Image.fromarray(array).save(tmp, format="PNG", optimize=True)
    os.replace(tmp, path)


def read_png(path: Path) -> np.ndarray:
    from PIL import Image

    return np.asarray(Image.open(path))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sha256_arrays(*arrays: np.ndarray) -> str:
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode())
        h.update(str(a.shape).encode())
        h.update(a.tobytes())
    return h.hexdigest()

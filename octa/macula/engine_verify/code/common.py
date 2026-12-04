"""Shared definitions of the verification (engine_verify): the eyes, the best variant's parameters as the
study's own file gives them, and a digest of everything a growth state and a node table hold.

Nothing here is taken from the study's scripts.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
HERE = S / "octa/macula/engine_verify"
STUDY = S / "octa/macula/engine"
PIN = S / "wt/engine_pin"
WORK = HERE / "work"

# the coarse plexus of tests/test_retina_engine.py (COARSE_PLEXUS)
COARSE = {"h": 0.4, "h_macula": 0.3, "h_coarse": 1.0}

# key -> (seed, parameters of the growth engine that make this eye)
EYES: dict[str, tuple[int, dict[str, Any]]] = {
    "11c": (11, COARSE),  # THE_EYE_OF_THE_SEED of the tests
    "11": (11, {}),  # THE_DEFAULT_EYE_OF_THE_SEED
    "103": (103, {}),  # an eye in which a vein leaves a shared edge when development closes
    "2001": (2001, {}),
    "6001": (6001, {}),
    "6003": (6003, {}),
    "7009": (7009, {}),  # smallest planned avascular zone of the seeds 7001 to 7020 (0.330 mm)
    "7008": (7008, {}),  # largest (0.534 mm)
    "204c": (204, COARSE),  # coarse eyes of the tests in which a shared edge is left
    "68c": (68, COARSE),
    "6002": (6002, {}),
    "0": (0, {}),  # the smallest seed there is
    # development ended by max_steps (an unfinished eye; _finish runs all the same)
    "11c_cut": (11, {**COARSE, "max_steps": 60}),
    "6004": (6004, {}),
    "6005": (6005, {}),
    "6006": (6006, {}),
    "6007": (6007, {}),
    "6008": (6008, {}),
}
TWELVE = ["11c", "11", "103", "2001", "6001", "6003", "7009", "7008", "204c", "68c", "6002", "0"]
MACULA_EYES = ["6001", "6002", "6003", "6004", "6005", "6006", "6007", "6008"]


def best_variant() -> dict[str, Any]:
    """The parameters of the study's best variant, read from the study's own file."""
    variant = json.loads((STUDY / "variants/ref40_f15_tm1_nt_hold.json").read_text())
    assert variant["geometry"] == {}, variant
    return dict(variant["plexus"])


def _hash(*parts: bytes) -> str:
    h = hashlib.sha256()
    for part in parts:
        h.update(part)
    return h.hexdigest()[:40]


def digest(obj: Any, path: str = "", out: dict[str, str] | None = None) -> dict[str, str]:
    """Flat map path -> digest of every leaf of a nested structure: arrays by type, shape and bytes,
    floats by their hexadecimal form, a random generator by its whole state."""
    if out is None:
        out = {}
    if isinstance(obj, pd.DataFrame):
        digest(np.asarray(obj.index), path + "/@index", out)
        out[path + "/@columns"] = "s:" + ",".join(map(str, obj.columns))
        for column in obj.columns:
            digest(obj[column].to_numpy(), f"{path}/{column}", out)
        digest(dict(obj.attrs), path + "/@attrs", out)
    elif isinstance(obj, np.ndarray):
        if obj.dtype == object:
            digest(obj.tolist(), path + "/@object", out)
        else:
            data = np.ascontiguousarray(obj)
            out[path] = f"nd:{obj.dtype.str}:{obj.shape}:" + _hash(
                obj.dtype.str.encode(), str(obj.shape).encode(), data.tobytes()
            )
    elif isinstance(obj, np.random.Generator):
        text = json.dumps(obj.bit_generator.state, sort_keys=True, default=lambda v: int(v))
        out[path] = "rng:" + _hash(text.encode())
    elif isinstance(obj, dict):
        out[path + "/#keys"] = "k:" + ",".join(sorted(map(str, obj)))
        for key in obj:
            digest(obj[key], f"{path}/{key}", out)
    elif isinstance(obj, (list, tuple)):
        out[path + "/#len"] = f"n:{len(obj)}:{type(obj).__name__}"
        for index, value in enumerate(obj):
            digest(value, f"{path}/{index}", out)
    elif isinstance(obj, (bool, np.bool_)):
        out[path] = f"b:{bool(obj)}"
    elif isinstance(obj, (int, np.integer)):
        out[path] = f"i:{int(obj)}"
    elif isinstance(obj, (float, np.floating)):
        out[path] = "f:" + float(obj).hex()
    elif obj is None or isinstance(obj, str):
        out[path] = "r:" + repr(obj)
    elif hasattr(obj, "__dict__"):
        out[path + "/#type"] = "t:" + type(obj).__name__
        digest(vars(obj), path, out)
    else:
        out[path] = "?:" + type(obj).__name__ + ":" + repr(obj)
    return out

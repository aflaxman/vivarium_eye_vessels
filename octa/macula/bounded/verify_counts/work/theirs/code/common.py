"""Shared definitions of the bounded experiment: paths, the eyes (fixed before anything was run), the
variants as their parameter files give them, and a digest of everything a growth state and a node table hold.

`digest` is the check's (`octa/macula/engine_verify/code/common.py`), copied unchanged.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
HERE = S / "octa/macula/bounded/verify_counts/work/theirs"  # the checker's copy: writes go here
STUDY = S / "octa/macula/engine"
CHECK = S / "octa/macula/engine_verify"
PIN = S / "wt/engine_pin"
WORK = HERE / "work"
VARIANTS = HERE / "variants"

# The eyes, fixed by the task before anything was run.
DEV = [6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008]
JUDGE = list(range(2001, 2013)) + list(range(101, 109)) + [0, 7]
assert len(JUDGE) == 22

# short name of a variant -> its parameter file (variants/NAME.json)
ORDER = ["U", "S", "S0", "Bm", "B0"]
LABEL = {
    "U": "U unchanged",
    "S": "S studied stage",
    "S0": "S0 studied stage, template 0",
    "Bm": "B- bounded, template -1",
    "B0": "B0 bounded, template 0",
    "Bs": "B* bounded with a slack of 0.3",
}


def variant(name: str) -> dict[str, Any]:
    """The parameters of the growth engine of a variant, from its file."""
    spec = json.loads((VARIANTS / f"{name}.json").read_text())
    assert not spec.get("geometry"), spec
    return dict(spec["plexus"])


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

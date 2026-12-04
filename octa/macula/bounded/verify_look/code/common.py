"""Shared definitions of the checker "verify_look": paths, the eyes, the variants, a digest.

`digest` is the earlier check's (octa/macula/engine_verify/code/common.py), which the colleague's build also
copied unchanged; copied here so that my digests can be held against the ones the colleague stored.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import pickle
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

S = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
HERE = S / "octa/macula/bounded/verify_look"
BUILD = S / "octa/macula/bounded/build"
STUDY = S / "octa/macula/engine"
CHECK = S / "octa/macula/engine_verify"
HARNESS = S / "octa/macula/harness"
WORK = HERE / "work"
VARIANTS = HERE / "variants"

# The eyes of the sheets, fixed in log.md before any eye was grown or drawn.
JUDGING_SIX = [2002, 2004, 2008, 2009, 2011, 104]
FRESH_SIX = [3001, 3002, 3003, 3004, 3005, 3006]
EYES = JUDGING_SIX + FRESH_SIX
ORDER = ["U", "S", "Bm", "B0", "Bs"]
TITLE = {"U": "U unchanged", "S": "S studied stage", "Bm": "B- bound, template -1", "B0": "B0 bound, template 0", "Bs": "B* bound, slack 0.3"}


def variant(name: str) -> dict[str, Any]:
    spec = json.loads((VARIANTS / f"{name}.json").read_text())
    assert not spec.get("geometry"), spec
    return dict(spec["plexus"])


def load_nodes(seed: int, name: str) -> pd.DataFrame:
    with gzip.open(WORK / "nodes" / f"{seed}__{name}.pkl.gz", "rb") as handle:
        return pickle.load(handle)


def load_static(seed: int) -> dict[str, np.ndarray]:
    with np.load(WORK / "trees" / f"{seed}__static.npz") as z:
        return {k: z[k] for k in z.files}


def load_trees(seed: int, name: str) -> dict[str, np.ndarray]:
    with np.load(WORK / "trees" / f"{seed}__{name}.npz") as z:
        return {k: z[k] for k in z.files}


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

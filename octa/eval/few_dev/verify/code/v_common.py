"""Shared by the scripts of the independent check (eval/few_dev/verify). Loads no PyTorch and nothing of few_dev/code.

The splits are typed here from protocol section 2 (a fourth statement, beside datasets.SPLITS, eval/splits.json and
fd_guards.FROZEN); the draw is written again from the protocol's sentence (section 4: "a generator seeded with the
CRC-32 of name|k=..|draw=..") and from nothing of the colleagues' code.
"""
from __future__ import annotations

import hashlib
import json
import zlib
from pathlib import Path

import numpy as np

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
EVAL = OCTA / "eval"
FEW = EVAL / "few_dev"
RUNS = FEW / "runs"
VERIFY = FEW / "verify"
OUT = VERIFY / "out"
ADDENDUM = FEW / "addendum.md"
TESTS = ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc")
KS = (1, 5, 20)
DRAWS = (0, 1, 2)
STEPS = {1: 500, 5: 600, 20: 1000}
PRIMARY = {"giarratano": "dice", "octa500_3m": "dice", "rose1_svc": "dice", "rose1_dvc": "cl_f1"}
INITS = {
    "giarratano": ["scratch", "nullcurves", "kreitner", "g1_units_svc", "g1_sprouts_svc"],
    "octa500_3m": ["scratch", "nullcurves", "kreitner", "g1lumen_units_inner", "g1_units_inner"],
    "rose1_svc": ["scratch", "nullcurves", "kreitner", "g1s_units_svc", "r2_units_all_svc"],
    "rose1_dvc": ["scratch", "nullcurves", "kreitner", "g1_units_dvc", "g1old_units_dvc"],
}


def _r(a: int, b: int, w: int = 0) -> list[str]:
    return [str(i).zfill(w) for i in range(a, b + 1)]


# protocol section 2, table: training / validation / test
FILE_NUMBERS = {
    "giarratano": {"train": _r(1, 21), "val": _r(22, 30), "test": _r(31, 55)},
    "octa500_3m": {"train": _r(10301, 10440), "val": _r(10441, 10450), "test": _r(10451, 10500)},
    "rose1_svc": {"train": _r(1, 25, 2), "val": _r(26, 30, 2), "test": _r(1, 9, 2)},
    "rose1_dvc": {"train": _r(1, 25, 2), "val": _r(26, 30, 2), "test": _r(1, 9, 2)},
}


def sids(test: str, part: str) -> list[str]:
    """Identifiers as a sample of the harness carries them (ROSE-1: train_NN for the train folder, test_NN for the test folder)."""
    n = FILE_NUMBERS[test][part]
    if test.startswith("rose1"):
        return [("test_" if part == "test" else "train_") + x for x in n]
    return list(n)


def my_draw(test: str, k: int, draw: int) -> list[str]:
    pool = FILE_NUMBERS[test]["train"]
    seed = zlib.crc32(f"{test}|k={k}|draw={draw}".encode())
    rng = np.random.RandomState(seed)
    return sorted(rng.choice(pool, size=k, replace=False).tolist())


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def plan_block() -> dict:
    text = ADDENDUM.read_text()
    a, b = "<!-- PLAN-JSON-BEGIN -->", "<!-- PLAN-JSON-END -->"
    block = text[text.index(a) + len(a): text.index(b)].strip()
    block = block[block.index("{"): block.rindex("}") + 1]
    return json.loads(block)


def record_name(test: str, k: int, draw: int, init: str) -> str:
    return f"fewdev__{test}__unet__k{k}__d{draw}__{init}"


def zero_name(test: str, init: str) -> str:
    return f"fewdev__zero__{test}__unet__{init}"


def load_records() -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text()) for p in sorted(RUNS.glob("*.json"))}

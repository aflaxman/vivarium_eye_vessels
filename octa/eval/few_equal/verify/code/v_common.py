"""Shared by the checker's scripts of the third few-label experiment. Loads no PyTorch.

Written by the checker; nothing of the colleague's table maker, second computations or answer generator is imported.
What is typed here a second time, from the texts and not from the colleague's code:
  - the splits (protocol, section 2; the first addendum, section 2.1);
  - the few-label draw (the harness's sentence: CRC-32 of "name|k=..|draw=..", NumPy RandomState.choice, sorted);
  - the constants of a cell (first addendum 2.4; third addendum 2.1, 2.2);
  - the rule of a cell (first addendum 4, rules 1 to 4; third addendum 4.1 and 4.7).
Also: a watch on every file that a process opens or lists below the folders of the real sets (an audit hook).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent  # eval/few_equal/verify/code
VERIFY = HERE.parent
EVAL = VERIFY.parent.parent
OCTA = EVAL.parent
BUILD = EVAL / "few_equal" / "build"
RUNS = BUILD / "runs"
FIRST = EVAL / "few_dev"
SECOND = EVAL / "few_rate" / "build"
WEIGHTS = EVAL / "weights"
RUNS_DEV = EVAL / "runs_dev"
OUT = VERIFY / "out"
LOGS = VERIFY / "logs"
THEIRS = VERIFY / "code_theirs"  # byte copies of the colleague's modules (fd_guards.py and fd_machine.py are the first test's files)
PY = EVAL / "venv" / "bin" / "python"

RESTRICTED = OCTA / "restricted"
ROSE1 = RESTRICTED / "rose" / "unpacked" / "ROSE" / "ROSE-1"
GIARRATANO = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
OCTA500_3M = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
OCTA500_6M = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_6M"
REAL_ROOTS = (RESTRICTED, OCTA / "data" / "giarratano_edinburgh", OCTA / "research" / "repos" / "octa-frnet" / "dataset")

ADDENDUM_SHA = "0bbb0227df0e2b64f8dcc6e97d91eaeacb7d30609126f7e50f2cd8149d365c3d"  # as the task text names it
TESTS = ("octa500_3m", "rose1_svc", "giarratano")
KS = (1, 5, 20)
DRAWS = (0, 1, 2)
STEPS = {1: 500, 5: 600, 20: 1000}
RATE = {"fast": 0.002, "slow": 0.0003}
FLOOR = 0.010
WELL_ABOVE = 0.040
GRID = [round(0.05 * i, 2) for i in range(1, 20)]
EXTRA = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]
WIDE = sorted(set(GRID) | set(EXTRA))
TIE = 0.002


def _ids(first: int, last: int, width: int = 0) -> list[str]:
    return [str(i).zfill(width) for i in range(first, last + 1)]


# the splits, typed again from protocol section 2 (file numbers), in the form of the harness's identifiers
SPLIT = {
    "giarratano": {"train": _ids(1, 21), "val": _ids(22, 30), "test": _ids(31, 55)},
    "octa500_3m": {"train": _ids(10301, 10440), "val": _ids(10441, 10450), "test": _ids(10451, 10500)},
    "rose1_svc": {"train": ["train_" + i for i in _ids(1, 25, 2)], "val": ["train_" + i for i in _ids(26, 30, 2)], "test": ["test_" + i for i in _ids(1, 9, 2)]},
}
POOL = {"giarratano": _ids(1, 21), "octa500_3m": _ids(10301, 10440), "rose1_svc": _ids(1, 25, 2)}  # what a draw is taken from (file numbers)

# the starts of the plan: name -> (tag of the simulated set, seed of its pre-training, which training of the set)
STARTS = {
    "octa500_3m": {"nullcurves": ("nullcurves", 0, 1), "nullcurves_t2": ("nullcurves", 1, 2), "kreitner": ("kreitner", 0, 1), "kreitner_t2": ("kreitner", 1, 2),
                   "g1lumen_units_inner": ("g1lumen_units_inner", 0, 1), "g1lumen_units_inner_t2": ("g1lumen_units_inner", 1, 2),
                   "g1_units_inner": ("g1_units_inner", 0, 1), "g1_units_inner_t2": ("g1_units_inner", 1, 2), "kreitnerstroke": ("kreitnerstroke", 0, 1)},
    "rose1_svc": {"nullcurves": ("nullcurves", 0, 1), "kreitner": ("kreitner", 0, 1), "g1s_units_svc": ("g1s_units_svc", 0, 1), "r2_units_all_svc": ("r2_units_all_svc", 0, 1)},
    "giarratano": {"nullcurves": ("nullcurves", 0, 1), "kreitner": ("kreitner", 0, 1), "g1_units_svc": ("g1_units_svc", 0, 1), "g1_sprouts_svc": ("g1_sprouts_svc", 0, 1)},
}
SETS = {
    "octa500_3m": {"nullcurves": ["nullcurves", "nullcurves_t2"], "kreitner": ["kreitner", "kreitner_t2"], "g1lumen_units_inner": ["g1lumen_units_inner", "g1lumen_units_inner_t2"],
                   "g1_units_inner": ["g1_units_inner", "g1_units_inner_t2"], "kreitnerstroke": ["kreitnerstroke"]},
    "rose1_svc": {s: [s] for s in ("nullcurves", "kreitner", "g1s_units_svc", "r2_units_all_svc")},
    "giarratano": {s: [s] for s in ("nullcurves", "kreitner", "g1_units_svc", "g1_sprouts_svc")},
}
PAIRS = {  # third addendum, 4.5, as its sentence lists them
    "octa500_3m": [("g1lumen_units_inner", "kreitner"), ("g1_units_inner", "kreitner"), ("g1lumen_units_inner", "nullcurves"), ("g1_units_inner", "nullcurves"),
                   ("g1lumen_units_inner", "g1_units_inner"), ("kreitner", "nullcurves"), ("kreitnerstroke", "kreitner"), ("g1lumen_units_inner", "kreitnerstroke"),
                   ("g1_units_inner", "kreitnerstroke")],
    "rose1_svc": [("g1s_units_svc", "kreitner"), ("r2_units_all_svc", "kreitner"), ("g1s_units_svc", "nullcurves"), ("r2_units_all_svc", "nullcurves"),
                  ("g1s_units_svc", "r2_units_all_svc"), ("kreitner", "nullcurves")],
    "giarratano": [("g1_units_svc", "kreitner"), ("g1_sprouts_svc", "kreitner"), ("g1_units_svc", "nullcurves"), ("g1_sprouts_svc", "nullcurves"),
                   ("g1_units_svc", "g1_sprouts_svc"), ("kreitner", "nullcurves")],
}


def utc(fmt: str = "%Y-%m-%d %H:%M:%S") -> str:
    return time.strftime(fmt, time.gmtime())


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def my_draw(test: str, k: int, draw: int) -> list[str]:
    """The k training images of a draw, written again from the protocol's sentence (file numbers, sorted as text)."""
    import numpy as np

    pool = POOL[test]
    seed = zlib.crc32(f"{test}|k={k}|draw={draw}".encode())
    return sorted(np.random.RandomState(seed).choice(pool, size=k, replace=False).tolist())


def plan_of(addendum: Path) -> dict:
    text = Path(addendum).read_text()
    block = text.split("<!-- PLAN-JSON-BEGIN -->", 1)[1].split("<!-- PLAN-JSON-END -->", 1)[0].strip()
    if block.startswith("```"):
        block = block.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(block)


def weights_file(test: str, start: str) -> Path:
    tag, seed, _ = STARTS[test][start]
    return WEIGHTS / f"{tag}__{test}__unet__s{seed}.pt"


# ---------------------------------------------------------------------------------------------------------- records

def load_runs(folder: Path = RUNS) -> dict[str, dict]:
    return {p.stem: json.loads(p.read_text()) for p in sorted(Path(folder).glob("*.json"))}


def rows_mean(rows: list[dict], key: str = "dice") -> float:
    return sum(r[key] for r in rows) / len(rows)


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def sd(xs: list[float]) -> float:
    m = mean(xs)
    return (sum((x - m) ** 2 for x in xs) / (len(xs) - 1)) ** 0.5 if len(xs) > 1 else float("nan")


# ------------------------------------------------------------------------------------------------- the rule of a cell

def one_grid(ds: list[float], floor: float = FLOOR) -> str:
    """Rule 2 and 3 of the first addendum on one grid."""
    if len(ds) != 3:
        return "incomplete"
    m, s = mean(ds), sd(ds)
    if not (min(ds) > 0 or max(ds) < 0):
        return "nothing"
    if not abs(m) > s:
        return "nothing"
    if abs(m) < floor:
        return "nothing"
    return "up" if m > 0 else "down"


def why_nothing(ds: list[float], floor: float = FLOOR) -> str:
    m, s = mean(ds), sd(ds)
    if not (min(ds) > 0 or max(ds) < 0):
        return "sign"
    if not abs(m) > s:
        return "spread"
    if abs(m) < floor:
        return "floor"
    return ""


def read_cell(ds: list[float], ds_wide: list[float], floor: float = FLOOR) -> str:
    """Rules 2 to 4: the harness's grid decides, and the reading is kept only if the wider grid gives the same."""
    first = one_grid(ds, floor)
    if first in ("incomplete", "nothing"):
        return first
    return first if one_grid(ds_wide, floor) == first else "nothing"


def without_one_image(a_rows: list[list[float]], b_rows: list[list[float]]) -> list[float]:
    """The mean paired difference on the harness's grid, n times, each time without one validation image.
    a_rows[draw][image], b_rows[draw][image]."""
    n = len(a_rows[0])
    out = []
    for leave in range(n):
        ds = []
        for a, b in zip(a_rows, b_rows):
            keep = [i for i in range(n) if i != leave]
            ds.append(sum(a[i] for i in keep) / len(keep) - sum(b[i] for i in keep) / len(keep))
        out.append(mean(ds))
    return out


def mark_of(reading: str, ds: list[float], loo: list[float], floor: float = FLOOR) -> str:
    """Third addendum 4.7: THIN and NEAR THE FLOOR."""
    m = mean(ds)
    if reading in ("up", "down"):
        sign = 1.0 if m > 0 else -1.0
        if any(sign * x < floor for x in loo):  # under the floor, or the other sign
            return "THIN"
        return ""
    if reading == "nothing" and len(ds) == 3:
        one_sign = min(ds) > 0 or max(ds) < 0
        if one_sign and abs(m) > sd(ds) and abs(m) < floor:
            sign = 1.0 if m > 0 else -1.0
            if any(sign * x >= floor for x in loo):
                return "NEAR THE FLOOR"
    return ""


# ----------------------------------------------------------------------------------------------------------- the watch

class Watch:
    """Every open and every listing below the folders of the real sets, by an audit hook of the checker's own.

    A path of a TEST part (constructed from the splits as typed above; nothing is listed to find it) is REFUSED before
    the operating system is asked, and counted. Everything else is counted by part.
    """

    def __init__(self) -> None:
        self.opened: list[str] = []
        self.listed: list[str] = []
        self.refused: list[str] = []
        self.roots = [os.path.realpath(r) for r in REAL_ROOTS]
        self.on = False

    def _inside(self, path) -> str | None:  # noqa: ANN001
        if isinstance(path, bytes):
            path = path.decode(errors="replace")
        if not isinstance(path, (str, os.PathLike)):
            return None
        real = os.path.realpath(os.fspath(path))
        for r in self.roots:
            if real == r or real.startswith(r + os.sep):
                return real
        return None

    @staticmethod
    def part_of(real: str) -> str:
        p = Path(real)
        parts = p.parts
        stem = p.stem
        if "_test_part_do_not_open" in parts:
            return "test"
        if "OCTA500_3M" in parts:
            if "test" in parts:
                return "test"
            if stem.isdigit():
                n = int(stem)
                return "train" if 10301 <= n <= 10440 else "val" if 10441 <= n <= 10450 else "test" if 10451 <= n <= 10500 else "other"
            return "other"
        if "OCTA500_6M" in parts:
            return "other"
        if "ROSE-1" in parts:
            if "test" in parts:
                return "test"
            if "train" in parts and stem.isdigit():
                n = int(stem)
                return "train" if 1 <= n <= 25 else "val" if 26 <= n <= 30 else "other"
            return "other"
        if "giarratano_edinburgh" in parts:
            if stem.isdigit():
                n = int(stem)
                return "train" if 1 <= n <= 21 else "val" if 22 <= n <= 30 else "test" if 31 <= n <= 55 else "other"
            return "other"
        return "other"

    def hook(self, event: str, args: tuple) -> None:
        if not self.on:
            return
        if event == "open":
            real = self._inside(args[0])
            if real is None:
                return
            if self.part_of(real) == "test":
                self.refused.append(real)
                raise PermissionError(f"the checker's watch refuses to open a file of a test part: {real}")
            self.opened.append(real)
        elif event in ("os.listdir", "os.scandir", "glob.glob", "glob.glob/2", "os.walk"):
            target = args[0] if args else None
            if target is None:
                return
            real = self._inside(target)
            if real is None:
                return
            if self.part_of(real) == "test" or Path(real).name == "test":
                self.refused.append(real)
                raise PermissionError(f"the checker's watch refuses to list a folder of a test part: {real}")
            self.listed.append(real)

    def install(self) -> "Watch":
        sys.addaudithook(self.hook)
        self.on = True
        return self

    def counts(self) -> dict:
        by: dict[str, int] = {"train": 0, "val": 0, "test": 0, "other": 0}
        for real in self.opened:
            by[self.part_of(real)] += 1
        others = sorted({r for r in self.opened if self.part_of(r) == "other"})
        return {"opened_below_the_real_sets": len(self.opened), "training_files": by["train"], "validation_files": by["val"], "test_files": by["test"],
                "other_files": by["other"], "other_files_named": [str(Path(o).relative_to(OCTA)) for o in others][:20],
                "distinct_files": len(set(self.opened)), "folders_listed": len(self.listed), "refused_by_the_watch": len(self.refused)}

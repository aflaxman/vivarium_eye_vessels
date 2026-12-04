"""What the checker's scripts share. This module loads no PyTorch and imports nothing of the builder or of the first test.

  SPLITS, part_of_file()   the splits typed again (protocol section 2; the task's own words), and the part of a file
  my_draw()                the draw written again from the protocol's sentence (CRC-32 of "name|k=..|draw=..")
  plan_block()             the plan block of an addendum, read as DATA (JSON between the two marker lines)
  Watch                    an audit hook of my own on every open() and every listing below the folders of the real
                           sets: it counts what is opened by part, and it REFUSES (raises) a test file, a file of a set
                           that is no part of the experiment, and any listing of a folder there
  dice(), choose_threshold()   my own Dice and my own choice of the threshold on the k images
"""
from __future__ import annotations

import json
import os
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VERIFY = HERE.parent
EVAL = VERIFY.parent.parent
OCTA = EVAL.parent
BUILD = VERIFY.parent / "build"
FIRST = EVAL / "few_dev"

# typed by the checker, not imported from the harness's paths.py
GIARRATANO_ROOT = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
RESTRICTED_ROOT = OCTA / "restricted"
ROSE1_ROOT = RESTRICTED_ROOT / "rose" / "unpacked" / "ROSE" / "ROSE-1"
OCTA500_ROOT = OCTA / "research" / "repos" / "octa-frnet" / "dataset"

SPLITS = {
    "giarratano": {"train": [str(i) for i in range(1, 22)], "val": [str(i) for i in range(22, 31)], "test": [str(i) for i in range(31, 56)]},
    "rose1_svc": {"train": [f"train_{i:02d}" for i in range(1, 26)], "val": [f"train_{i:02d}" for i in range(26, 31)], "test": [f"test_{i:02d}" for i in range(1, 10)]},
}
POOL = {"giarratano": [str(i) for i in range(1, 22)], "rose1_svc": [f"{i:02d}" for i in range(1, 26)]}  # the file numbers a draw chooses from
STEPS_FIRST = {1: 500, 5: 600, 20: 1000}
VARIANTS = {  # (steps factor, rate from scratch, rate from a saved network), typed from the addendum's section 3.2
    "base": (1, 0.002, 0.0003),
    "rate": (1, None, 0.002),
    "long": (4, 0.002, 0.0003),
    "slow": (1, 0.0003, None),
}
GRID = [round(0.05 * i, 2) for i in range(1, 20)]
EXTRA = [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998]
TIE = 0.002


def numbers(variant: str, k: int, init: str) -> tuple[int, float]:
    factor, lr_scratch, lr_pre = VARIANTS[variant]
    lr = lr_scratch if init == "scratch" else lr_pre
    if lr is None:
        raise ValueError(f"the variant {variant} has no such run")
    return STEPS_FIRST[k] * factor, lr


def my_draw(test: str, k: int, draw: int) -> list[str]:
    """Protocol, section 7: 'the images of a draw are chosen by a generator seeded with the CRC-32 of "name|k=..|draw=.."'."""
    rng = np.random.RandomState(zlib.crc32(f"{test}|k={k}|draw={draw}".encode()))
    return sorted(rng.choice(POOL[test], size=k, replace=False).tolist())


def sid_of(test: str, number: str) -> str:
    return f"train_{number}" if test.startswith("rose1") else number


def plan_block(addendum: Path) -> dict:
    text = Path(addendum).read_text()
    block = text.split("<!-- PLAN-JSON-BEGIN -->", 1)[1].split("<!-- PLAN-JSON-END -->", 1)[0].strip()
    if block.startswith("```"):
        block = block.split("\n", 1)[1].rsplit("```", 1)[0]
    return json.loads(block)


def part_of_file(path: str) -> str | None:
    """'train' / 'val' / 'test' / 'other' for a file below the folders of the real sets, None for any other path."""
    real = os.path.realpath(path)

    def below(root: Path) -> tuple[str, ...] | None:
        r = os.path.realpath(root)
        if real == r:
            return ()
        if real.startswith(r + os.sep):
            return tuple(real[len(r) + 1:].split(os.sep))
        return None

    rel = below(GIARRATANO_ROOT)
    if rel is not None:
        stem = Path(real).stem
        if len(rel) == 2 and rel[0] in ("original_images", "segmented_images") and stem.isdigit():
            n = int(stem)
            return "train" if 1 <= n <= 21 else "val" if 22 <= n <= 30 else "test" if 31 <= n <= 55 else "other"
        return "other"
    rel = below(ROSE1_ROOT)
    if rel is not None:
        stem = Path(real).stem
        if len(rel) == 4 and rel[0] in ("SVC", "DVC") and rel[1] == "train" and stem.isdigit():
            n = int(stem)
            return "train" if 1 <= n <= 25 else "val" if 26 <= n <= 30 else "other"
        if len(rel) >= 2 and rel[1] == "test":
            return "test"
        return "other"
    if below(RESTRICTED_ROOT) is not None or below(OCTA500_ROOT) is not None:
        return "other"
    return None


class WatchRefusal(RuntimeError):
    pass


class Watch:
    """Counts every file that is opened below the folders of the real sets, and stops what may not be opened or listed."""

    LISTING = ("os.listdir", "os.scandir", "glob.glob", "glob.glob/2", "os.walk", "pathlib.Path.glob", "pathlib.Path.rglob")

    def __init__(self) -> None:
        self.opened: dict[str, int] = {"train": 0, "val": 0, "test": 0, "other": 0}
        self.files: dict[str, set] = {"train": set(), "val": set(), "test": set(), "other": set()}
        self.listings: list[str] = []
        self.refused: list[str] = []
        self.active = False

    def install(self) -> "Watch":
        sys.addaudithook(self._hook)
        self.active = True
        return self

    def _hook(self, event: str, args: tuple) -> None:
        if not self.active:
            return
        if event == "open":
            path = args[0]
            if not isinstance(path, (str, bytes, os.PathLike)):
                return
            try:
                part = part_of_file(os.fsdecode(path))
            except (TypeError, ValueError, OSError):
                return
            if part is None:
                return
            self.opened[part] += 1
            self.files[part].add(os.path.realpath(os.fsdecode(path)))
            if part in ("test", "other"):
                self.refused.append(f"open {os.fsdecode(path)}")
                raise WatchRefusal(f"the checker's watch refused to open {os.fsdecode(path)} ({part})")
        elif event in self.LISTING:
            path = args[0] if args else None
            if event.startswith("pathlib"):
                path = str(args[0])
            if not isinstance(path, (str, bytes, os.PathLike)):
                return
            try:
                text = os.fsdecode(path)
                real = os.path.realpath(text.split("*", 1)[0] or ".")
            except (TypeError, ValueError, OSError):
                return
            for root in (GIARRATANO_ROOT, RESTRICTED_ROOT, OCTA500_ROOT):
                r = os.path.realpath(root)
                if real == r or real.startswith(r + os.sep):
                    self.listings.append(f"{event} {text}")
                    self.refused.append(f"{event} {text}")
                    raise WatchRefusal(f"the checker's watch refused the listing {event} of {text}")

    def census(self) -> dict:
        return {"opened_events": dict(self.opened), "distinct_files": {k: len(v) for k, v in self.files.items()}, "listings_below_the_real_sets": list(self.listings),
                "refused_by_the_watch": list(self.refused)}


def dice(pred: np.ndarray, label: np.ndarray, valid: np.ndarray | None) -> float:
    """2 |P and L| / (|P| + |L|) over the valid pixels; an empty pair scores 1."""
    p = pred.astype(bool)
    t = label.astype(bool)
    if valid is not None:
        p = p & valid
        t = t & valid
    den = int(p.sum()) + int(t.sum())
    return 2.0 * int((p & t).sum()) / den if den > 0 else 1.0


def mean_dice_at(probs: list, samples: list, thr: float) -> float:
    return float(np.mean([dice(p >= thr, s.target, s.valid) for p, s in zip(probs, samples)]))


def choose_threshold(probs: list, samples: list, grid: list[float]) -> tuple[float, float, list[float]]:
    """The threshold of the grid with the best mean Dice on these images; of those within TIE of the best the one
    nearest 0.5, the higher on a draw. Returns (threshold, its score, the score at every threshold of the grid)."""
    scores = [mean_dice_at(probs, samples, t) for t in grid]
    best = max(scores)
    near = [(abs(t - 0.5), -t, t, s) for t, s in zip(grid, scores) if s >= best - TIE]
    _, _, thr, score = min(near)
    return thr, score, scores

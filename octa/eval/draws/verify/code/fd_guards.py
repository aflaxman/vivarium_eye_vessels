"""The guards of the development form of the few-label test. This module loads no PyTorch.

What they hold, each by a GuardError (an AssertionError that is RAISED, so that `python -O` cannot remove it):

  1. No TEST part is opened. install() wraps, in the process that calls it, the two doors through which the
     harness reaches a real picture: datasets.load (only the four tests of this experiment, only the parts "train"
     and "val") and datasets._grey, the one function that opens an image file of a real set (inside the folders of
     the real sets only the files of the training and validation parts may be opened: a white list by folder and
     file number, so a test file is refused whatever asks for it). experiments.few_labels(), supervised(),
     simulated(part="test") and filter_baseline() all go through datasets.load(test, "test") and are refused with it.
  2. No VALIDATION image is trained on: every trained identifier must be one of the training part.
  3. No image is scored that was trained on: the scored identifiers must be EXACTLY the validation part, in its
     order (no more, no fewer: a subset would be a choice of images), and they must share with the trained images
     no identifier, no unit that a split may not divide (scan, subject, eye) and no picture (pixel for pixel).

The splits are stated here a third time (FROZEN), beside datasets.SPLITS and eval/splits.json; install() refuses
to go on if the three do not agree, so a split that moved would be seen before a picture is read.

Identifiers. A sample of the harness carries `sid`: the file number for Giarratano and OCTA-500, and for ROSE-1
"train_NN" (training and validation parts, both in the authors' train folder) or "test_NN" (their test folder).
A split is given to check_run() in that form: {"train": [...], "val": [...], "test": [...]}.
"""
from __future__ import annotations

import functools
import hashlib
import json
import os
from pathlib import Path

import numpy as np

import fd_paths  # noqa: F401  (puts the harness on the import path)

import datasets  # noqa: E402  the harness's; imports no PyTorch
import paths  # noqa: E402

TESTS = ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc")
PARTS = ("train", "val")  # the only parts this stage may load

# (first, last, digits) of the file numbers of each part, as protocol section 2 and eval/splits.json state them
FROZEN = {
    "giarratano": {"train": (1, 21, 0), "val": (22, 30, 0), "test": (31, 55, 0)},
    "octa500_3m": {"train": (10301, 10440, 0), "val": (10441, 10450, 0), "test": (10451, 10500, 0)},
    "rose1_svc": {"train": (1, 25, 2), "val": (26, 30, 2), "test": (1, 9, 2)},
    "rose1_dvc": {"train": (1, 25, 2), "val": (26, 30, 2), "test": (1, 9, 2)},
}
ROSE1_SLABS = {"rose1_svc": "SVC", "rose1_dvc": "DVC"}
ROSE1_FOLDERS = ("img", "gt", "thin_gt", "thick_gt")


class GuardError(AssertionError):
    """A rule of evidence of the development form would have been broken. Nothing was trained, scored or written."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise GuardError(message)


def frozen_numbers(test: str, part: str) -> list[str]:
    first, last, width = FROZEN[test][part]
    return [str(i).zfill(width) for i in range(first, last + 1)]


def sids(test: str, part: str) -> list[str]:
    """The identifiers that the harness's samples of one part carry, in the order of the part."""
    require(test in TESTS, f"{test!r} is no test of this experiment; known: {TESTS}")
    require(part in ("train", "val", "test"), f"no such part: {part!r}")
    numbers = frozen_numbers(test, part)
    if test in ROSE1_SLABS:
        return [("test_" if part == "test" else "train_") + n for n in numbers]
    return numbers


def real_split(test: str) -> dict[str, list[str]]:
    return {part: sids(test, part) for part in ("train", "val", "test")}


def check_splits() -> None:
    """The splits typed here, those of the harness's code and those of eval/splits.json must be the same."""
    written = json.loads((fd_paths.EVAL / "splits.json").read_text())["splits"]
    for test in TESTS:
        for part in ("train", "val", "test"):
            mine = frozen_numbers(test, part)
            require(datasets.SPLITS[test][part] == mine, f"the split of {test} ({part}) in the harness's datasets.py is not the one this stage was written for")
            require(written[test][part] == mine, f"the split of {test} ({part}) in eval/splits.json is not the one this stage was written for")
    for test in TESTS:  # the three parts share no file (ROSE-1's test folder is another folder: its numbers repeat, its identifiers do not)
        s = real_split(test)
        require(not (set(s["train"]) & set(s["val"])) and not (set(s["train"]) | set(s["val"])) & set(s["test"]), f"the parts of {test} overlap")


def _inside(real: str, root: Path) -> tuple[str, ...] | None:
    """The parts of `real` below `root`, or None if it does not lie in it."""
    root_real = os.path.realpath(root)
    if real == root_real or real.startswith(root_real + os.sep):
        return Path(real).relative_to(root_real).parts
    return None


def _number(name: str) -> str | None:
    stem = Path(name).stem
    return stem if stem.isdigit() else None


def check_path(path: os.PathLike | str) -> None:
    """Raise GuardError unless `path` may be opened by this stage.

    Inside the folders of the real sets only the files of the training and validation parts of the four tests are
    allowed (a white list); everything else there is refused: the test folders and test numbers, ROSE-2, ROSE-O, the
    6 mm set, the sheets. A path outside those folders (a simulated set, a synthetic picture of a test) is not this
    guard's business. Links are followed first, so a link into a test folder is refused like the folder.
    """
    real = os.path.realpath(os.fspath(path))
    why = f"refused to open {os.fspath(path)}: "
    rel = _inside(real, paths.RESTRICTED)
    if rel is not None:
        rose = _inside(real, paths.ROSE1)
        ok = (rose is not None and len(rose) == 4 and rose[0] in ROSE1_SLABS.values() and rose[1] == "train" and rose[2] in ROSE1_FOLDERS
              and _number(rose[3]) in set(frozen_numbers("rose1_svc", "train") + frozen_numbers("rose1_svc", "val")))
        require(ok, why + "inside the restricted folder only the training and validation images of ROSE-1 (train folder, 01 to 30, superficial and "
                "deep complex) may be read; the test folders are kept for the final comparison")
        return
    rel = _inside(real, paths.GIARRATANO)
    if rel is not None:
        allowed = set(frozen_numbers("giarratano", "train") + frozen_numbers("giarratano", "val"))
        number = _number(rel[-1]) if rel else None
        ok = len(rel) == 2 and rel[0] in ("original_images", "segmented_images") and number is not None and str(int(number)) in allowed
        require(ok, why + "of Giarratano only the regions 1 to 30 (training and validation parts) may be read; 31 to 55 are the test part")
        return
    rel = _inside(real, paths.OCTA500_3M)
    if rel is not None:
        number = _number(rel[-1]) if rel else None
        ok = (len(rel) == 3 and rel[0] in PARTS and rel[1] in ("image", "label") and number is not None
              and number in frozen_numbers("octa500_3m", rel[0]))
        require(ok, why + "of OCTA-500 3 mm only the eyes 10301 to 10450 (training and validation parts, in their folders) may be read; 10451 to 10500 are the test part")
        return
    require(_inside(real, paths.OCTA500_6M) is None, why + "the 6 mm set of OCTA-500 is no part of this experiment")


def guard_opener(opener):  # noqa: ANN001, ANN201
    """`opener(path)` behind the white list: a path that may not be opened raises GuardError BEFORE the opener is called."""

    @functools.wraps(opener)
    def guarded(path):  # noqa: ANN001, ANN202
        check_path(path)
        return opener(path)

    guarded.few_dev_guard = True
    return guarded


def install() -> None:
    """Wrap the harness's two doors to the real pictures in THIS process. Call it before anything loads a picture."""
    if getattr(datasets.load, "few_dev_guard", False):
        return
    require("OCTA_EVAL_ROOT" not in os.environ, "OCTA_EVAL_ROOT is set: this stage reads the data where the harness's paths.py puts it and nowhere else")
    check_splits()
    grey, load = datasets._grey, datasets.load
    guarded_grey = guard_opener(grey)

    @functools.wraps(load)
    def guarded_load(name, part):  # noqa: ANN001, ANN202
        require(name in TESTS, f"refused to load {name!r}: the tests of this experiment are {TESTS}")
        require(part in PARTS, f"refused to load the part {part!r} of {name}: this experiment reads the training and validation parts only; "
                "the TEST parts are kept for one final comparison")
        out = load(name, part)
        require([s.sid for s in out] == sids(name, part), f"the {part} part of {name} came back with other images than the split names")
        return out

    def refused(*args, **kwargs):  # noqa: ANN002, ANN003, ANN202
        raise GuardError("refused: this loader of the harness reads a set that is no part of this experiment")

    guarded_load.few_dev_guard = True
    datasets._grey = guarded_grey
    datasets.load = guarded_load
    datasets._rose2 = refused
    datasets.load_rose_o_faz = refused


def installed() -> bool:
    return bool(getattr(datasets.load, "few_dev_guard", False)) and bool(getattr(datasets._grey, "few_dev_guard", False))


def load_part(test: str, part: str) -> list:
    """The samples of the training or of the validation part of a test, through the guarded loader."""
    install()
    require(part in PARTS, f"refused to load the part {part!r} of {test}: only the training and validation parts are read")
    return datasets.load(test, part)


def picture_key(sample) -> str:  # noqa: ANN001
    """A key of the picture's pixels (kept in memory only, never written)."""
    a = np.ascontiguousarray(sample.image)
    return hashlib.sha256(repr((a.shape, str(a.dtype))).encode() + a.tobytes()).hexdigest()


def check_scored(split: dict[str, list[str]], scored: list) -> list[str]:
    """The scored images must be exactly the validation part, in its order, and none of them a test image."""
    v = [s.sid for s in scored]
    require(len(v) > 0 and len(set(v)) == len(v), "nothing to score, or an image is scored twice")
    require(not set(v) & set(split.get("test", [])), f"refused: a TEST image would be scored: {sorted(set(v) & set(split.get('test', [])))}")
    require(v == list(split["val"]), "refused: the scored images are not exactly the validation part "
            f"(scored {v}, validation part {list(split['val'])})")
    return v


def check_run(split: dict[str, list[str]], trained: list, scored: list) -> dict[str, list[str]]:
    """Every rule on the images of one run; returns the identifiers trained on and scored on, for the record."""
    t = [s.sid for s in trained]
    v = [s.sid for s in scored]
    require(len(t) > 0 and len(set(t)) == len(t), "nothing to train on, or an image is drawn twice")
    require(not set(t) & set(split.get("test", [])), f"refused: a TEST image would be trained on: {sorted(set(t) & set(split.get('test', [])))}")
    require(not set(t) & set(split["val"]), f"refused: a VALIDATION image would be trained on: {sorted(set(t) & set(split['val']))}")
    require(set(t) <= set(split["train"]), f"refused: trained images that are not of the training part: {sorted(set(t) - set(split['train']))}")
    require(not set(t) & set(v), f"refused: an image would be scored that was trained on: {sorted(set(t) & set(v))}")
    check_scored(split, scored)
    shared = {s.group for s in trained} & {s.group for s in scored}
    require(not shared, f"refused: a scored image is of a unit (scan, subject, eye) that was trained on: {sorted(shared)}")
    keys = {picture_key(s): s.sid for s in trained}
    for s in scored:
        key = picture_key(s)
        require(key not in keys, f"refused: the scored image {s.sid} is, pixel for pixel, the trained image {keys.get(key)}")
    return {"trained_on": t, "scored_ids": v}

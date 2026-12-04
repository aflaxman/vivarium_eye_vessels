"""Where things are, which eyes, which trees, which sets. Imports nothing heavy; every script of this experiment takes
its paths from here.

    build/
      addendum.md      the rules, fixed in writing before the first training; its SHA-256 is in every record
      code/            this folder (tt_*.py)
      work/            eyes, networks (deleted when rendered), the source pictures in round 2's layout, kept arrays, records
      sets/<ROOT>/     the training sets, in the harness's layout, under the names of the sets they copy
      sheets/          simulated pictures only
      runs/            one JSON record per training; weights/ the networks (trained on simulated pictures only)
      logs/, log.md, tables.md, tables.json, answer.md

A ROOT is a folder name that stands for one kind of trees: "U" (the engine as it is), "S" (the studied closing stage),
"Bs" (B*: the bound with a slack of 0.3). Three more roots are for checks and are in no set: "checkU" (eyes 6301 and
6302 of the copied sets, grown again with the patched copy at its defaults, to hold this pipeline against the stored
files of the copied sets), "U2" (eyes of the U set built a second time) and "far" roots (a field far from the fovea).
"""
from __future__ import annotations

from pathlib import Path

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
OCTA = SCRATCH / "octa"
HOME = OCTA / "macula" / "transfer_by_trees" / "verify" / "work" / "null"  # THE CHECKER'S CHANGE 1 of 2: everything is written under verify/work/null
CODE, WORK, SETS, SHEETS, RUNS, WEIGHTS, LOGS = HOME / "code", HOME / "work", HOME / "sets", HOME / "sheets", HOME / "runs", HOME / "weights", HOME / "logs"
ADDENDUM = HOME / "addendum.md"

BOUNDED = OCTA / "macula" / "bounded" / "build"  # the patched copy of the engine and its variants (read only)
BOUNDED_SRC = BOUNDED / "src"
PIN_SRC = SCRATCH / "wt" / "engine_pin" / "src"
KIT = OCTA / "design" / "kit"
R2 = OCTA / "round2" / "judging" / "sets"  # the sets of round 2 and the code that made them (read only)
R2CODE = R2 / "code"
GRADER = OCTA / "grader"  # the grader stage: rules, sets, checks (read only)
UNITS_PROTO = OCTA / "design" / "units" / "proto"  # the bed generator of the copied sets (read only)
# The renderer of the copied sets BY CHECKSUM: every meta.json of round 2's sets names 07332c43...; the file at
# round2/judging/render/octa_render.py was replaced by a second version at 21:24 on 3 December (475243b0...). The first
# version is kept, unchanged since 12:09 on 3 December, in round3/render_v1/.
RENDER_V1 = OCTA / "round3" / "render_v1"
RENDER_SHA256 = "07332c435e196d844f56576be59e9b77aa7d3f240ebcdabe7640368cc72d0b51"
EVAL = OCTA / "eval"
EVAL_PY = EVAL / "venv" / "bin" / "python"
FEW_DEV = EVAL / "few_dev"
MACULA_HARNESS = OCTA / "macula" / "harness"
PY = "/opt/vev/bin/python"

VARIANT_OF = {"U": "U", "S": "S", "Bs": "Bs", "checkU": "U", "U2": "U", "farU": "U", "farS": "S", "farBs": "Bs"}
ROOTS = ("U", "S", "Bs")  # the three kinds of trees of the experiment, in the order of every table
LABEL = {"U": "U (the engine as it is)", "S": "S (the studied closing stage)", "Bs": "B* (the bound with a slack of 0.3, 40 rounds)"}
SEEDS = tuple(range(6501, 6525))  # 24 eyes that no stage has used; the same for U, S and B*
CHECK_SEEDS = (6301, 6302)  # two eyes of the copied sets (an odd and an even seed), for the identity check only
DESIGN, FORM, MARGIN = "units", "all", 0.6
PIXELS, SIDE_MM = 304, 3.0

# set name (the name of the set it copies) -> (slab of round 2's layout, label folders, the test it is for, the harness's policy)
SETS_OF = {
    "g1lumen_units_inner": dict(slab="inner", labels=("large",), test="octa500_3m", policy="large"),
    "g1_units_svc": dict(slab="svc", labels=("all", "thick", "thin"), test="giarratano", policy="all"),
    "g1s_units_svc": dict(slab="svc", labels=("all", "thick", "thin"), test="rose1_svc", policy="thick_thin"),
    "g1_units_dvc": dict(slab="dvc", labels=("thin",), test="rose1_dvc", policy="thin"),
}
SET_OF_TEST = {spec["test"]: name for name, spec in SETS_OF.items()}
TESTS = ("octa500_3m", "giarratano", "rose1_svc", "rose1_dvc")


def acquisitions_of(seed: int) -> tuple[int, ...]:
    """Round 2's rule (common.acquisitions_of) for any block of 24 seeds xx01 to xx24: four acquisitions per eye, three
    of the 22nd and five of the 24th, so that the last nine sorted names (the harness's validation part of a set) are
    the last two eyes, whole, and a set holds 96 pictures."""
    # THE CHECKER'S CHANGE 2 of 2 (the NULL set U'): the same eyes, trees, bed and label rules, OTHER ACQUISITIONS: 5 to 8
    # in the place of 0 to 3 (noise seed 10 x seed + acquisition, so other noise), three of the 22nd eye, five of the 24th
    if seed % 100 == 22:
        return (5, 6, 7)
    if seed % 100 == 24:
        return (5, 6, 7, 8, 9)
    return (5, 6, 7, 8)


def sample_id(seed: int, acquisition: int) -> str:
    return f"e{seed}_a{acquisition}"


def all_samples(seeds: tuple[int, ...] = SEEDS) -> list[str]:
    return [sample_id(seed, a) for seed in seeds for a in acquisitions_of(seed)]


def tag(root: str, set_name: str) -> str:
    """The tag of a set in records and tables: tbt_<ROOT>_<set it copies>."""
    return f"tbt_{root}_{set_name}"


def patch_round2_common(root: str):  # noqa: ANN201
    """Round 2's common.py (imported from its own folder, unchanged) with every folder it WRITES to moved under
    build/work for one root, its renderer pointed at the first version, and its rule of the acquisitions generalised.
    Returns the module. Call before any other module of round 2's code is imported."""
    import sys

    if str(R2CODE) not in sys.path:
        sys.path.insert(0, str(R2CODE))
    import common as c

    assert Path(c.__file__).resolve().parent == R2CODE.resolve(), c.__file__
    c.HOME = WORK / "r2" / root  # the sets r2_units_all_<slab> of this root (the source pictures)
    c.WORK = WORK / "r2work" / root
    c.EYES = WORK / "eyes" / root
    c.NETWORKS = WORK / "networks" / root
    c.RECORDS = WORK / "records" / root
    c.KEPT = WORK / "kept" / root
    c.LOGS = WORK / "logs"
    c.SHEETS = SHEETS
    c.RESTRICTED_SHEETS = None  # nothing of this experiment shows a real picture
    c.PAUSE = WORK / "PAUSE"
    c.RENDER = RENDER_V1
    c.ENGINE = BOUNDED_SRC
    c.SEEDS = SEEDS
    c.acquisitions_of = acquisitions_of
    return c

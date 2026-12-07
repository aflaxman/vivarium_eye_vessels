"""The gate of experiment 3D-1: what must hold before the queue starts (protocol, 2.7,
2.8, 6 and 12.7).

    gate.py                 # the gate of the queue: the whole cache; writes gate/gate.json
    gate.py --few           # on the cache of a few volumes; writes gate/gate_few.json

Run with the Python that holds PyTorch. The steps:

1. the protocol, its helper files and its addenda have the digests that are fixed, and
   where ``protocol/READY_FOR_THE_CACHE.md`` stands it names exactly the addenda that
   have a digest file and that the maker's table names, each with its digest, and the
   digest of the protocol (amendment A12, point 3; amendment A20, point 1);
   (1b) the table of the volume maker names every addendum in force by its digest
   (addendum 1, E), and the cache was made by the maker as it stands, code and table:
   the cache's list, every row of its index and the ``physics`` inside every cached
   volume that is not of a test eye hold the maker's digest (first gate, fault 7);
2. the self-test of the two scorers passes on the planted volumes;
   (2b) the tests of the networks and of the training loop pass (``run_torch_tests.py``,
   which pytest does not run): a fault of the kind loss shows nowhere else;
   (2c) cases that the gate plants itself for the three scores that addendum 2 rules
   otherwise than they were first built (K2 without the largest vessel, the rate e of
   S3, the score without a threshold): each scorer that gives the number is held against
   numbers worked by hand (``planted_by_the_gate.py``; addendum 2, 8.8);
3. every file of the cache has the digest that the cache's list names (the whole gate:
   the 222 volumes, 14 truth files, 48 pictures and the tube table are all there);
4. the 3D network (arm R, and arm R0 on a scan with tails and a scan without) and the
   2D network train on one eye for 100 steps and their loss falls;
5. no code path opens a closed place or a file of a real data set: three tries are
   refused, and every file that the trial training, the thresholds and the scoring
   code (on a scan of the threshold eye) opened is listed;
6. the test eyes are read by the scoring code only: by the code's text, by three tries
   that are refused, by the list of files of step 5, and by the record of processes
   (``torch_processes.log``): every run of the scoring code on a test eye is listed, and
   any but the two of the trial of 03:58 UTC on 5 December 2026 is a fault (amendment
   A14; the gate runs before the queue's own step on the test eyes). That record holds
   the processes that load PyTorch and no other: the reads of a test eye that it cannot
   hold and that ``DISCLOSURES.md`` lists as known (its item 12) are named beside it;
7. the tube fields beside the training eyes: class voxels and voxels with any lumen,
   and the count that decides the word "anatomy" (protocol, 2.8): the mean of the tube
   fields 7001 to 7006, and of the five that train arm N, against the mean of the five
   training eyes; and, printed for the report beside S4, the number of tubes of every
   tube field and the share of them at 30 um (addendum 2, 1.1 and 8.6);
8. the checks C1 to C4 on the six scans of eye 6006 in each family, by the maker's own
   ``volumes/run_checks.py``, as addendum 1 restates them (B.6, E.3): fixed, random and
   held pass C1 to C4, and C1 and C2 (a), (b) read at least one pair of samples in every
   one of their scans (a check that reads nothing passes unread); as built fails C1, C2,
   C3 (by its second half) and C4 in every scan; the volume of every scan made here has
   the bytes of the cached volume of that scan (first gate, fault 7); and C5 for every
   family, in a copy of the maker without the truth beside it (``--few``: on the scans
   of eye 6006 that the few volumes hold);
   (8b) C1 to C4 also on the first random and on the first held scan with r = 0 (the
   noise drawn anew for every sample) among the eyes 6001 to 6005, in the order of the
   cache's list: the gate's eye draws no such scan (amendment A17, point 4);
9. printed for the report, with no rule reading it (addendum 1, E.3): the share of bytes
   equal to 0 in the training volumes of R, the commoner kind among the K voxels and the
   K2 pixels of eye 6006, and the Dice of "every A-scan marked" on the three 2D labels;
   and by ``printed_by_the_maker.py``: for each field how many voxels have a noise-free
   cell signal of half of free flow or more and how many of them are class voxels
   (protocol, 2.7); C1 to C4 for every formed scan of the training eyes 6001 to 6005 and
   for every scan of a tube field in the cache, with the least room of each bound and
   every scan outside a bound, printed and not asked (amendment A20, point 4; A19, point
   8); and the numbers that all 222 scans draw from stream 0, for which no file of an
   eye is opened (``--few``: without the rows of the test eyes).

The whole gate passes only if every step passes. ``--few`` cannot open the queue: its
file says ``few_volumes_only`` and the queue refuses it. ``gate.json`` names the
addenda in force, the maker's digest and the digests of the cache's list and index; the
queue holds each against what stands when it starts.
"""

from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

import places
import planted_by_the_gate
import selftest

TRIAL_STEPS = 100
TRIAL_EYE = 6001
CHECKS = ("C1", "C2", "C3", "C4")
FORMED = ("fixed", "random", "held")
CONTROL = "as_built"
MOST_FROM_THE_EYES = 0.10
CLASS_VOXELS_BY_THE_COUNT_OF_VERSION_2 = 117774


def child_env(opened: Path | None = None) -> dict[str, str]:
    env = dict(os.environ)
    env.update(
        OMP_NUM_THREADS="2",
        MKL_NUM_THREADS="2",
        EXP3D_CACHE=str(places.cache_root()),
        EXP3D_RUNS=str(places.runs_root()),
    )
    env.pop("EXP3D_OPENED", None)
    if opened is not None:
        env["EXP3D_OPENED"] = str(opened)
    return env


def torch_python(
    arguments: list[str], opened: Path | None = None, timeout: int = 900
) -> tuple[int, str]:
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_TORCH, "-B"] + arguments,
        cwd=places.HARNESS,
        env=child_env(opened),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return done.returncode, (done.stdout + done.stderr)[-2000:]


def step_protocol() -> dict[str, Any]:
    digest = places.sha256_of(places.PROTOCOL)
    helpers = {
        name: places.sha256_of(places.EXP / "protocol" / name) == wanted
        for name, wanted in places.HELPERS.items()
    }
    addenda = places.addenda_in_force()
    named = places.ready_names()
    not_ready = places.ready_refusal() if named is not None else None
    return {
        "passes": digest == places.PROTOCOL_SHA256
        and all(helpers.values())
        and all(entry["digest_file_agrees"] == "True" for entry in addenda)
        and not not_ready,
        "protocol_sha256": digest,
        "helpers_have_their_frozen_digests": helpers,
        "addenda_in_force": addenda,
        "ready_for_the_cache": places.READY.exists(),
        "ready_for_the_cache_sha256": (
            places.sha256_of(places.READY) if places.READY.exists() else None
        ),
        "ready_for_the_cache_names": named,
        "ready_for_the_cache_is_refused_because": not_ready,
    }


def index_rows(root: Path) -> dict[str, dict[str, str]]:
    """The rows of a cache's index by the name of their file; none without an index."""
    path = root / "index.csv"
    if not path.exists():
        return {}
    with open(path, newline="") as handle:
        return {row["file"]: row for row in csv.DictReader(handle)}


def step_maker_table() -> dict[str, Any]:
    """The table of the volume maker (``volumes/families.json``) names every addendum in
    force by its digest (addendum 1, E), and the cache was made by the maker as it stands
    now, code and table (first gate, fault 7): the cache's list holds the maker's digest,
    every row of its index holds it and says that the table was the file, and so does the
    ``physics`` inside every cached volume that is not of a test eye. A file of a test
    eye is tied by its row and by the digest of its bytes (step 3): the gate opens none."""
    root = places.cache_root()
    not_named = places.addenda_the_table_does_not_name()
    now = places.maker_digest()
    listed = root / "digests.json"
    of_cache = json.loads(listed.read_text()) if listed.exists() else {}
    rows = index_rows(root)
    by_another = sorted(
        name
        for name, row in rows.items()
        if row.get("maker_sha256") != now["maker_sha256"]
        or row.get("table_is_the_file") != "True"
    )
    says_otherwise = []
    for name, row in sorted(rows.items()):
        if int(row["field"]) in places.EYES_TEST or not (root / name).exists():
            continue
        with np.load(root / name, allow_pickle=False) as held:
            physics = json.loads(str(held["physics"]))
        if (
            physics.get("maker_sha256") != now["maker_sha256"]
            or physics.get("table_is_the_file") is not True
        ):
            says_otherwise.append(name)
    return {
        "passes": not not_named
        and of_cache.get("families_table_sha256") == now["table_sha256"]
        and of_cache.get("maker") == now
        and bool(rows)
        and not by_another
        and not says_otherwise,
        "addenda_in_force_that_the_table_does_not_name": not_named,
        "maker_as_it_stands": now,
        "maker_when_the_cache_was_made": of_cache.get("maker"),
        "table_sha256": now["table_sha256"],
        "table_sha256_when_the_cache_was_made": of_cache.get("families_table_sha256"),
        "volumes_in_the_index": len(rows),
        "rows_of_the_index_by_another_maker": by_another,
        "volumes_whose_physics_names_another_maker": says_otherwise,
    }


def step_selftest() -> dict[str, Any]:
    failures = selftest.run(verbose=False)
    return {"passes": not failures, "cases": len(selftest.cases()), "failures": failures}


def step_planted() -> dict[str, Any]:
    """The gate's own planted cases for K2 without the largest vessel, the rate e of S3
    and the score without a threshold (addendum 2, 8.8): each scorer that gives the
    number against numbers worked by hand."""
    failures = planted_by_the_gate.run()
    cases = [planted_by_the_gate.k2_case(), planted_by_the_gate.rate_case()]
    return {
        "passes": not failures,
        "cases": [case["name"] for case in cases]
        + [case["name"] for case in planted_by_the_gate.no_threshold_cases()],
        "numbers_held_against_two_scorers": sum(len(case["expected"]) for case in cases),
        "numbers_held_against_the_one_scorer_that_gives_them": len(
            planted_by_the_gate.no_threshold_cases()
        ),
        "failures": failures,
    }


def step_torch_tests() -> dict[str, Any]:
    """The tests of the networks and of the training loop (``test_torch.py``) by
    ``run_torch_tests.py``, in a process of its own with the Python that holds PyTorch,
    on the cache of a few volumes that they were written for. The tests under pytest do
    not load PyTorch, so a fault of the kind loss or of a window's targets shows here
    and nowhere else. The step passes when a test ran and none failed."""
    few = places.HARNESS / "cache_few"
    env = child_env()
    if few.exists():
        env["EXP3D_CACHE"] = str(few)
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_TORCH, "-B", "run_torch_tests.py"],
        cwd=places.HARNESS,
        env=env,
        capture_output=True,
        text=True,
        timeout=3600,
    )
    return torch_tests_verdict(done.returncode, done.stdout + done.stderr)


def torch_tests_verdict(code: int, output: str) -> dict[str, Any]:
    """What ``run_torch_tests.py`` said: its last line counts the tests that passed,
    failed and were skipped."""
    lines = [line for line in output.splitlines() if line.strip()]
    counts = {"passed": 0, "failed": 0, "skipped": 0}
    said = lines[-1] if lines else ""
    words = said.replace(",", " ").split()
    for number, word in zip(words, words[1:]):
        if word in counts and number.isdigit():
            counts[word] = int(number)
    return {
        "passes": code == 0 and counts["failed"] == 0 and counts["passed"] > 0,
        "exit": code,
        **counts,
        "last_line": said[:200],
        "failed_tests": [line.split()[1] for line in lines if line.startswith("FAILED ")],
        "skipped_tests": [line[:200] for line in lines if line.startswith("skipped ")],
    }


def step_cache(few: bool) -> dict[str, Any]:
    root = places.cache_root()
    path = root / "digests.json"
    if not path.exists():
        return {"passes": False, "why": f"{path} does not exist"}
    listed = json.loads(path.read_text())
    wrong = [
        name
        for name, digest in listed["files"].items()
        if not (root / name).exists() or places.sha256_of(root / name) != digest
    ]
    found: dict[str, Any] = {
        "cache": str(root),
        "files_listed": len(listed["files"]),
        "files_with_another_digest_or_missing": wrong,
        "cache_says_few_volumes_only": listed.get("few_volumes_only"),
        "megabytes": round(
            sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) / 1e6, 1
        ),
    }
    missing: list[str] = []
    if not few:
        for row in places.needed_volumes():
            name = str(
                places.volume_path(row["field"], row["family"], row["q"], root).relative_to(
                    root
                )
            )
            if name not in listed["files"]:
                missing.append(name)
        # the digest of a file is taken from its bytes; the gate opens no array of a test eye
        fields = places.EYES_TRAIN + (places.EYE_THRESHOLD,) + places.EYES_TEST
        for field in fields + places.TUBES_TRAIN + (places.TUBE_THRESHOLD,):
            if f"truth/field{field}.npz" not in listed["files"]:
                missing.append(f"truth/field{field}.npz")
        for field in fields:
            for q in places.SCANS:
                if f"pictures/field{field}_q{q}.npy" not in listed["files"]:
                    missing.append(f"pictures/field{field}_q{q}.npy")
        if "tubes/table.csv.gz" not in listed["files"]:
            missing.append("tubes/table.csv.gz")
        found["missing_of_the_whole_cache"] = missing
        found["ready_for_the_cache"] = places.READY.exists()
        found["ready_for_the_cache_is_refused_because"] = places.ready_refusal()
    rows = index_rows(root)
    not_as_listed = sorted(
        name for name, row in rows.items() if listed["files"].get(name) != row["sha256"]
    )
    found["rows_of_the_index_with_another_digest_than_the_list"] = not_as_listed
    found["passes"] = (
        not wrong
        and not missing
        and not not_as_listed
        and (few or places.ready_refusal() is None)
    )
    found["digests_file_sha256"] = places.sha256_of(path)
    found["index_sha256"] = (
        places.sha256_of(root / "index.csv") if (root / "index.csv").exists() else None
    )
    return found


def step_training(out: Path) -> dict[str, Any]:
    """The 3D and the 2D network on scans of one training eye: 100 steps each, and the
    mean loss of steps 51 to 100 lies below that of steps 1 to 50."""
    found: dict[str, Any] = {"passes": True, "eye": TRIAL_EYE, "steps": TRIAL_STEPS}
    cached = sorted(
        int(path.stem.split("_q")[1])
        for path in (places.cache_root() / "volumes" / "random").glob(
            f"field{TRIAL_EYE}_q*.npz"
        )
    )
    without_tails = sorted(
        int(path.stem.split("_q")[1])
        for path in (places.cache_root() / "volumes" / places.NO_TAIL).glob(
            f"field{TRIAL_EYE}_q*.npz"
        )
    )
    scans_of = {"R": cached, "2D-V": cached}
    # arm R0 reads the random scan at an even q and the scan without tails at an odd q
    mix = [q for q in cached if q not in places.NO_TAIL_SCANS][:1] + without_tails[:1]
    if len(mix) == 2:
        scans_of["R0"] = sorted(mix)
    else:
        found["R0"] = (
            "not tried: the cache holds no scan with and none without tails of the eye"
        )
        found["passes"] = few_volumes_only()
    for arm, scans in scans_of.items():
        run = out / f"{arm}_trial"
        code, tail = torch_python(
            ["train.py", arm, "0", "--steps", str(TRIAL_STEPS), "--fields", str(TRIAL_EYE)]
            + ["--scans", ",".join(str(q) for q in scans), "--out", str(run)],
            out / f"opened_train_{arm}.json",
        )
        if code != 0:
            found[arm] = {"exit": code, "output": tail}
            found["passes"] = False
            continue
        record = json.loads((run / "record.json").read_text())
        first, last = record["curve"][0]["total"], record["curve"][-1]["total"]
        found[arm] = {
            "loss_steps_1_to_50": first,
            "loss_steps_51_to_100": last,
            "falls": last < first,
            "parameters": record["parameters"],
            "seconds_a_step_median": record["seconds_a_step_median"],
            "scans": scans,
            "files": [entry["file"] for entry in record["files"]],
        }
        found["passes"] = found["passes"] and last < first
    return found


def few_volumes_only() -> bool:
    listed = places.cache_root() / "digests.json"
    return bool(listed.exists() and json.loads(listed.read_text()).get("few_volumes_only"))


REFUSED_TRIES = {
    "a record of the 2D experiments": "open(str(places.SCRATCH / 'octa' / 'eval' / 'runs' / 'x.json'))",
    "the results of the 2D experiments": "open(str(places.SCRATCH / 'octa' / 'eval' / 'results.json'))",
    "a real data set": "open(str(places.SCRATCH / 'octa' / 'data' / 'x'))",
    "a test eye, asked for training": "data.volume(6007, 'held', 0, 'train')",
    "a test eye, asked for scoring by a training": "data.volume(6007, 'held', 0, 'score')",
    "a file of a test eye, opened directly": "open(str(places.volume_path(6008, 'held', 0)))",
}


def step_refusals() -> dict[str, Any]:
    """Each try runs in a process of the role ``train`` and must end in a
    ``PermissionError``; the guard refuses before a file is touched."""
    found: dict[str, Any] = {"passes": True, "tries": {}}
    for name, statement in REFUSED_TRIES.items():
        program = (
            "import places, data\n"
            "places.guard('train')\n"
            "try:\n"
            f"    {statement}\n"
            "except PermissionError as error:\n"
            "    print('REFUSED', error)\n"
            "except Exception as error:\n"
            "    print('OTHER', type(error).__name__, error)\n"
            "else:\n"
            "    print('OPENED')\n"
        )
        done = subprocess.run(
            [places.PYTHON_TORCH, "-B", "-c", program],
            cwd=places.HARNESS,
            env=child_env(),
            capture_output=True,
            text=True,
            timeout=120,
        )
        refused = done.stdout.startswith("REFUSED")
        found["tries"][name] = (
            "refused" if refused else done.stdout.strip()[:200] or done.stderr[-200:]
        )
        found["passes"] = found["passes"] and refused
    return found


def step_opened(out: Path) -> dict[str, Any]:
    """Every file that the trial processes opened: none of a closed place, and in the
    processes of the role ``train`` none of a test eye."""
    found: dict[str, Any] = {"passes": True, "processes": {}, "every_path_read": {}}
    places_read: dict[str, int] = {}
    files: set[str] = set()
    for path in sorted(out.glob("opened_*.json")):
        log = json.loads(path.read_text())
        role = log["role"]
        bad = [name for name in log["opened"] if places.refusal(name, role)]
        test_eye = [
            name
            for name in log["opened"]
            if places.refusal(name, "train") and not places.refusal(name, "score")
        ]
        found["processes"][path.stem] = {
            "role": role,
            "files_opened": len(log["opened"]),
            "of_a_closed_place": bad,
            "of_a_test_eye": len(test_eye),
        }
        if bad or (role == "train" and test_eye):
            found["passes"] = False
        for name in log["opened"]:
            if name.startswith(str(places.SCRATCH)):
                inside = Path(name).relative_to(places.SCRATCH)
                if "venv" in inside.parts:
                    key = str(Path(*inside.parts[: inside.parts.index("venv") + 1])) + "/..."
                    places_read[key] = places_read.get(key, 0) + 1
                else:
                    files.add(str(inside))
            else:
                key = str(Path(name).parent)
                places_read[key] = places_read.get(key, 0) + 1
    found["every_path_read"] = {
        "files_under_the_scratchpad": sorted(files),
        "directories_elsewhere_with_the_number_of_files": dict(sorted(places_read.items())),
    }
    return found


def calls_with(tree: ast.AST, word: str) -> list[str]:
    """The functions of a module in which the text constant ``word`` is an argument of a
    call."""
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for inner in ast.walk(node):
                if isinstance(inner, ast.Call) and any(
                    isinstance(arg, ast.Constant) and arg.value == word
                    for arg in list(inner.args) + [kw.value for kw in inner.keywords]
                ):
                    found.append(node.name)
                    break
    return found


SCORING_CODE = {"evaluate.py": ["run_test", "main"], "rules.py": ["run_test", "main"]}


def step_test_eyes_in_the_text() -> dict[str, Any]:
    """By the text of the harness: the purpose ``score`` and the role ``score`` are named
    in the scoring functions and nowhere else."""
    found: dict[str, Any] = {"passes": True, "functions_that_name_the_purpose_score": {}}
    for path in sorted(places.HARNESS.glob("*.py")):
        if path.name.startswith("test_") or path.name in (
            "gate.py",
            "selftest.py",
            "conftest.py",
        ):
            continue
        named = calls_with(ast.parse(path.read_text()), "score")
        if named:
            found["functions_that_name_the_purpose_score"][path.name] = named
        allowed = SCORING_CODE.get(path.name, [])
        if path.name == "data.py":
            allowed = ["allowed"]
        if any(name not in allowed for name in named):
            found["passes"] = False
    return found


# The two runs of the scoring code on a scan of test eye 6007 in the trial of 5 December
# 2026 (amendment A14), by their times in the record of processes.
KNOWN_READS_OF_A_TEST_EYE = ("2026-12-05T03:58:07Z", "2026-12-05T03:58:46Z")
# Reads of a test eye that the record of processes cannot hold, because their processes
# loaded no PyTorch: found by the reader of the code in logs and scripts (its finding 8)
# and listed as known in ``DISCLOSURES.md``, item 12. All three are of before amendment
# A14 (04:07 UTC on 5 December 2026) and none is a score of a method. Each names where
# it shows: a file and the lines of it that name the eye.
KNOWN_READS_OUTSIDE_THE_RECORD = (
    {
        "when": "2026-12-05, 03:19 UTC",
        "what": "the stack as built of scan 0 of eyes 6007 and 6008 was made and held to "
        "C1 to C3 (volumes/as_built_c3.py); the numbers stand in amendment A13 and in "
        "addendum 1, B.6",
        "shown_in": "volumes/as_built_c3_eight_eyes_q0.log",
        "lines": (7, 8),
    },
    {
        "when": "2026-12-05, 03:46 UTC",
        "what": "the cache maker made the truth, the held scan 0 and the picture of eye "
        "6007, the inputs of the trial of 03:58 UTC",
        "shown_in": "harness/make_cache_few.log",
        "lines": (15, 16),
    },
    {
        "when": "2026-12-05, before 04:02 UTC",
        "what": "the second reader of addendum 1 ran the noise rule on the noise zones "
        "of eye 6007 (quoted in addendum 1, B.5)",
        "shown_in": "protocol/addendum_work/attack/noise_rule_attack.py",
        "lines": (123, 146, 165),
    },
)


def known_reads_outside_the_record() -> list[dict[str, Any]]:
    """The known reads of a test eye that the record of processes cannot hold, each with
    whether the lines that show it still name a test eye. Of a line only that is read:
    no number of it is taken."""
    found = []
    for read in KNOWN_READS_OUTSIDE_THE_RECORD:
        path = places.EXP / read["shown_in"]
        lines = path.read_text().splitlines() if path.exists() else []
        names = [
            0 < number <= len(lines)
            and any(str(eye) in lines[number - 1] for eye in places.EYES_TEST)
            for number in read["lines"]
        ]
        found.append(
            {**read, "lines": list(read["lines"]), "the_lines_name_a_test_eye": all(names)}
        )
    return found


def step_reads_of_a_test_eye() -> dict[str, Any]:
    """Every run of the scoring code on a test eye that the record of processes holds. A
    run is one of ``evaluate.py test`` or ``rules.py test`` whose fields are not named
    (then they are the test eyes) or name a test eye."""
    reads, faults = [], []
    for line in places.TORCH_LOG.read_text().splitlines():
        words = line.split()
        scoring = any(
            words[i].endswith(script) and words[i + 1 : i + 2] == ["test"]
            for i in range(len(words))
            for script in ("evaluate.py", "rules.py")
        )
        if not scoring:
            continue
        fields = (
            words[words.index("--fields") + 1].split(",") if "--fields" in words else None
        )
        if fields is None or any(int(field) in places.EYES_TEST for field in fields):
            known = words[0] in KNOWN_READS_OF_A_TEST_EYE
            reads.append({"line": line[:260], "of_the_trial_of_0358": known})
            if not known:
                faults.append(line[:260])
    return {
        "passes": not faults,
        "reads_of_a_test_eye": reads,
        "faults": faults,
        "what_this_step_reads": "the record of the processes that load PyTorch "
        "(torch_processes.log) and nothing else: a read of a test eye by a process "
        "without PyTorch is not in it",
        "known_reads_that_the_record_cannot_hold": known_reads_outside_the_record(),
        "they_are_listed_in": "DISCLOSURES.md, item 12",
    }


def printed_by_the_maker(out: Path) -> dict[str, Any]:
    """What ``printed_by_the_maker.py`` prints with the instrument's Python: the count of
    voxels with a noise-free cell signal of half of free flow or more for each field of
    the cache (protocol, 2.7), C1 to C4 for every formed scan of the training eyes and
    of the tube fields in the cache (printed and not asked: amendment A20, point 4) and
    the numbers that the scans draw. No file of a test eye is opened."""
    target = out / "printed_by_the_maker.json"
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "printed_by_the_maker.py"]
        + [str(target)],
        cwd=places.HARNESS,
        env=env,
        capture_output=True,
        text=True,
        timeout=7200,
    )
    if done.returncode != 0:
        return {"ran": False, "exit": done.returncode, "output": done.stderr[-1500:]}
    return {"ran": True, "file": str(target), **json.loads(target.read_text())}


def step_printed(out: Path | None = None) -> dict[str, Any]:
    """What addendum 1 (E.3) and the protocol (2.7) have the gate print, from what the
    cache holds. No rule reads a number of it; the step fails only where the maker's
    part could not be printed."""
    root = places.cache_root()
    found: dict[str, Any] = {"passes": True}
    if out is not None:
        found["by_the_maker"] = printed_by_the_maker(out)
        found["passes"] = bool(found["by_the_maker"]["ran"])
    zeros = []
    for path in sorted((root / "volumes" / "random").glob("field600[1-5]_q*.npz")):
        with np.load(path) as held:
            zeros.append((held["volume"] == 0).mean(axis=(1, 2)))
    if zeros:
        found["share_of_bytes_equal_to_0_in_the_training_volumes_of_R"] = {
            "volumes": len(zeros),
            "mean": round(float(np.mean(zeros)), 5),
            "by_sample": [round(float(v), 5) for v in np.mean(zeros, axis=0)],
        }
    truth_path = places.truth_path(places.EYE_THRESHOLD, root)
    if truth_path.exists():
        with np.load(truth_path) as held:
            k = held["k"]
            labels = {name: held[f"label_{name}"] for name in ("lumen", "large", "capillary")}
        artery_only = (k == 1).any(axis=0) & ~(k == 2).any(axis=0)
        vein_only = (k == 2).any(axis=0) & ~(k == 1).any(axis=0)
        found["eye_6006"] = {
            "K_voxels_artery_and_vein": [int((k == 1).sum()), int((k == 2).sum())],
            "commoner_kind_among_the_K_voxels": (
                "artery" if (k == 1).sum() >= (k == 2).sum() else "vein"
            ),
            "K2_pixels_artery_and_vein": [int(artery_only.sum()), int(vein_only.sum())],
            "commoner_kind_among_the_K2_pixels": (
                "artery" if artery_only.sum() >= vein_only.sum() else "vein"
            ),
            "dice_of_every_a_scan_marked": {
                name: round(2 * float(label.sum()) / (label.size + float(label.sum())), 4)
                for name, label in labels.items()
            },
        }
    return found


def tubes_of_the_tube_fields() -> dict[str, Any]:
    """For every tube field of the cache the number of its tubes and the share of them at
    30 um (addendum 2, 1.1 and 8.6), by ``tube_lengths.py`` with the instrument's Python
    (the network files are read there); printed for the report, read by no rule. The
    number of tubes is held against the count that the maker of the field wrote."""
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "tube_lengths.py"],
        cwd=places.HARNESS,
        env=env,
        capture_output=True,
        text=True,
        timeout=1800,
    )
    if done.returncode != 0:
        return {"ran": False, "exit": done.returncode, "output": done.stderr[-1500:]}
    found = json.loads(done.stdout)
    for field, numbers in found.items():
        counts = places.cache_root() / "tubes" / f"field{field}_counts.json"
        if counts.exists():
            numbers["tubes_by_the_count_of_the_maker_of_the_field"] = int(
                sum(json.loads(counts.read_text())["tubes"])
            )
    as_counted = all(
        numbers.get("tubes_by_the_count_of_the_maker_of_the_field", numbers["tubes"])
        == numbers["tubes"]
        for numbers in found.values()
    )
    return {
        "ran": True,
        "tubes_are_those_that_the_maker_counted": as_counted,
        "fields": found,
    }


def step_tubes() -> dict[str, Any]:
    """For every tube field and every training eye in the cache: the class voxels and the
    voxels with any lumen (protocol, 2.8); and for every tube field the number of its
    tubes and the share of them at 30 um (addendum 2, 1.1)."""
    root = places.cache_root()
    rows: dict[str, dict[str, int]] = {}
    for path in sorted((root / "truth").glob("field*.npz")):
        field = int(path.stem[5:])
        if field in places.EYES_TRAIN or places.is_tube_field(field):
            with np.load(path) as held:
                rows[str(field)] = {
                    "class_voxels": int((held["klass"] > 0).sum()),
                    "voxels_with_any_lumen": int((held["lumen"] > 0).sum()),
                }
    found: dict[str, Any] = {"passes": True, "fields": rows}
    groups = root / "tubes" / "groups.json"
    if groups.exists():
        found["table"] = json.loads(groups.read_text())
    found.update(anatomy_count(rows))
    tubes = tubes_of_the_tube_fields()
    found["tubes_of_every_tube_field_printed_for_S4"] = tubes
    found["passes"] = bool(tubes["ran"] and tubes["tubes_are_those_that_the_maker_counted"])
    return found


def anatomy_count(rows: dict[str, dict[str, int]]) -> dict[str, Any]:
    """The count that decides the word "anatomy" for R against N (protocol, 2.8): the
    mean number of class voxels of the tube fields against that of the training eyes
    6001 to 6005, within 10 %. Both means of the tube fields are held against it: the
    six fields 7001 to 7006 ("the tube fields" of 2.8) and the five that train arm N
    (7001 to 7005). The word may be used when both lie within the 10 %. No tube field is
    made again for it, and no number of 2.8 moves."""

    def mean_of(fields: tuple[int, ...]) -> float | None:
        held = [rows[str(f)]["class_voxels"] for f in fields if str(f) in rows]
        return float(np.mean(held)) if len(held) == len(fields) else None

    six = places.TUBES_TRAIN + (places.TUBE_THRESHOLD,)
    eyes, of_six, of_five = (
        mean_of(places.EYES_TRAIN),
        mean_of(six),
        mean_of(places.TUBES_TRAIN),
    )
    found: dict[str, Any] = {
        "training_eyes_counted": sum(str(f) in rows for f in places.EYES_TRAIN),
        "tube_fields_counted": sum(str(f) in rows for f in six),
        "mean_class_voxels": {
            "training_eyes_6001_to_6005": eyes,
            "tube_fields_7001_to_7006": of_six,
            "tube_fields_7001_to_7005": of_five,
            "training_eyes_by_the_count_of_version_2": CLASS_VOXELS_BY_THE_COUNT_OF_VERSION_2,
        },
    }
    if eyes is None or of_six is None or of_five is None:
        found["the_word_anatomy_may_be_used_for_R_against_N"] = (
            "not said: not every training eye and tube field is in this cache"
        )
        return found
    apart = {"7001_to_7006": of_six / eyes - 1.0, "7001_to_7005": of_five / eyes - 1.0}
    inside = {name: bool(abs(value) <= MOST_FROM_THE_EYES) for name, value in apart.items()}
    found["mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1"] = {
        name: round(value, 4) for name, value in apart.items()
    }
    found["within_10_percent_of_the_training_eyes"] = inside
    found["the_word_anatomy_may_be_used_for_R_against_N"] = all(inside.values())
    found["fields_are"] = "matched" if all(inside.values()) else "not matched"
    return found


def checks_of_the_maker() -> Any:
    """The maker's own checks (``volumes/checks.py``), loaded from its folder."""
    spec = importlib.util.spec_from_file_location(
        "checks_of_the_maker", places.VOLUMES_CODE / "checks.py"
    )
    if spec is None or spec.loader is None:
        raise ImportError("volumes/checks.py cannot be loaded.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


C5_PROGRAM = """
import json, os, sys
opened = []
def note(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        opened.append(os.path.abspath(os.fsdecode(args[0])))
sys.addaudithook(note)
import volumes
eye = volumes.open_eye({prefix!r})
found = {{"digests": {{f: volumes.digests(volumes.scan(eye, f, {q}, with_chain=False))
                      for f in volumes.FAMILIES}}}}
found["loaded"] = [str(getattr(m, "__file__", "") or "") for m in list(sys.modules.values())]
found["opened"] = sorted(set(opened))
print(json.dumps(found))
"""


def step_c5(rows: list[dict[str, Any]], out: Path, q: int = 0) -> dict[str, Any]:
    """C5 by the maker's own check, for every family of the maker: (a) the text of the
    volume maker imports nothing of the truth, and a run of it loads no module from the
    directory of the truth and opens no file in it; (b) scan ``q`` of eye 6006 made
    again, in a copy of the maker that has no ``truth/`` directory beside it, has the
    digests of the first run (``rows``: the volume and the noise-free tail)."""
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    copy = out / "c5_copy"
    shutil.rmtree(copy, ignore_errors=True)
    (copy / "volumes").mkdir(parents=True)
    for name in ("volumes.py", "families.json"):
        shutil.copy(places.VOLUMES_CODE / name, copy / "volumes" / name)
    (copy / "protocol").mkdir()
    shutil.copy(places.PROTOCOL, copy / "protocol" / "protocol.md")
    program = C5_PROGRAM.format(prefix=str(places.network_prefix(places.EYE_THRESHOLD)), q=q)
    again = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "-c", program],
        cwd=copy / "volumes",
        env=env,
        capture_output=True,
        text=True,
        timeout=1800,
    )
    if again.returncode != 0:
        shutil.rmtree(copy, ignore_errors=True)
        return {"passes": False, "output": again.stderr[-1500:]}
    second = json.loads(again.stdout.strip().splitlines()[-1])
    first = {row["family"]: row["digests"] for row in rows if row["q"] == q}
    checks = checks_of_the_maker()
    source = (places.VOLUMES_CODE / "volumes.py").read_text()
    by_family = {
        family: checks.c5(
            source, second["loaded"], second["opened"], first.get(family), digests
        )
        for family, digests in second["digests"].items()
    }
    not_made_first = sorted(set(second["digests"]) - set(first))
    shutil.rmtree(copy, ignore_errors=True)
    one = next(iter(by_family.values()))
    return {
        "passes": bool(by_family)
        and not not_made_first
        and all(found["passes"] for found in by_family.values()),
        "scan": q,
        "families": sorted(by_family),
        "families_without_a_first_run": not_made_first,
        "passes_a": all(found["passes_a"] for found in by_family.values()),
        "same_digests_without_the_truth_directory": {
            family: found["same_digests_without_the_truth"]
            for family, found in by_family.items()
        },
        "imports_of_the_truth_in_volumes_py": one["imports_of_the_truth"],
        "imports_by_a_name_made_at_run_time": one["imports_by_a_name_made_at_run_time"],
        "modules_loaded_from_truth": one["modules_loaded_from_the_truth"],
        "files_opened_in_truth": one["files_opened_in_the_truth"],
        "files_opened_by_the_second_run": len(second["opened"]),
    }


def verdict_of_the_checks(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """What the gate asks of C1 to C4 (addendum 1, B.6 and E.3), from the rows of the
    maker's ``run_checks.py``, which holds every scan to the checks as the addendum
    restates them: fixed, random and held pass C1 to C4 in every scan; as built fails
    C1, C2, C3 and C4 in every scan, and C3 by its second half (the exact zeros below
    the zones). The scans without tails of arm R0 are printed beside and not asked: they
    are scans of the random family with the tail weight 0."""
    by_family: dict[str, dict[str, list[bool]]] = {}
    by_part: dict[str, dict[str, list[bool]]] = {}
    pairs: dict[str, dict[str, list[int]]] = {}
    for row in rows:
        for check in CHECKS:
            by_family.setdefault(row["family"], {}).setdefault(check, []).append(
                bool(row["passes"][check])
            )
        for part, passed in row.get("passes_by_part", {}).items():
            by_part.setdefault(row["family"], {}).setdefault(part, []).append(bool(passed))
        for name, count in pairs_read(row).items():
            pairs.setdefault(row["family"], {}).setdefault(name, []).append(count)
    not_made = [family for family in FORMED + (CONTROL,) if family not in by_family]
    formed_pass = not not_made and all(
        all(by_family[family][check]) for family in FORMED for check in CHECKS
    )
    formed_read = not not_made and all(
        min(counts) >= 1 for family in FORMED for counts in pairs[family].values()
    )
    as_built_fails = {
        check: CONTROL in by_family and not any(by_family[CONTROL][check]) for check in CHECKS
    }
    second_half = by_part.get(CONTROL, {}).get("C3ii", [])
    as_built_fails["C3 by its second half"] = bool(second_half) and not any(second_half)
    return {
        "passes": bool(formed_pass and formed_read and all(as_built_fails.values())),
        "scans": len(rows),
        "families_not_made": not_made,
        "passes_by_family_and_check": by_family,
        "passes_by_family_and_part": by_part,
        "fixed_random_held_pass_C1_to_C4": bool(formed_pass),
        "fixed_random_held_read_a_pair_in_every_scan": bool(formed_read),
        "pairs_of_samples_read_by_family": pairs,
        "as_built_fails_in_every_scan": as_built_fails,
        "the_first_half_of_C3_alone_would_pass_as_built_in_scans": int(
            sum(by_part.get(CONTROL, {}).get("C3i", []))
        ),
        "scans_without_tails_pass_printed_and_not_asked": by_family.get(places.NO_TAIL),
    }


PAIRS_READ = {
    "C1": ("C1", "pairs_read"),
    "C2a": ("C2", "pairs_of_neighbours_read"),
    "C2b": ("C2", "pairs_three_apart_read"),
}


def pairs_read(row: dict[str, Any]) -> dict[str, int]:
    """How many pairs of samples C1, C2 (a) and C2 (b) read in a scan, from a row of the
    maker's ``run_checks.py``; 0 where the row does not say. A check that reads no pair
    passes unread (C1 with fewer voxels with the tail label than asked in every pair, C2
    with fewer A-scans), so the gate asks a formed family for one pair or more."""
    checks = row.get("checks", {})
    return {
        name: int(checks.get(check, {}).get(key) or 0)
        for name, (check, key) in PAIRS_READ.items()
    }


def cached_volume_digest(field: int, family: str, q: int) -> str | None:
    """SHA-256 of the bytes of the cached volume of a scan; None where the cache has none."""
    path = places.volume_path(field, family, q)
    if not path.exists():
        return None
    with np.load(path, allow_pickle=False) as held:
        return hashlib.sha256(np.ascontiguousarray(held["volume"]).tobytes()).hexdigest()


def cached_against_made(rows: list[dict[str, Any]], whole: bool) -> dict[str, Any]:
    """The checks are on the volumes that are trained on (first gate, fault 7): the
    volume of every scan of eye 6006 that the checks made has the SHA-256 of the bytes of
    the cached volume of that scan. With ``whole`` every volume of eye 6006 that the
    experiment needs must have been made and held so."""
    same: dict[str, bool] = {}
    for row in rows:
        digest = cached_volume_digest(places.EYE_THRESHOLD, row["family"], row["q"])
        if digest is not None:
            same[f"{row['family']}_q{row['q']}"] = digest == row["digests"]["volume"]
    needed = [
        f"{row['family']}_q{row['q']}"
        for row in places.needed_volumes()
        if row["field"] == places.EYE_THRESHOLD
    ]
    not_held = [name for name in needed if name not in same] if whole else []
    return {
        "passes": bool(same) and all(same.values()) and not not_held,
        "cached_volumes_held_against_the_scans_made": len(same),
        "with_other_bytes": sorted(name for name, equal in same.items() if not equal),
        "needed_and_not_held": not_held,
    }


def rows_of_the_makers_checks(
    target: Path, eye: int, scans: tuple[int, ...], families: tuple[str, ...] | None = None
) -> tuple[list[dict[str, Any]] | None, dict[str, Any]]:
    """The rows that the maker's ``run_checks.py`` writes for scans of one eye (every
    family of the maker, or those named); or None, with what the script said."""
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    command = ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "run_checks.py"]
    command += [str(target), str(eye), ",".join(str(q) for q in scans)]
    if families:
        command.append(",".join(families))
    done = subprocess.run(
        command,
        cwd=places.VOLUMES_CODE,
        env=env,
        capture_output=True,
        text=True,
        timeout=3600,
    )
    if done.returncode != 0:
        return None, {"passes": False, "exit": done.returncode, "output": done.stderr[-1500:]}
    return json.loads(target.read_text()), {}


def first_scans_with_noise_anew(
    rows: dict[str, dict[str, str]],
) -> dict[str, tuple[int, int] | None]:
    """For the random and for the held family the first scan with r = 0 among the eyes
    6001 to 6005, in the order of the cache's list (the field, then q): the scans whose
    noise is drawn anew for every sample, which is version 2's rule itself and which a
    fifth of all random and held scans have (amendment A17, point 4)."""
    first: dict[str, tuple[int, int] | None] = {}
    for family in ("random", "held"):
        anew = sorted(
            (int(row["field"]), int(row["q"]))
            for row in rows.values()
            if row["family"] == family
            and int(row["field"]) in places.EYES_TRAIN
            and row.get("noise_r") not in (None, "")
            and float(row["noise_r"]) == 0.0
        )
        first[family] = anew[0] if anew else None
    return first


def step_noise_anew(out: Path) -> dict[str, Any]:
    """C1 to C4, by the maker's checks, on the first random and on the first held scan
    with r = 0 among the eyes 6001 to 6005 that the cache holds: each passes all four,
    and its volume has the bytes of the cached one. Where a family has no such scan in
    the cache there is nothing to read, and the step says so."""
    found: dict[str, Any] = {"passes": True, "first_scan_with_r_0": {}}
    for family, where in first_scans_with_noise_anew(index_rows(places.cache_root())).items():
        if where is None:
            found["first_scan_with_r_0"][
                family
            ] = "none among the eyes 6001 to 6005 in this cache"
            continue
        found["first_scan_with_r_0"][family] = one = checked_scan(
            out, where[0], where[1], family
        )
        found["passes"] = bool(found["passes"] and one["passes"] and one.get("noise_r") == 0)
    return found


def checked_scan(out: Path, eye: int, q: int, family: str) -> dict[str, Any]:
    """One scan of an eye made anew and held to C1 to C4 by the maker's checks, with its
    volume held against the cached one."""
    rows, failed = rows_of_the_makers_checks(
        out / f"checks_eye{eye}_{family}_q{q}.json", eye, (q,), (family,)
    )
    if rows is None:
        return {"eye": eye, "q": q, **failed}
    row = rows[0]
    same = cached_volume_digest(eye, family, q) == row["digests"]["volume"]
    return {
        "eye": eye,
        "q": q,
        "instrument_seed": row["instrument_seed"],
        "noise_r": row["physics"].get("noise_r"),
        "passes_C1_to_C4": {check: bool(row["passes"][check]) for check in CHECKS},
        "passes_by_part": row.get("passes_by_part"),
        "pairs_of_samples_read": pairs_read(row),
        "cached_volume_has_the_bytes_of_the_scan_made": bool(same),
        "passes": bool(all(row["passes"][check] for check in CHECKS) and same),
    }


def step_checks(out: Path, few: bool = False) -> dict[str, Any]:
    """C1 to C4 on the scans of eye 6006 in every family of the maker
    (``volumes/run_checks.py``: the six scans; with ``few`` the scans of which the cache
    holds a volume), the cached volumes against the scans made, and C5."""
    target = out / "checks_eye6006.json"
    scans: tuple[int, ...] = places.SCANS
    if few:
        scans = tuple(
            sorted(
                {
                    int(path.stem.split("_q")[1])
                    for path in (places.cache_root() / "volumes").glob(
                        f"*/field{places.EYE_THRESHOLD}_q*.npz"
                    )
                }
            )
        )
        if not scans:
            return {"passes": False, "why": "the cache holds no scan of eye 6006"}
    rows, failed = rows_of_the_makers_checks(target, places.EYE_THRESHOLD, scans)
    if rows is None:
        return failed
    found = verdict_of_the_checks(rows)
    without_a_piece: dict[str, list[float]] = {}
    for row in rows:
        share = row["counts"].get("share_of_gathered_signal_in_sources_without_a_piece")
        if share is not None:
            without_a_piece.setdefault(row["family"], []).append(round(float(share), 4))
    found["scans_of_eye_6006"] = list(scans)
    found["cached_volumes_are_the_scans_checked"] = cached_against_made(rows, not few)
    found["C5"] = step_c5(rows, out, scans[0])
    found["passes"] = bool(
        found["passes"]
        and found["cached_volumes_are_the_scans_checked"]["passes"]
        and found["C5"]["passes"]
    )
    found["share_of_gathered_signal_in_sources_without_a_piece"] = without_a_piece
    found["file"] = str(target)
    return found


def frozen() -> dict[str, Any]:
    """What is frozen before training, each with its SHA-256 (protocol, section 6): the
    protocol, its addenda and its two helper files, the split, and every file of the
    cache (truth files, volumes, pictures, the tube table and the tube fields)."""
    listed = places.cache_root() / "digests.json"
    return {
        "protocol.md": places.sha256_of(places.PROTOCOL),
        "addenda": places.addenda_in_force(),
        "maker": places.maker_digest(),
        "helpers": {
            name: places.sha256_of(places.EXP / "protocol" / name) for name in places.HELPERS
        },
        "split": {
            "train": list(places.EYES_TRAIN),
            "threshold": places.EYE_THRESHOLD,
            "test": list(places.EYES_TEST),
            "tube_fields_train": list(places.TUBES_TRAIN),
            "tube_field_threshold": places.TUBE_THRESHOLD,
        },
        "cache_files": json.loads(listed.read_text())["files"] if listed.exists() else {},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--few", action="store_true")
    args = parser.parse_args()
    few = args.few
    if few and "EXP3D_CACHE" not in os.environ:
        os.environ["EXP3D_CACHE"] = str(places.HARNESS / "cache_few")
    out = places.GATE / ("trial_few" if few else "trial")
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    os.environ["EXP3D_RUNS"] = str(out)
    places.guard("gate")
    started = time.time()
    steps: dict[str, Any] = {}

    def step(name: str, make: Any) -> None:
        began = time.time()
        steps[name] = make()
        steps[name]["seconds"] = round(time.time() - began, 1)
        print(
            f"{'pass' if steps[name]['passes'] else 'FAIL'}  {name}  ({steps[name]['seconds']} s)",
            flush=True,
        )

    step("1 protocol and addenda", step_protocol)
    step("1b the maker's table names the addenda in force", step_maker_table)
    step("2 self-test of the scorers", step_selftest)
    step("2b the tests with PyTorch", step_torch_tests)
    step("2c the gate's own planted cases for three scores", step_planted)
    step("3 digests of the cache", lambda: step_cache(few))
    step("4 a training on one eye", lambda: step_training(out))

    def thresholds_and_scoring() -> dict[str, Any]:
        """The trial run of step 4 through the thresholds (role train) and through the
        scoring code (role score), so that step 5 lists what both open. The scoring code
        is given a held scan of the threshold eye: no test eye is read before the queue's
        own test step."""
        run = out / "R_trial"
        found: dict[str, Any] = {"passes": True}
        cache = places.cache_root()
        threshold = sorted(
            (cache / "volumes" / "random").glob(f"field{places.EYE_THRESHOLD}_q*.npz")
        )
        test = sorted(
            (cache / "volumes" / "held").glob(f"field{places.EYE_THRESHOLD}_q*.npz")
        )
        if not threshold or not test or not (run / "record.json").exists():
            return {
                "passes": False,
                "why": "no trial run, threshold scan or test scan in the cache",
            }
        for what, arguments, log in (
            (
                "threshold",
                ["--scans", threshold[0].stem.split("_q")[1]],
                "opened_threshold.json",
            ),
            (
                "test",
                [
                    "--scans",
                    test[0].stem.split("_q")[1],
                    "--fields",
                    str(places.EYE_THRESHOLD),
                    "--main-only",
                ],
                "opened_score.json",
            ),
        ):
            code, tail = torch_python(["evaluate.py", what, str(run)] + arguments, out / log)
            found[what] = "ran" if code == 0 else tail
            found["passes"] = found["passes"] and code == 0
        return found

    step("4b thresholds and scoring of the trial run", thresholds_and_scoring)
    step("5a closed places and test eyes are refused", step_refusals)
    step("5b every file that was opened", lambda: step_opened(out))
    step("6 the test eyes in the text of the code", step_test_eyes_in_the_text)
    step("6b every read of a test eye in the record of processes", step_reads_of_a_test_eye)
    step("7 tube fields beside the training eyes", step_tubes)
    step(
        "8 C1 to C5 on eye 6006" + (" (the scans that the few volumes hold)" if few else ""),
        lambda: step_checks(out if few else places.GATE, few),
    )
    step(
        "8b C1 to C4 on the first random and held scan with r = 0",
        lambda: step_noise_anew(out if few else places.GATE),
    )
    step("9 printed for the report", lambda: step_printed(out if few else places.GATE))
    timing = places.HARNESS / "timing.json"
    gate = {
        "what": "the gate of experiment 3D-1"
        + (", on a few volumes only: it opens no queue" if few else ""),
        "few_volumes_only": few,
        "passes": all(found["passes"] for found in steps.values()),
        "protocol_sha256": steps["1 protocol and addenda"]["protocol_sha256"],
        "addenda_in_force": steps["1 protocol and addenda"]["addenda_in_force"],
        "ready_for_the_cache_sha256": steps["1 protocol and addenda"][
            "ready_for_the_cache_sha256"
        ],
        "maker_sha256": places.maker_digest()["maker_sha256"],
        "cache_digests_sha256": steps["3 digests of the cache"].get("digests_file_sha256"),
        "cache_index_sha256": steps["3 digests of the cache"].get("index_sha256"),
        "frozen": frozen(),
        "steps": steps,
        "one_training_step_and_one_evaluation_timed": (
            json.loads(timing.read_text()) if timing.exists() else None
        ),
        "seconds": round(time.time() - started, 1),
        "written": places.utc(),
        "load_average": list(os.getloadavg()),
    }
    target = places.GATE / ("gate_few.json" if few else "gate.json")
    target.write_text(json.dumps(gate, indent=1))
    lines = [
        "# Gate of experiment 3D-1" + (" on a few volumes (opens no queue)" if few else ""),
        "",
        f"Written {gate['written']} by harness/gate.py. Verdict: {'PASSES' if gate['passes'] else 'DOES NOT PASS'}.",
        "",
    ] + [
        f"- {'pass' if found['passes'] else 'FAIL'}: {name}" for name, found in steps.items()
    ]
    lines += ["", f"Every number is in {target.name}.", ""]
    (places.GATE / ("report_few.md" if few else "report.md")).write_text("\n".join(lines))
    shutil.rmtree(out / "R_trial" / "answers_own", ignore_errors=True)
    print(f"{'THE GATE PASSES' if gate['passes'] else 'THE GATE DOES NOT PASS'}: {target}")
    return 0 if gate["passes"] else 1


if __name__ == "__main__":
    sys.exit(main())

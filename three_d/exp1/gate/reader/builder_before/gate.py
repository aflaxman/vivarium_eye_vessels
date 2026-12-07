"""The gate of experiment 3D-1: what must hold before the queue starts (protocol, 2.7,
2.8, 6 and 12.7).

    gate.py                 # the gate of the queue: the whole cache; writes gate/gate.json
    gate.py --few           # on the cache of a few volumes; writes gate/gate_few.json

Run with the Python that holds PyTorch. The steps:

1. the protocol, its helper files and its addenda have the digests that are fixed;
2. the self-test of the two scorers passes on the planted volumes;
3. every file of the cache has the digest that the cache's list names (the whole gate:
   the 222 volumes, 14 truth files, 48 pictures and the tube table are all there);
4. the 3D network and the 2D network train on one eye for 100 steps and their loss falls;
5. no code path opens a closed place or a file of a real data set: three tries are
   refused, and every file that the trial training, the thresholds and the scoring
   code (on a scan of the threshold eye) opened is listed;
6. the test eyes are read by the scoring code only: by the code's text, by three tries
   that are refused, by the list of files of step 5, and by the record of processes
   (``torch_processes.log``): every run of the scoring code on a test eye is listed, and
   any but the two of the trial of 03:58 UTC on 5 December 2026 is a fault (amendment
   A14; the gate runs before the queue's own step on the test eyes);
7. the tube fields beside the training eyes: class voxels and voxels with any lumen;
8. (the whole gate only) the checks C1 to C4 on the six scans of eye 6006 in each family,
   by ``volumes/run_checks.py``, and C5 in a copy of the directories without ``truth/``;
9. printed for the report, with no rule reading it (addendum 1, E.3): the share of bytes
   equal to 0 in the training volumes of R, the commoner kind among the K voxels and the
   K2 pixels of eye 6006, and the Dice of "every A-scan marked" on the three 2D labels.

The whole gate passes only if every step passes. ``--few`` cannot open the queue: its
file says ``few_volumes_only`` and the queue refuses it.
"""

from __future__ import annotations

import argparse
import ast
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
import selftest

TRIAL_STEPS = 100
TRIAL_EYE = 6001
CHECKS = ("C1", "C2", "C3", "C4")
FORMED = ("fixed", "random", "held")
MOST_FROM_THE_EYES = 0.10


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
    return {
        "passes": digest == places.PROTOCOL_SHA256
        and all(helpers.values())
        and all(entry["digest_file_agrees"] == "True" for entry in addenda),
        "protocol_sha256": digest,
        "helpers_have_their_frozen_digests": helpers,
        "addenda_in_force": addenda,
        "ready_for_the_cache": places.READY.exists(),
        "ready_for_the_cache_sha256": (
            places.sha256_of(places.READY) if places.READY.exists() else None
        ),
    }


def step_selftest() -> dict[str, Any]:
    failures = selftest.run(verbose=False)
    return {"passes": not failures, "cases": len(selftest.cases()), "failures": failures}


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
    found["passes"] = not wrong and not missing and (few or places.READY.exists())
    found["digests_file_sha256"] = places.sha256_of(path)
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
    for arm in ("R", "2D-V"):
        run = out / f"{arm}_trial"
        code, tail = torch_python(
            ["train.py", arm, "0", "--steps", str(TRIAL_STEPS), "--fields", str(TRIAL_EYE)]
            + ["--scans", ",".join(str(q) for q in cached), "--out", str(run)],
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
            "scans": cached,
        }
        found["passes"] = found["passes"] and last < first
    return found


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
    return {"passes": not faults, "reads_of_a_test_eye": reads, "faults": faults}


def step_printed() -> dict[str, Any]:
    """What addendum 1 (E.3) has the gate print, from what the cache holds."""
    root = places.cache_root()
    found: dict[str, Any] = {"passes": True}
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


def step_tubes() -> dict[str, Any]:
    """For every tube field and every training eye in the cache: the class voxels and the
    voxels with any lumen (protocol, 2.8)."""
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
    eyes = [v["class_voxels"] for f, v in rows.items() if int(f) in places.EYES_TRAIN]
    tubes = [v["class_voxels"] for f, v in rows.items() if places.is_tube_field(int(f))]
    found: dict[str, Any] = {"passes": True, "fields": rows}
    groups = root / "tubes" / "groups.json"
    if groups.exists():
        found["table"] = json.loads(groups.read_text())
    found["tube_fields_counted"], found["training_eyes_counted"] = len(tubes), len(eyes)
    if eyes and tubes:
        apart = float(np.mean(tubes)) / float(np.mean(eyes)) - 1.0
        found["mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1"] = round(apart, 4)
        by_count = 117774
        found["mean_class_voxels_of_the_tube_fields_over_the_protocols_count_less_1"] = round(
            float(np.mean(tubes)) / by_count - 1.0, 4
        )
        whole = (
            len(eyes) == len(places.EYES_TRAIN) and len(tubes) == len(places.TUBES_TRAIN) + 1
        )
        found["the_word_anatomy_may_be_used_for_R_against_N"] = (
            bool(abs(apart) <= MOST_FROM_THE_EYES)
            if whole
            else "not said: not every training eye and tube field is in this cache"
        )
    return found


def step_c5(rows: list[dict[str, Any]], out: Path) -> dict[str, Any]:
    """C5: (a) the volume maker imports nothing of the truth and loads no module from
    ``truth/``; (b) scan 0 of eye 6006 made again, in a copy of the maker that has no
    ``truth/`` directory beside it, has the digests of the first run (``rows``)."""
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    copy = out / "c5_copy"
    shutil.rmtree(copy, ignore_errors=True)
    (copy / "volumes").mkdir(parents=True)
    for path in places.VOLUMES_CODE.glob("*"):
        if path.name in ("volumes.py", "families.json"):
            shutil.copy(path, copy / "volumes" / path.name)
    (copy / "protocol").mkdir()
    shutil.copy(places.PROTOCOL, copy / "protocol" / "protocol.md")
    program = (
        "import json, sys, volumes\n"
        f"eye = volumes.open_eye({str(places.network_prefix(places.EYE_THRESHOLD))!r})\n"
        "found = {f: volumes.digests(volumes.scan(eye, f, 0, with_chain=False)) for f in volumes.FAMILIES}\n"
        "found['modules_from_truth'] = [m for m in sys.modules.values() if 'truth' in str(getattr(m, '__file__', '') or '').split('/')]\n"
        "print(json.dumps(found, default=str))\n"
    )
    again = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "-c", program],
        cwd=copy / "volumes",
        env=env,
        capture_output=True,
        text=True,
        timeout=1800,
    )
    c5: dict[str, Any] = {"passes": False}
    if again.returncode == 0:
        second = json.loads(again.stdout.strip().splitlines()[-1])
        first = {row["family"]: row["digests"] for row in rows if row["q"] == 0}
        same = {family: second[family] == first[family] for family in first}
        tree = ast.parse((places.VOLUMES_CODE / "volumes.py").read_text())
        imports = [
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        ] + [node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
        of_truth = [
            name
            for name in imports
            if name.split(".")[0] in ("tubes", "field_truth", "joined", "truth")
        ]
        c5 = {
            "passes": all(same.values())
            and not of_truth
            and not second["modules_from_truth"],
            "same_digests_without_the_truth_directory": same,
            "imports_of_the_truth_in_volumes_py": of_truth,
            "modules_loaded_from_truth": second["modules_from_truth"],
        }
    else:
        c5["output"] = again.stderr[-1500:]
    shutil.rmtree(copy, ignore_errors=True)
    return c5


def step_checks(out: Path) -> dict[str, Any]:
    """C1 to C4 on the six scans of eye 6006 in every family (``volumes/run_checks.py``)
    and C5 (b): scan 0 again in a copy of the code without ``truth/``."""
    target = out / "checks_eye6006.json"
    env = child_env()
    env["PYTHONPATH"] = str(places.INSTRUMENT_SRC)
    scans = ",".join(str(q) for q in places.SCANS)
    done = subprocess.run(
        ["nice", "-n", "15", places.PYTHON_INSTRUMENT, "-B", "run_checks.py", str(target)]
        + [str(places.EYE_THRESHOLD), scans],
        cwd=places.VOLUMES_CODE,
        env=env,
        capture_output=True,
        text=True,
        timeout=3600,
    )
    if done.returncode != 0:
        return {"passes": False, "exit": done.returncode, "output": done.stderr[-1500:]}
    rows = json.loads(target.read_text())
    by_family: dict[str, dict[str, list[bool]]] = {}
    for row in rows:
        for check in CHECKS:
            by_family.setdefault(row["family"], {}).setdefault(check, []).append(
                row["passes"][check]
            )
    without_a_piece: dict[str, list[float]] = {}
    for row in rows:
        share = row["counts"].get("share_of_gathered_signal_in_sources_without_a_piece")
        if share is not None:
            without_a_piece.setdefault(row["family"], []).append(round(float(share), 4))
    formed_pass = all(all(by_family[family][check]) for family in FORMED for check in CHECKS)
    as_built_fails = {check: not any(by_family["as_built"][check]) for check in CHECKS}

    c5 = step_c5(rows, out)
    return {
        "passes": formed_pass and all(as_built_fails.values()) and c5["passes"],
        "scans": len(rows),
        "passes_by_family_and_check": by_family,
        "fixed_random_held_pass_C1_to_C4": formed_pass,
        "as_built_fails_in_every_scan": as_built_fails,
        "C5": c5,
        "share_of_gathered_signal_in_sources_without_a_piece": without_a_piece,
        "file": str(target),
    }


def frozen() -> dict[str, Any]:
    """What is frozen before training, each with its SHA-256 (protocol, section 6): the
    protocol, its addenda and its two helper files, the split, and every file of the
    cache (truth files, volumes, pictures, the tube table and the tube fields)."""
    listed = places.cache_root() / "digests.json"
    return {
        "protocol.md": places.sha256_of(places.PROTOCOL),
        "addenda": places.addenda_in_force(),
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
    step("2 self-test of the scorers", step_selftest)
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
    if not few:
        step("8 C1 to C5 on eye 6006", lambda: step_checks(places.GATE))
    step("9 printed for the report", step_printed)
    timing = places.HARNESS / "timing.json"
    gate = {
        "what": "the gate of experiment 3D-1"
        + (", on a few volumes only: it opens no queue" if few else ""),
        "few_volumes_only": few,
        "passes": all(found["passes"] for found in steps.values()),
        "protocol_sha256": steps["1 protocol and addenda"]["protocol_sha256"],
        "addenda_in_force": steps["1 protocol and addenda"]["addenda_in_force"],
        "cache_digests_sha256": steps["3 digests of the cache"].get("digests_file_sha256"),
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

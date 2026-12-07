"""Faults planted one at a time in a copy of the mended harness of experiment 3D-1, and
whether a test of the mend notices each.

    plant_faults.py --mended COPY --before COPY_AS_IT_STANDS --work DIR --out FILE [NAME ...]

For each fault the files of the mended copy are copied afresh into ``DIR/tree/harness``,
one text is replaced (it must stand there exactly once), and the tests of
``test_step_11_at_the_steps_of_the_row.py`` are run there under pytest, but for the two
that start some hundred processes on steps 1 to 10 (they are run for the fault that
changes steps 1 to 10). Then ``quick.py`` is run on the same copy. Every runs folder is
made up; nothing is trained or scored.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
TESTS = "test_step_11_at_the_steps_of_the_row.py"
ON_STEPS_1_TO_10 = (
    "test_steps_1_to_10_print_the_same_bytes_as_the_harness_as_it_stood",
    "test_a_dry_run_by_its_plain_command_differs_in_the_reading_of_the_clock_alone",
)
THE_LIST = "test_the_list_of_step_11_is_what_it_was_where_the_steps_were_those_of_the_row"
BY_THE_ARM = """def steps_of_the_arm(arm: str) -> int:
    path = places.runs_root() / "trained_out.json"
    words = (json.loads(path.read_text()) if path.exists() else {}).get("at_2000", {})
    late = {name for name, found in words.items() if found["word"] == "not trained out"}
    return TWIN if arm in trained_again(late, ORDER_3D + places.ARMS_2D) else STEPS


def arms_of_step_11("""
HELPER = ("def arms_of_step_11(", BY_THE_ARM)
THE_STEPS = """        for steps in sorted(
            {steps_of_the_row(name) for name in readings if arm in places.READINGS[name]}
        )
"""
THE_NAMES = """    names = [
        run_dir(arm, seed, steps).name
        for arm, seed, steps in runs_at_the_steps_of_the_rows(readings, arms)
    ]
"""
THE_THRESHOLD = """    for arm, seed, steps in new:
        run = run_dir(arm, seed, steps)
"""
Change = tuple[str, str]

# name: (what it is, whether it changes which runs are made, the file, the replacements)
FAULTS: dict[str, tuple[str, bool, str, list[Change]]] = {
    "01_steps_of_the_arm_again": (
        "the row's steps are taken from the arm again, as step 11 was built",
        True,
        "run_queue.py",
        [HELPER, (THE_STEPS, "        for steps in [steps_of_the_arm(arm)]\n")],
    ),
    "02_any_arm_late": (
        "'any arm late' for 'an arm of the row late'",
        True,
        "run_queue.py",
        [
            (
                "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n",
                "    return TWIN if late else STEPS\n",
            )
        ],
    ),
    "03_the_lower_steps_of_two_rows_dropped": (
        "of two rows that read an arm at different steps, only the higher steps are kept",
        True,
        "run_queue.py",
        [(THE_STEPS, THE_STEPS.rstrip("\n") + "[-1:]\n")],
    ),
    "04_the_higher_steps_of_two_rows_dropped": (
        "of two rows that read an arm at different steps, only the lower steps are kept",
        True,
        "run_queue.py",
        [(THE_STEPS, THE_STEPS.rstrip("\n") + "[:1]\n")],
    ),
    "05_a_run_listed_twice": (
        "an arm of two rows at the same steps is listed twice",
        True,
        "run_queue.py",
        [
            (
                THE_STEPS,
                THE_STEPS.replace("{steps_of", "[steps_of").replace("[name]}", "[name]]"),
            )
        ],
    ),
    "06_seed_3_without_seed_4": (
        "seed 3 without seed 4",
        True,
        "run_queue.py",
        [
            (
                "        for seed in SEEDS_OF_STEP_11\n    ]",
                "        for seed in SEEDS_OF_STEP_11[:1]\n    ]",
            )
        ],
    ),
    "07_the_freeze_gathers_the_names_of_the_arm": (
        "the names written down for the second freeze are those of the arm's steps",
        False,
        "run_queue.py",
        [
            HELPER,
            (
                THE_NAMES,
                "    names = [\n        run_dir(arm, seed, steps_of_the_arm(arm)).name\n"
                "        for arm in arms\n        for seed in SEEDS_OF_STEP_11\n    ]\n",
            ),
        ],
    ),
    "08_the_freeze_reads_another_name": (
        "freeze.runs_of_step_11 takes the names without their steps",
        False,
        "freeze.py",
        [
            (
                '    return list(json.loads(path.read_text()).get("runs", [])) if path.exists() else []',
                '    names = json.loads(path.read_text()).get("runs", []) if path.exists() else []\n'
                '    return [name.removesuffix("_4000") for name in names]',
            )
        ],
    ),
    "09_a_cut_arm_given_seeds": (
        "an arm that was cut is given seeds 3 and 4",
        True,
        "run_queue.py",
        [("        if arm not in three + two:\n", "        if False:\n")],
    ),
    "10_an_arm_of_one_seed_given_seeds": (
        "an arm whose seeds 1 and 2 were cut is given seeds 3 and 4",
        True,
        "run_queue.py",
        [("        if seeds_of(arm, cut) != SEEDS:\n", "        if False:\n")],
    ),
    "11_s2x_let_through": (
        "S2x is let through",
        True,
        "run_queue.py",
        [('READINGS_THAT_CALL_NO_SEEDS = ("S2x",)', "READINGS_THAT_CALL_NO_SEEDS = ()")],
    ),
    "12_the_2d_arm_forgotten": (
        "the 2D arm of a row gets no seeds",
        True,
        "run_queue.py",
        [
            (
                "        for arm in arms\n        for steps in sorted(",
                "        for arm in arms\n        if arm not in places.ARMS_2D\n"
                "        for steps in sorted(",
            )
        ],
    ),
    "13_the_threshold_job_with_the_steps_of_the_arm": (
        "the threshold job names the folder of the arm's steps",
        False,
        "run_queue.py",
        [
            HELPER,
            (
                THE_THRESHOLD,
                "    for arm, seed, steps in new:\n"
                "        run = run_dir(arm, seed, steps_of_the_arm(arm))\n",
            ),
        ],
    ),
    "14_the_test_job_with_the_steps_of_the_arm": (
        "the job on the test eyes names the folder of the arm's steps",
        False,
        "run_queue.py",
        [
            HELPER,
            (
                "    jobs += [test_job(arm, seed, steps, cut) for arm, seed, steps in new]\n",
                "    jobs += [\n        test_job(arm, seed, steps_of_the_arm(arm), cut) "
                "for arm, seed, steps in new\n    ]\n",
            ),
        ],
    ),
    "15_the_scorers_handed_the_answers_of_the_arm": (
        "both second-scorer jobs are handed the answers of the folders of the arm's steps",
        False,
        "run_queue.py",
        [
            HELPER,
            (
                "    of_runs = [run_dir(arm, seed, steps) for arm, seed, steps in new]\n",
                "    of_runs = [\n        run_dir(arm, seed, steps_of_the_arm(arm)) "
                "for arm, seed, steps in new\n    ]\n",
            ),
        ],
    ),
    "16_the_training_with_the_steps_of_the_arm": (
        "the trainings alone have the arm's steps; every later job has the row's",
        True,
        "run_queue.py",
        [
            HELPER,
            (
                "    jobs = [training(arm, seed, steps) for arm, seed, steps in new]\n",
                "    jobs = [\n        training(arm, seed, steps_of_the_arm(arm)) "
                "for arm, seed, steps in new\n    ]\n",
            ),
        ],
    ),
    "17_the_first_arm_of_the_row_alone": (
        "a row is read at 4,000 steps only where its first arm is late",
        True,
        "run_queue.py",
        [
            (
                "late & set(places.READINGS[reading]) else STEPS",
                "late & set(places.READINGS[reading][:1]) else STEPS",
            )
        ],
    ),
    "18_the_steps_of_rows_that_do_not_read_the_arm": (
        "an arm gets the steps of every row named, also of rows that do not read it",
        True,
        "run_queue.py",
        [
            (
                "{steps_of_the_row(name) for name in readings if arm in places.READINGS[name]}",
                "{steps_of_the_row(name) for name in readings}",
            )
        ],
    ),
    "19_both_steps_where_one_is_asked": (
        "an arm of a row at 4,000 steps gets its seeds at 2,000 as well, for nothing",
        True,
        "run_queue.py",
        [
            (
                THE_STEPS,
                THE_STEPS.rstrip("\n").rstrip(")").rstrip() + " | {STEPS}\n        )\n",
            )
        ],
    ),
    "20_before_queue_ended": (
        "step 11 starts before the first freeze has ended the queue",
        True,
        "run_queue.py",
        [
            (
                '        if why is None and not (runs / "QUEUE_ENDED").exists():\n',
                "        if False:\n",
            )
        ],
    ),
    "21_not_checked_read_as_late": (
        "an arm of the row that is 'not checked' counts as not trained out",
        True,
        "run_queue.py",
        [
            (
                '    late = {name for name, found in words.items() if found["word"] == "not trained out"}\n'
                "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n",
                '    late = {name for name, found in words.items() if found["word"] != "trained out"}\n'
                "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n",
            )
        ],
    ),
    "22_the_word_at_4000_read": (
        "the row's steps are read from the word at 4,000 steps",
        True,
        "run_queue.py",
        [
            (
                '.get("at_2000", {})\n'
                '    late = {name for name, found in words.items() if found["word"] == "not trained out"}\n'
                "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n",
                '.get("at_4000", {})\n'
                '    late = {name for name, found in words.items() if found["word"] == "not trained out"}\n'
                "    return TWIN if late & set(places.READINGS[reading]) else STEPS\n",
            )
        ],
    ),
    "23_steps_1_to_10_changed": (
        "a job of steps 1 to 10 is moved: the twins of the 2D references before those of 3D",
        False,
        "run_queue.py",
        [
            (
                "    jobs += [training(arm, 0, TWIN) for arm in three + two]\n",
                "    jobs += [training(arm, 0, TWIN) for arm in two + three]\n",
            )
        ],
    ),
}


def planted(mended: Path, tree: Path, name: str) -> str | None:
    """Copy the mended files afresh and plant one fault. Returns why it could not be."""
    harness = tree / "harness"
    for path in mended.iterdir():
        if path.is_file():
            shutil.copy2(path, harness / path.name)
    if name == "00_no_fault":
        return None
    _, _, file, changes = FAULTS[name]
    text = (harness / file).read_text()
    for old, new in changes:
        if text.count(old) != 1:
            return f"{old[:50]!r} stands {text.count(old)} times in {file}"
        text = text.replace(old, new)
    (harness / file).write_text(text)
    return None


def run(command: list[str], cwd: Path, env: dict[str, str]) -> tuple[int, str]:
    limited = ["bash", "-c", 'ulimit -v 6000000; exec timeout 600 nice -n 15 "$@"', "run"]
    done = subprocess.run(limited + command, cwd=cwd, env=env, capture_output=True, text=True)
    return done.returncode, done.stdout + done.stderr


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--mended", type=Path, required=True)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    mended, before, work = args.mended.resolve(), args.before.resolve(), args.work.resolve()
    tree = work / "tree"
    (tree / "harness").mkdir(parents=True, exist_ok=True)
    for link in ("protocol", "volumes", "truth", "src_octa"):
        if not (tree / link).is_symlink():
            (tree / link).symlink_to((mended.parent / link).resolve())
    if not (work / "tree_as_it_stands").is_symlink():
        (work / "tree_as_it_stands").symlink_to(before.parent)
    shutil.copy2(HERE / "digests_before.txt", work / "digests_before.txt")
    env = dict(os.environ, PYTHONPATH=str(tree / "src_octa" / "src"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2", OPENBLAS_NUM_THREADS="2")
    env.pop("EXP3D_RUNS", None)
    found: dict[str, Any] = (
        json.loads(args.out.read_text()) if args.out.exists() else {"faults": {}}
    )
    for name in args.names or ["00_no_fault", *FAULTS]:
        began = time.time()
        why = planted(mended, tree, name)
        if why:
            found["faults"][name] = {"not_planted": why}
            print(f"{name}: NOT PLANTED: {why}")
            continue
        what, changes_runs, file, _ = FAULTS.get(name, ("no fault", False, "", []))
        harness = tree / "harness"
        pytest = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rf"]
        pytest += [f"--basetemp={work / 'pytest'}"]
        stages = []
        if name.startswith("23"):
            code, said = run(pytest + ["-x", f"{TESTS}::{ON_STEPS_1_TO_10[0]}"], harness, env)
            stages.append("the first of the two tests on steps 1 to 10 alone")
        else:
            apart = [f"--deselect={TESTS}::{test}" for test in (*ON_STEPS_1_TO_10, THE_LIST)]
            code, said = run(pytest + [TESTS] + apart, harness, env)
            stages.append("the 19 tests that start no process")
        failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", said, flags=re.MULTILINE)))
        if not failed and not name.startswith("23"):
            code, more = run(pytest + [f"{TESTS}::{THE_LIST}"], harness, env)
            stages.append("the test of the list of step 11 in both copies")
            failed = sorted(set(re.findall(r"^FAILED \S+::(\S+)", more, flags=re.MULTILINE)))
            said += more
        summary = [
            line for line in said.splitlines() if re.search(r"\d+ (passed|failed)", line)
        ]
        shutil.rmtree(work / "quick", ignore_errors=True)
        quick = [
            sys.executable,
            "-B",
            str(HERE / "quick.py"),
            "--harness",
            str(tree / "harness"),
        ]
        quick += ["--before", str(before), "--work", str(work / "quick")]
        quick += ["--out", str(work / "quick.json")]
        quick_code, quick_said = run(quick, tree / "harness", env)
        found["faults"][name] = {
            "what": what,
            "changes_which_runs_are_made": changes_runs,
            "file": file,
            "pytest_exit_code": code,
            "tests_run": stages,
            "tests_that_failed": failed,
            "summary": [line.strip("= ") for line in summary] or [said[-300:]],
            "noticed_by_a_test_of_the_mend": bool(failed),
            "quick_exit_code": quick_code,
            "quick": quick_said.strip().splitlines()[-1:] if quick_said.strip() else [],
            "seconds": round(time.time() - began, 1),
        }
        args.out.write_text(json.dumps(found, indent=1))
        print(
            f"{name}: {len(failed)} tests failed ({found['faults'][name]['summary']}); "
            f"quick exit {quick_code} {found['faults'][name]['quick']}",
            flush=True,
        )
    shutil.rmtree(work / "pytest", ignore_errors=True)
    shutil.rmtree(work / "quick", ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

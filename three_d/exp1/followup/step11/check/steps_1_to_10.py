"""Steps 1 to 10 of the queue of experiment 3D-1 are what they were: ``run_queue.py --list``
and ``--dry-run`` without ``--step-11``, from the mended copy and from the copy as the
harness stands, on made-up runs folders, compared byte for byte.

    steps_1_to_10.py --harness COPY --before COPY_AS_IT_STANDS --work DIR --out FILE

Part 1 runs the command itself as a process of its own in each copy: every cut 0 to 6 under
each kind of ``trained_out.json`` of ``KINDS``. The dry run prints the time of the clock in
its first line: by its plain command the two prints are compared with that one time masked,
and under a clock held at one time every byte is compared. Part 2 calls ``main()`` of both
files in one process for all 256 sets of late arms and for no file, under every cut.
Nothing is trained or scored; every runs folder is made up.
"""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import itertools
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")
THE_CLOCK = re.compile(rb"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ")
HELD_CLOCK = (
    "import runpy, sys, time; then = time.gmtime(86400); time.gmtime = lambda *a: then; "
    "sys.argv[0] = 'run_queue.py'; runpy.run_path('run_queue.py', run_name='__main__')"
)


def words(runs: Path, late: tuple[str, ...] | None, **more: Any) -> None:
    runs.mkdir(parents=True, exist_ok=True)
    if late is None:
        return
    found = {
        arm: {"word": "not trained out" if arm in late else "trained out"} for arm in ARMS
    }
    found.update(more.pop("other", {}))
    (runs / "trained_out.json").write_text(
        json.dumps({"at_2000": found, "line": 0.95, **more})
    )


def under_way(runs: Path) -> None:
    """A queue that has ended, made up, with records of trainings and step 11 written."""
    words(runs, ("H",), at_4000={"R": {"word": "trained out"}, "H": {"word": "trained out"}})
    planted = {"L.all": 0.25, "U.all": 0.75}
    part = {"main": planted, "per_volume": {"made_up_volume.npz": planted}}
    for name, seconds in (
        ("2D-V_s0", 0.07),
        ("R_s0", 0.4),
        ("R_s0_4000", 0.41),
        ("R_s3", 0.4),
    ):
        (runs / name / "test_answers_own").mkdir(parents=True)
        record = {
            "arm": name.split("_s")[0],
            "finished": "then",
            "seconds_a_step_median": seconds,
            "threshold": {
                "own": {"thresholds": {"L": 0.5}, "per_volume": part["per_volume"]}
            },
            "test": {"by_threshold_set": {"own": part}},
        }
        (runs / name / "record.json").write_text(json.dumps(record))
    (runs / "QUEUE_ENDED").write_text("then\n")
    held = {"readings": ["S1", "S4"], "runs": ["R_s3", "R_s3_4000", "N_s3"], "starts": []}
    (runs / "step_11.json").write_text(json.dumps(held))


def by_a_budget(runs: Path) -> None:
    words(runs, ("N",))
    start = {"budget_stood": True, "budget_hours": 1e6, "queue_started_s": time.time()}
    (runs / "queue_start.json").write_text(json.dumps({**start, "written": "then"}))
    (runs / "cut.json").write_text(json.dumps({"cut": 2}))


KINDS: dict[str, Any] = {
    "no file yet": lambda runs: words(runs, None),
    "no arm late": lambda runs: words(runs, ()),
    **{f"{arm} late alone": (lambda runs, arm=arm: words(runs, (arm,))) for arm in ARMS},
    "H and N late": lambda runs: words(runs, ("H", "N")),
    "X and 2D-V late": lambda runs: words(runs, ("X", "2D-V")),
    "N, Z and R0 late": lambda runs: words(runs, ("N", "Z", "R0")),
    "every arm late": lambda runs: words(runs, ARMS),
    "Z not checked, 2D-P late": lambda runs: words(
        runs, ("2D-P",), other={"Z": {"word": "not checked"}}
    ),
    "R late, the word at 4,000 steps written": lambda runs: words(
        runs, ("R",), at_4000={arm: {"word": "trained out"} for arm in ARMS[:6]}
    ),
    "ended, with records and step 11 written down": under_way,
}


def printed(harness: Path, runs: Path, option: str, held: bool) -> tuple[int, bytes, bytes]:
    env = dict(os.environ, EXP3D_RUNS=str(runs), EXP3D_CACHE=str(runs.parent / "no_cache"))
    env.update(OMP_NUM_THREADS="2", MKL_NUM_THREADS="2")
    script = ["-c", HELD_CLOCK] if held else ["run_queue.py"]
    done = subprocess.run(
        [sys.executable, "-B", *script, option],
        cwd=harness,
        env=env,
        capture_output=True,
        timeout=300,
    )
    return done.returncode, done.stdout, done.stderr


def files_of(runs: Path) -> list[tuple[str, int, int]]:
    return sorted(
        (str(path), path.stat().st_size, path.stat().st_mtime_ns) for path in runs.rglob("*")
    )


def commands(
    harness: Path,
    before: Path,
    work: Path,
    cuts: list[int],
    only_plain: bool = False,
    kind: str | None = None,
) -> dict[str, Any]:
    differ: list[dict[str, Any]] = []
    prints: set[bytes] = set()
    count = processes = masked = 0
    cases = [(name, fill, cut) for name, fill in KINDS.items() for cut in cuts]
    if 0 in cuts:
        cases.append(("two cuts by a budget", by_a_budget, 0))
    if kind:
        cases = [case for case in cases if case[0] == kind]
    for number, (name, fill, cut) in enumerate(cases):
        runs = work / f"cut_{cut}_case_{number}" / "runs"
        runs.parent.mkdir(parents=True)
        fill(runs)
        if cut:
            (runs / "test_eyes_begun.json").write_text(json.dumps({"cut": cut}))
        there = files_of(runs)
        held_too = name in ("H late alone", "ended, with records and step 11 written down")
        for option, held in (("--list", False), ("--dry-run", False), ("--dry-run", True)):
            if (held and not held_too) or (only_plain and (held or option == "--list")):
                continue
            count += 1
            processes += 2
            mended = printed(harness, runs, option, held)
            as_it_stands = printed(before, runs, option, held)
            prints.add(mended[1])
            good = mended[0] == 0 and bool(mended[1]) and not mended[2]
            if option == "--dry-run" and not held:
                first, _, rest = mended[1].partition(b"\n")
                first_then, _, rest_then = as_it_stands[1].partition(b"\n")
                good = good and len(THE_CLOCK.findall(first)) == 1 and rest == rest_then
                good = good and THE_CLOCK.sub(b"", first) == THE_CLOCK.sub(b"", first_then)
                good = good and len(first) == len(first_then)
                good = good and mended[0] == as_it_stands[0] and mended[2] == as_it_stands[2]
                masked += 1
            else:
                good = good and mended == as_it_stands
            if not good:
                differ.append(
                    {
                        "kind": name,
                        "cut": cut,
                        "option": option,
                        "clock_held": held,
                        "exit_codes": [mended[0], as_it_stands[0]],
                        "stderr": mended[2].decode()[-300:],
                    }
                )
        if files_of(runs) != there:
            differ.append(
                {"kind": name, "cut": cut, "what": "a file of the runs folder changed"}
            )
    return {
        "kinds": len(KINDS) + (1 if 0 in cuts else 0),
        "cuts": cuts,
        "folders": len(cases),
        "prints_compared": count,
        "processes": processes,
        "dry_runs_compared_with_the_one_time_masked": masked,
        "different_prints_among_them": len(prints),
        "differ": differ,
    }


def load(harness: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, harness / "run_queue.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def said(module: Any, option: str) -> tuple[int, str]:
    sys.argv = ["run_queue.py", option]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = module.main()
    return code, out.getvalue()


def in_one_process(harness: Path, before_path: Path, work: Path) -> dict[str, Any]:
    runs = work / "in_one_process" / "runs"
    runs.mkdir(parents=True)
    os.environ["EXP3D_RUNS"] = str(runs)
    os.environ["EXP3D_CACHE"] = str(work / "no_cache")
    sys.path.insert(0, str(harness))
    module = load(harness, "run_queue")
    before = load(before_path, "run_queue_as_it_stands")
    then = time.gmtime(86400)
    time.gmtime = lambda *seconds: then  # type: ignore[assignment]
    compared = 0
    differ: list[dict[str, Any]] = []
    prints: set[str] = set()
    sets: list[tuple[str, ...] | None] = [None]
    sets += [late for size in range(9) for late in itertools.combinations(ARMS, size)]
    for late in sets:
        (runs / "trained_out.json").unlink(missing_ok=True)
        words(runs, late)
        for cut in range(7):
            begun = runs / "test_eyes_begun.json"
            if cut:
                begun.write_text(json.dumps({"cut": cut}))
            else:
                begun.unlink(missing_ok=True)
            for option in ("--list", "--dry-run"):
                compared += 1
                mended, as_it_stands = said(module, option), said(before, option)
                prints.add(mended[1])
                if mended != as_it_stands or mended[0] != 0 or not mended[1]:
                    differ.append({"late": late, "cut": cut, "option": option})
    return {
        "sets_of_late_arms": len(sets) - 1,
        "and_no_file": True,
        "prints_compared": compared,
        "different_prints_among_them": len(prints),
        "differ": differ[:40],
        "differing": len(differ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--harness", type=Path, required=True)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cuts", default="0,1,2,3,4,5,6")
    parser.add_argument("--part", choices=("commands", "one-process"), required=True)
    parser.add_argument("--only-plain", action="store_true", help="the plain dry runs alone")
    parser.add_argument("--kind", default=None, help="one kind of KINDS alone")
    args = parser.parse_args()
    harness, before = args.harness.resolve(), args.before.resolve()
    work = args.work.resolve()
    if work.exists():
        raise SystemExit(f"{work} exists already.")
    work.mkdir(parents=True)
    found: dict[str, Any] = {
        "harness": str(harness),
        "before": str(before),
        "started": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "python": sys.executable,
    }
    began = time.time()
    if args.part == "commands":
        cuts = [int(cut) for cut in args.cuts.split(",")]
        found["by_the_command"] = commands(
            harness, before, work, cuts, args.only_plain, args.kind
        )
        bad = found["by_the_command"]["differ"]
    else:
        found["in_one_process"] = in_one_process(harness, before, work)
        bad = found["in_one_process"]["differ"]
    found["seconds"] = round(time.time() - began, 1)
    args.out.write_text(json.dumps(found, indent=1))
    print(json.dumps(found, indent=1))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

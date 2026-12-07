"""The numbers by which the search of the seven rules chose, held against both scorers on
the threshold eye before any test eye is read (amendment A21, point 1; addendum 2,
section 2).

    rules_against_the_scorers.py        # a job of the queue, before the test eyes

The search of the rules (``rules.py search``) saves no marks on eye 6006: it counts the
marks of every choice by the place of a voxel in the truth and makes its four numbers
from the counts (``rules.four_numbers``), by code that neither scorer runs. A fault
there would leave the best rule weaker than it is. So, for every rule that the record
of the rules (``runs/rules/rules.json``) holds, for each of its four numbers (L.all,
L.capillary, U.all, U.capillary) and for every scan that the search used:

- the marks of the chosen numbers are made again with ``rules.marks``, in this process,
  which the queue starts with the Python of the search and of the rules' job on the
  test eyes;
- the harness's scorer scores them as the rules' job on the test eyes does
  (``scores.score_volume``: the marks as ``lumen_l`` for a number of L, as ``lumen_u``
  for a number of U);
- the second scorer scores them in a process of its own with the instrument's Python,
  from files of packed bits and the truth file, as it scores every saved answer
  (``scores_second.main`` with ``--cells``: it makes "the scan could show" itself).

Three things are held against each other, each to 1e-6:

1. *The search against the first scorer.* The search wrote one number for a rule and a
   name: the mean over its scans of the score of the chosen numbers, a score that is no
   number counted as 0 (``rules.search``). A scorer gives one number a volume. The
   quantity that both give is that mean: the first scorer's numbers of the scans are
   averaged in the same way and held against the number of the record. A difference is
   named with the scans of the mean.
2. *The search made again against the first scorer*, scan by scan. The counts of the
   search are made again on each scan (``rules.candidates``, ``rules.four_numbers``),
   and the number of the chosen choice is held against the first scorer's number of
   that scan. It says in which scan a difference of the mean lies, and it finds two
   differences that cancel in a mean.
3. *The first scorer against the second*, scan by scan.

By their definitions the four numbers of the search are, on one volume, the Dice of the
rows "all" and "capillary" of L (every voxel outside I) and of U (inside the mask of
3.4), with the rows of the false marks by ``scores.false_rows`` and the masks ``shown``
and ``under`` of the truth file: the same quantity as ``L.all``, ``L.capillary``,
``U.all`` and ``U.capillary`` of the first scorer. The second scorer makes its rows and
both masks itself. Two numbers that are both no number agree; a number against no
number is a difference.

Printed and written: whether the three agree, how many numbers were compared, the
largest difference, and for each difference what was held against what, the rule, the
scan, the name of the number and the size. Never a value of a score. The file
``runs/rules_against_the_scorers.json`` lies beside the file of the comparison of the
two scorers on the threshold fields. The queue starts no job on the test eyes while it
is missing, says that they differ, or is of another record of the rules than the one
that stands (``refusal``). What follows a difference is addendum 2, section 2.

It reads eye 6006 only. This process and the second scorer's are held to the role that
is refused every file of a test eye (``places.guard``), and a record of the rules that
is not of the threshold eye in the test family is refused. The marks are written as
packed bits into a folder of this job in the runs directory, for the second scorer, and
go with that folder at the end, as does the second scorer's file: no score of a rule on
the threshold eye is left behind. ``rules.py``, ``scores.py``, ``scores_second.py`` and
``evaluate.py`` are not changed for this job; the process of the second scorer loads
nothing of the first.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import places

JOB = "the search of the rules against the two scorers"
FILE = "rules_against_the_scorers.json"
WORK = "rules_against_the_scorers_work"
SECOND_FILE = "scores_second.json"
NUMBERS = ("L.all", "L.capillary", "U.all", "U.capillary")
AGREE = 1e-6
MADE_BY_ITSELF = "made here from the instrument's cells"
SEARCH = "the search against the first scorer"
SEARCH_AGAIN = "the search made again against the first scorer"
SCORERS = "the first scorer against the second"
NO_NUMBER = "one gives no number"
SECOND_SCORER_SECONDS = 3600
SAID_BY = "(amendment A21, point 1; addendum 2, section 2)"


def record_of_the_rules(runs: Path) -> dict[str, Any] | None:
    """What the search of the rules wrote, or None before it ran."""
    path = runs / "rules" / "rules.json"
    return json.loads(path.read_text()) if path.exists() else None


def rules_of(record: dict[str, Any]) -> list[str]:
    """The rules that the search chose numbers for, by their keys (``rule1`` ...)."""
    return sorted(
        (key for key in record.get("rules", {}) if key.startswith("rule")),
        key=lambda key: int(key[4:]),
    )


def digest_of_the_search(record: dict[str, Any]) -> str:
    """One SHA-256 of what the search wrote into the record of the rules: the field, the
    family, the scans, and for every rule its chosen numbers with their scores in the
    search. What the rules' job on the test eyes adds to the record later is not in it."""
    held = {
        "field": record.get("field"),
        "family": record.get("family"),
        "scans": record.get("scans"),
        "rules": {
            rule: {name: record["rules"][rule].get(name) for name in NUMBERS}
            for rule in rules_of(record)
        },
    }
    return hashlib.sha256(json.dumps(held, sort_keys=True).encode()).hexdigest()


def verdict(runs: Path) -> dict[str, Any] | None:
    """What this job wrote when it last ran; None before that."""
    path = runs / FILE
    return json.loads(path.read_text()) if path.exists() else None


def refusal(runs: Path) -> str | None:
    """Why no job on the test eyes starts for the numbers of the rules, or None: this
    job's file stands, says that the search and the two scorers agree, and is of the
    record of the rules as it stands."""
    held = verdict(runs)
    if held is None:
        return (
            "the numbers by which the search chose the rules were not held against the two "
            f"scorers on the threshold eye ({FILE} is missing): no test eye is read before "
            f"they were {SAID_BY}."
        )
    if not held.get("agree") and held.get("why"):
        return (
            "the numbers by which the search chose the rules were not held against the two "
            f"scorers on the threshold eye ({held['why']}): no test eye is read before "
            f"they were {SAID_BY}."
        )
    if not held.get("agree"):
        return (
            "the numbers by which the search chose the rules and the two scorers differ on "
            "the threshold eye: the test eyes are not read while they do, and the "
            f"coordinator decides in writing what is mended {SAID_BY}."
        )
    record = record_of_the_rules(runs)
    if record is None or held.get("search_sha256") != digest_of_the_search(record):
        return (
            "the record of the rules is not the one whose numbers were held against the two "
            "scorers on the threshold eye: they are held again before a test eye is read "
            f"{SAID_BY}."
        )
    return None


def marks_and_first_scores(
    record: dict[str, Any], work: Path
) -> tuple[dict[tuple[str, str, int], float], dict[tuple[str, str, int], float]]:
    """For every rule, name and scan of the record: the marks of the chosen numbers made
    again and written for the second scorer, their number by the harness's scorer, and
    the number that the counts of the search give for that choice on that scan. Keys are
    (rule, name, scan)."""
    import numpy as np

    import data
    import rules
    import scores

    field, family = int(record["field"]), str(record["family"])
    truth = data.truth(field, "threshold")
    rows = scores.false_rows(truth["klass"])
    widest = scores.widest_above(truth["klass"], truth["calibre_um"])
    category = rules.categories(truth, rows)
    totals = np.bincount(category.ravel(), minlength=rules.CATEGORIES)
    first: dict[tuple[str, str, int], float] = {}
    again: dict[tuple[str, str, int], float] = {}
    for q in (int(q) for q in record["scans"]):
        volume = data.volume(field, family, q, "threshold")["volume"]
        for rule in rules_of(record):
            number_of_rule = int(rule[4:])
            chosen, counts = rules.candidates(number_of_rule, volume, category)
            by_counts = rules.four_numbers(counts, totals)
            for name in NUMBERS:
                entry = record["rules"][rule].get(name)
                if not entry:
                    continue
                numbers = entry["numbers"]
                made = rules.marks(number_of_rule, numbers, volume)
                key = "lumen_l" if name.startswith("L") else "lumen_u"
                where = work / f"{rule}_{name}" / f"{family}_field{field}_q{q}.npz"
                data.save_answers(where, {key: made})
                found = scores.score_volume({key: made}, truth, None, rows, None, widest)
                first[(rule, name, q)] = float(found.get(name, float("nan")))
                again[(rule, name, q)] = (
                    float(by_counts[name][chosen.index(numbers)])
                    if numbers in chosen
                    else float("nan")
                )
    return first, again


def second_scorer(work: Path, out: Path) -> int:
    """This process as the second scorer on the marks of ``work``: ``scores_second.py``
    as the queue runs it on saved answers, with the mask "the scan could show" made
    from the instrument's cells, held to the role that is refused a test eye. It loads
    nothing of the harness but ``places``, for that guard."""
    places.guard("train")
    import scores_second

    answers = sorted(str(path) for path in work.iterdir() if path.is_dir())
    sys.argv = (
        ["scores_second.py", "--truth", str(places.cache_root() / "truth")]
        + ["--out", str(out), "--cells", str(places.NETWORKS), "--answers"]
        + answers
    )
    return scores_second.main()


def run_second_scorer(work: Path, out: Path) -> tuple[int, str]:
    """Start the second scorer on the marks of ``work`` as a process of its own, with
    the instrument's Python; its exit code and the end of what it printed. The files
    that it opens are noted beside those of this process where ``EXP3D_OPENED`` is set."""
    env = dict(os.environ)
    env.update(
        PYTHONPATH=str(places.INSTRUMENT_SRC),
        EXP3D_CACHE=str(places.cache_root()),
        EXP3D_RUNS=str(places.runs_root()),
    )
    opened = os.environ.get("EXP3D_OPENED")
    if opened:
        noted = Path(opened)
        env["EXP3D_OPENED"] = str(noted.with_name(noted.stem + "_second_scorer.json"))
    done = subprocess.run(
        [places.PYTHON_INSTRUMENT, "-B", str(Path(__file__).resolve())]
        + ["--second-scorer", str(work), "--out", str(out)],
        cwd=places.HARNESS,
        env=env,
        capture_output=True,
        text=True,
        timeout=SECOND_SCORER_SECONDS,
    )
    return done.returncode, (done.stdout + done.stderr)[-2000:]


def scans_named(scans: list[int]) -> str:
    return "the mean over the scans " + ", ".join(str(q) for q in scans)


def compared(
    record: dict[str, Any],
    first: dict[tuple[str, str, int], float],
    again: dict[tuple[str, str, int], float],
    second: dict[str, Any] | None,
) -> dict[str, Any]:
    """The three comparisons of this job from the numbers of the record, of the first
    scorer (``first``), of the search made again (``again``) and of the second scorer's
    file (``second``; None where it gave none). Every difference is kept with what was
    held against what, its rule, its scan, the name of the number and the size; no value
    of a score is kept. A number that one side does not give at all is a difference,
    whatever the other side has; two that are both no number (nan) agree."""
    field, family = record["field"], record["family"]
    scans = [int(q) for q in record["scans"]]
    held = {
        name: {"numbers_compared": 0, "largest_difference": 0.0}
        for name in (SEARCH, SEARCH_AGAIN, SCORERS)
    }
    apart: list[dict[str, Any]] = []
    both_none = 0

    def number(value: Any) -> float | None:
        plain = isinstance(value, (int, float)) and not isinstance(value, bool)
        return float(value) if plain else None

    def against(what: str, rule: str, scan: Any, name: str, one: Any, other: Any) -> None:
        nonlocal both_none
        a, b = number(one), number(other)
        held[what]["numbers_compared"] += 1
        if a is not None and b is not None and math.isnan(a) and math.isnan(b):
            both_none += 1
            return
        size: Any = NO_NUMBER
        if a is not None and b is not None and not math.isnan(a) and not math.isnan(b):
            size = abs(a - b)
            held[what]["largest_difference"] = max(held[what]["largest_difference"], size)
        if size == NO_NUMBER or size > AGREE:
            apart.append(
                {"held": what, "rule": rule, "scan": scan, "number": name, "difference": size}
            )

    answers = {
        Path(directory).name: volumes
        for directory, volumes in ((second or {}).get("answers") or {}).items()
    }
    expected = set()
    for rule in rules_of(record):
        for name in NUMBERS:
            entry = record["rules"][rule].get(name) or {}
            of_scans = [first.get((rule, name, q)) for q in scans]
            mean = None
            if scans and all(value is not None for value in of_scans):
                # as the search counts it: a score that is no number counts as 0
                mean = sum(0.0 if math.isnan(v) else v for v in of_scans) / len(scans)
            written = entry.get("mean_score_in_the_search")
            against(SEARCH, rule, scans_named(scans), name, written, mean)
            expected.add(f"{rule}_{name}")
            for q in scans:
                key = (rule, name, q)
                by_second = (
                    answers.get(f"{rule}_{name}", {})
                    .get(f"{family}_field{field}_q{q}", {})
                    .get(name)
                )
                against(SEARCH_AGAIN, rule, q, name, again.get(key), first.get(key))
                against(SCORERS, rule, q, name, first.get(key), by_second)
    alone = sorted(set(answers) - expected)
    shown = (second or {}).get("shown") or {}
    itself = shown.get(str(field)) == MADE_BY_ITSELF
    return {
        "numbers_compared": sum(part["numbers_compared"] for part in held.values()),
        "largest_difference": max(part["largest_difference"] for part in held.values()),
        "held": held,
        "numbers_apart": apart,
        "numbers_that_are_no_number_by_both": both_none,
        "choices_that_the_second_scorer_alone_scored": alone,
        "second_scorer_made_what_the_scan_could_show_itself": itself,
        "masks_of_the_second_scorer_agree_with_the_truth_file": (
            (second or {}).get("masks_agree_with_the_truth_files") or {}
        ).get(str(field)),
        "agree": bool(
            not apart
            and not alone
            and itself
            and all(part["numbers_compared"] > 0 for part in held.values())
        ),
    }


def lines_of(found: dict[str, Any]) -> list[str]:
    """Every difference as a line: what was held against what, the rule, the scan, the
    name of the number and the size, and nothing else."""
    lines = []
    if found.get("why"):
        lines.append(f"  {found['why']}")
    if found.get("second_scorer_made_what_the_scan_could_show_itself") is False:
        lines.append("  the second scorer did not make 'the scan could show' itself")
    for choice in found.get("choices_that_the_second_scorer_alone_scored", []):
        lines.append(f"  the second scorer alone scored {choice}")
    for one in found.get("numbers_apart", []):
        size = one["difference"]
        size = f"{size:.3g}" if isinstance(size, float) else size
        scan = one["scan"] if isinstance(one["scan"], str) else f"scan {one['scan']}"
        lines.append(
            f"  {one['held']}: {one['rule']}, {scan}, {one['number']}: differs by {size}"
        )
    return lines


def hold(runs: Path) -> tuple[bool, list[str]]:
    """Hold the numbers of the search against both scorers, write this job's file and
    return whether the three agree, with the lines to print: counts, the largest
    difference and each difference; never a score. The file says "not held" from the
    start of the job until its end, so that a job that broke off leaves no verdict."""
    said: dict[str, Any] = {
        "what": "the numbers by which the search of the seven rules chose, held against both "
        f"scorers on the threshold eye before any test eye is read {SAID_BY}: the search "
        "against the first scorer in the mean over the scans, the search made again "
        "against the first scorer and the first scorer against the second scan by scan, "
        "each to 1e-6; no value of a score",
        "written": places.utc(),
        "agree": False,
        "verdict": "not held",
    }
    record = record_of_the_rules(runs)
    if record is None:
        said["why"] = "the record of the rules (rules/rules.json) is missing"
    elif (
        record.get("field") != places.EYE_THRESHOLD
        or record.get("family") != places.TEST_FAMILY
        or not record.get("scans")
        or not rules_of(record)
    ):
        said["why"] = (
            "the record of the rules is not of the threshold eye in the test family, or "
            "holds no scan or no rule"
        )
    else:
        said.update(
            field=record["field"],
            family=record["family"],
            scans=[int(q) for q in record["scans"]],
            rules=rules_of(record),
            search_sha256=digest_of_the_search(record),
        )
        began = {**said, "why": "the job began and did not come to its end"}
        (runs / FILE).write_text(json.dumps(began, indent=1))
        work = runs / WORK
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        try:
            first, again = marks_and_first_scores(record, work)
            code, tail = run_second_scorer(work, work / SECOND_FILE)
            second = None
            if code == 0 and (work / SECOND_FILE).exists():
                second = json.loads((work / SECOND_FILE).read_text())
            else:
                said["why"] = f"the second scorer gave no file (exit {code})"
                said["end_of_what_the_second_scorer_printed"] = tail[-600:]
            said.update(compared(record, first, again, second))
        finally:
            shutil.rmtree(work, ignore_errors=True)
        if "why" not in said:
            said["verdict"] = "agree" if said["agree"] else "differ"
    said["written"] = places.utc()
    (runs / FILE).write_text(json.dumps(said, indent=1))
    agree = bool(said["agree"])
    lines = [
        f"{JOB} on eye {places.EYE_THRESHOLD}: {len(said.get('rules', []))} rules on the "
        f"scans {said.get('scans', [])}, {said.get('numbers_compared', 0)} numbers "
        f"compared, largest difference {said.get('largest_difference')}: "
        + ("they agree" if agree else f"THEY DO NOT AGREE ({said['verdict']})")
    ]
    for name, part in said.get("held", {}).items():
        lines.append(
            f"  {name}: {part['numbers_compared']} numbers, largest difference "
            f"{part['largest_difference']}"
        )
    if not agree:
        lines.append(
            "THE TEST EYES ARE NOT READ: the search of the rules and the two scorers are "
            f"not known to agree on the threshold eye {SAID_BY}. No score is printed."
        )
        lines += lines_of(said)
    return agree, lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--second-scorer",
        default=None,
        metavar="FOLDER",
        help="be the second scorer on the marks in FOLDER (the job starts this itself)",
    )
    parser.add_argument("--out", default=None, help="with --second-scorer: its file")
    args = parser.parse_args()
    if args.second_scorer is not None:
        if args.out is None:
            parser.error("--second-scorer needs --out")
        return second_scorer(Path(args.second_scorer), Path(args.out))
    places.guard("train")
    agree, lines = hold(places.runs_root())
    for line in lines:
        print(line)
    return 0 if agree else 1


if __name__ == "__main__":
    sys.exit(main())

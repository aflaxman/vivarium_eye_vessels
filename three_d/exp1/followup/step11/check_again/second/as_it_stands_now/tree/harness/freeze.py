"""The freeze of stage S of experiment 3D-1 (protocol, section 6): hold the scores of the
harness against the second scorer's, write the SHA-256 of every file of the runs, and,
where the two scorers agree, mark the queue as ended.

    freeze.py                      # the freeze of the queue
    freeze.py --threshold-fields   # the two scorers on the threshold fields, before step 9
    freeze.py --step-11            # the second freeze: the runs of seeds 3 and 4

The two scorers agree when every score that a test reads, of every volume, is the same
to 1e-6 by both, no such score has a number by one scorer and none by the other,
whichever of the two, the second scorer's file is there, and the second scorer made the
mask "the scan could show" itself from the instrument's cells (protocol, section 6;
addendum 2, section 2). They are held against each other twice: on the answers of the
threshold fields before the first job on the test eyes starts (``--threshold-fields``,
a job of the queue, which does not read the test eyes while they disagree), and on all
answers at the freeze.

The freeze takes the digest of ``harness/reading.sha256``, the file that fixes the
reading of the scores before the test eyes are read (addendum 2, section 4, point 3).
Without that file, where it is not of its form or a file that it names does not stand
with its digest (amendment A22, point 2), or where it is not the file that stood when
the first job on the test eyes started, the queue has not ended.

The freeze holds the bytes of the cache again (amendment A22, point 3): the SHA-256 of
every file of the cache, those of the test eyes among them, against the cache's own
list, and that list against the one that stood when the queue first started. Where a
file has another digest, is missing or is not named by the list, the queue has not
ended, and the file is named.

Where they agree: ``scores.json`` (the sealed parts of every record, gathered),
``freeze.json`` (the digests of every file of the runs: the weights, the answers, the
thresholds and the scores of every arm, R0 as R) and the file ``QUEUE_ENDED``.

Where they do not, the queue has not ended (first gate, fault 8): no ``QUEUE_ENDED`` and
no ``scores.json`` is written, the digests go into ``freeze_not_ended_{time}.json``, and
every disagreement is printed and written to ``SCORERS_DISAGREE.json`` with its run, its
volume, the name of the score with its row, and the size of the difference, and with
nothing else. No score is printed in either case.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import places
import scores

AGREE = 1e-6
MADE_BY_ITSELF = "made here from the instrument's cells"
NOT_FILES_OF_THE_RUNS = ("freeze.json", "queue.lock", "QUEUE_ENDED", "SCORERS_DISAGREE.json")
# The two scorers on the threshold fields, before the first job on the test eyes.
THRESHOLD_SECOND = "scores_second_threshold.json"
THRESHOLD_VERDICT = "scorers_on_the_threshold_fields.json"
# What the queue writes down at its first start (``run_queue.write_first_start``).
QUEUE_START = "queue_start.json"
# Step 11 of the queue: the runs of seeds 3 and 4, and the second freeze.
STEP_11 = "step_11.json"
STEP_11_FILES = (
    "freeze_step_11.json",
    "scores_step_11.json",
    "scores_second_step_11.json",
    "scores_second_threshold_step_11.json",
    "scorers_on_the_threshold_fields_step_11.json",
    "STEP_11_ENDED",
    "SCORERS_DISAGREE_STEP_11.json",
    STEP_11,
)


def runs_of_step_11(runs: Path) -> list[str]:
    """The names of the runs of seeds 3 and 4, as the queue wrote them down when step 11
    was started; none before that."""
    path = runs / STEP_11
    return list(json.loads(path.read_text()).get("runs", [])) if path.exists() else []


def gathered(runs: Path, step_11: bool = False) -> dict[str, Any]:
    """The sealed test parts of every record, by run and threshold set, and the rules'.
    The first freeze holds every run but those of step 11; the second freeze
    (``step_11``) holds the runs of seeds 3 and 4 alone, and no rule."""
    later = set(runs_of_step_11(runs))
    found: dict[str, Any] = {"runs": {}, "rules": {}}
    for path in sorted(runs.glob("*/record.json")):
        if (path.parent.name in later) != step_11:
            continue
        record = json.loads(path.read_text())
        if "test" in record:
            found["runs"][path.parent.name] = record["test"]["by_threshold_set"]
    rules = runs / "rules" / "rules.json"
    if rules.exists() and not step_11:
        found["rules"] = json.loads(rules.read_text()).get("test", {})
    return found


def on_the_threshold_fields(
    runs: Path, step_11: bool = False
) -> dict[str, dict[str, dict[str, float]]]:
    """The harness's scores of every volume of a threshold field, by the directory of its
    saved answers (``{run}/answers_{tag}``): what ``evaluate.py threshold`` wrote into
    the records. The rules save no answers on the threshold eye and are not among them."""
    later = set(runs_of_step_11(runs))
    found: dict[str, dict[str, dict[str, float]]] = {}
    for path in sorted(runs.glob("*/record.json")):
        if (path.parent.name in later) != step_11:
            continue
        for tag, part in json.loads(path.read_text()).get("threshold", {}).items():
            if isinstance(part, dict) and "per_volume" in part:
                found[str(path.parent / f"answers_{tag}")] = {
                    name.removesuffix(".npz"): numbers
                    for name, numbers in part["per_volume"].items()
                }
    return found


def per_volume_by_directory(
    runs: Path, first: dict[str, Any]
) -> dict[str, dict[str, dict[str, float]]]:
    """The harness's scores of every volume, by the directory of its saved answers."""
    by_directory: dict[str, dict[str, dict[str, float]]] = {}
    for run, sets in first["runs"].items():
        for tag, part in sets.items():
            by_directory[str(runs / run / f"test_answers_{tag}")] = {
                name.removesuffix(".npz"): numbers
                for name, numbers in part["per_volume"].items()
            }
    for key, volumes in first["rules"].get("per_volume", {}).items():
        if not key.startswith("prior_"):  # the prior by sample saves no answers: scored once
            by_directory[str(runs / "rules" / key / "test_answers")] = volumes
    return by_directory


def no_number(run: str, volume: str, score: str) -> dict[str, Any]:
    return {
        "run": run,
        "volume": volume,
        "score": score,
        "difference": "one scorer gives no number",
    }


def compared(
    first: dict[str, dict[str, dict[str, float]]], second: dict[str, Any]
) -> dict[str, Any]:
    """Every score that a test reads, of every volume, by both scorers. A disagreement
    is one such score that differs by more than 1e-6, or that one scorer gives and the
    other does not, whichever of the two, or that is a number by one and none by the
    other (addendum 2, section 2). It is kept with its run (the directory of the
    answers), its volume, its name and the size of the difference: no value of a score.
    A directory of answers or a volume that one scorer alone scored is a disagreement
    too. The two rates printed beside e (``scores.BESIDE_E``) are read by no rule: how
    far the scorers lie apart in them is counted and is no disagreement."""
    numbers, largest, apart, missing = 0, 0.0, [], []
    beside = {"numbers_compared": 0, "largest_difference": 0.0, "one_scorer_alone": 0}
    for directory, volumes in first.items():
        other = second["answers"].get(directory)
        if other is None:
            missing.append(directory)
            continue
        for volume in sorted(set(volumes) | set(other)):
            found, again = volumes.get(volume, {}), other.get(volume, {})
            for name in scores.READ_BY_A_TEST:
                if name not in found and name not in again:
                    continue
                if name not in found or name not in again:
                    apart.append(no_number(directory, volume, name))
                    continue
                a, b = float(found[name]), float(again[name])
                numbers += 1
                if math.isnan(a) and math.isnan(b):
                    continue
                if math.isnan(a) or math.isnan(b):
                    apart.append(no_number(directory, volume, name))
                    continue
                difference = abs(a - b)
                largest = max(largest, difference)
                if difference > AGREE:
                    apart.append(
                        {
                            "run": directory,
                            "volume": volume,
                            "score": name,
                            "difference": difference,
                        }
                    )
            for name in scores.BESIDE_E:
                if (name in found) != (name in again):
                    beside["one_scorer_alone"] += 1
                elif name in found:
                    a, b = float(found[name]), float(again[name])
                    beside["numbers_compared"] += 1
                    if math.isnan(a) != math.isnan(b):
                        beside["one_scorer_alone"] += 1
                    elif not math.isnan(a):
                        beside["largest_difference"] = max(
                            beside["largest_difference"], abs(a - b)
                        )
    second_alone = sorted(set(second["answers"]) - set(first))
    return {
        "numbers_compared": numbers,
        "largest_difference": largest,
        "agree_to_1e-6": not apart and not missing and not second_alone and numbers > 0,
        "disagreements": len(apart),
        "numbers_apart": apart,
        "directories_without_a_second_score": missing,
        "directories_that_the_second_scorer_alone_scored": second_alone,
        "beside_e_read_by_no_rule": beside,
    }


def agreement_of(
    by_directory: dict[str, dict[str, dict[str, float]]], second_path: Path
) -> dict[str, Any]:
    """Whether the two scorers agree on the volumes of ``by_directory`` (the harness's
    scores by the directory of the answers), with everything that says why not."""
    if not second_path.exists():
        return {
            "agree": False,
            "agree_to_1e-6": False,
            "why": "no scores of the second scorer",
            "numbers_apart": [],
            "directories_without_a_second_score": [],
            "directories_that_the_second_scorer_alone_scored": [],
        }
    second = json.loads(second_path.read_text())
    found = compared(by_directory, second)
    shown = second.get("shown") or {}
    found["shown_in_the_second_scorer"] = shown
    found["masks_agree_with_the_truth_files"] = second.get("masks_agree_with_the_truth_files")
    found["second_scorer_made_what_the_scan_could_show_itself"] = bool(shown) and all(
        how == MADE_BY_ITSELF for how in shown.values()
    )
    found["agree"] = bool(
        found["agree_to_1e-6"] and found["second_scorer_made_what_the_scan_could_show_itself"]
    )
    return found


def lines_of(agreement: dict[str, Any]) -> list[str]:
    """Every disagreement as a line: its run, its volume, the name of the score with its
    row and the size of the difference, and nothing else."""
    lines = []
    if agreement.get("why"):
        lines.append(f"  {agreement['why']}")
    if agreement.get("second_scorer_made_what_the_scan_could_show_itself") is False:
        lines.append("  the second scorer did not make 'the scan could show' itself")
    for directory in agreement["directories_without_a_second_score"]:
        lines.append(f"  no second score for {directory}")
    for directory in agreement["directories_that_the_second_scorer_alone_scored"]:
        lines.append(f"  the second scorer alone scored {directory}")
    for one in agreement["numbers_apart"]:
        size = one["difference"]
        size = f"{size:.3g}" if isinstance(size, float) else size
        lines.append(
            f"  run {one['run']}, volume {one['volume']}, {one['score']}: differs by {size}"
        )
    return lines


def said_of(agreement: dict[str, Any], what: str) -> dict[str, Any]:
    return {
        "what": what,
        "written": places.utc(),
        "why": agreement.get("why"),
        "second_scorer_made_what_the_scan_could_show_itself": agreement.get(
            "second_scorer_made_what_the_scan_could_show_itself"
        ),
        "directories_without_a_second_score": agreement["directories_without_a_second_score"],
        "directories_that_the_second_scorer_alone_scored": agreement[
            "directories_that_the_second_scorer_alone_scored"
        ],
        "numbers_apart": agreement["numbers_apart"],
    }


def threshold_names(step_11: bool = False) -> tuple[str, str]:
    """The second scorer's file on the threshold fields and the file of the verdict."""
    if step_11:
        return "scores_second_threshold_step_11.json", (
            "scorers_on_the_threshold_fields_step_11.json"
        )
    return THRESHOLD_SECOND, THRESHOLD_VERDICT


def threshold_verdict(runs: Path, step_11: bool = False) -> dict[str, Any] | None:
    """What was written when the two scorers were last held against each other on the
    threshold fields; None before that."""
    path = runs / threshold_names(step_11)[1]
    return json.loads(path.read_text()) if path.exists() else None


def hold_on_the_threshold_fields(runs: Path, step_11: bool = False) -> tuple[bool, list[str]]:
    """Hold the two scorers against each other on the saved answers of the threshold
    fields (addendum 2, section 2), before any job on the test eyes: the queue refuses
    such a job while they disagree. Writes the verdict with the directories that were
    compared; prints counts, the largest difference and each disagreement, never a
    score."""
    second_name, verdict_name = threshold_names(step_11)
    first = on_the_threshold_fields(runs, step_11)
    agreement = agreement_of(first, runs / second_name)
    agree = bool(agreement["agree"])
    verdict = {
        "what": "the two scorers of experiment 3D-1 held against each other on the answers "
        "of the threshold fields, before the test eyes are read (addendum 2, section 2)",
        "written": places.utc(),
        "agree": agree,
        "directories": sorted(first),
        "second_scorer_file_sha256": (
            places.sha256_of(runs / second_name) if (runs / second_name).exists() else None
        ),
        "two_scorers": agreement,
    }
    (runs / verdict_name).write_text(json.dumps(verdict, indent=1))
    lines = [
        f"two scorers on the threshold fields: {len(first)} directories of answers, "
        f"{agreement.get('numbers_compared', 0)} numbers compared, largest difference "
        f"{agreement.get('largest_difference')}, agree: {agree}"
    ]
    if not agree:
        lines.append(
            "THE TEST EYES ARE NOT READ: the two scorers do not agree on the threshold "
            "fields. No score is printed."
        )
        lines += lines_of(agreement)
    return agree, lines


def digests_of(runs: Path, only: tuple[str, ...] | None = None) -> dict[str, str]:
    """The SHA-256 of every file of the runs: weights, answers, records with their
    thresholds and scores, of every arm. The files of step 11 (the runs of seeds 3 and 4
    and what the second freeze writes) are not files of the first freeze; with ``only``
    the files of those runs alone are taken."""
    later = set(runs_of_step_11(runs))
    found = {}
    for path in sorted(runs.rglob("*")):
        name = path.relative_to(runs)
        top = name.parts[0]
        if (
            not path.is_file()
            or path.name in NOT_FILES_OF_THE_RUNS
            or path.name.startswith("freeze_not_ended_")
            or top in STEP_11_FILES
        ):
            continue
        if (only is None and top in later) or (only is not None and top not in only):
            continue
        found[str(name)] = places.sha256_of(path)
    return found


def cache_of(runs: Path) -> dict[str, Any]:
    """The bytes of the cache, held again at the freeze (amendment A22, point 3): every
    file of the cache against the cache's own list (``places.cache_held``; the freeze
    may take the digest of a file of a test eye: addendum 2, section 7), and the list
    against the one that stood when the queue first started (None where the queue wrote
    down no such start)."""
    held = places.cache_held(with_the_test_eyes=True)
    start = runs / QUEUE_START
    then = (
        json.loads(start.read_text()).get("cache_digests_sha256") if start.exists() else None
    )
    held["list_sha256_at_the_first_start_of_the_queue"] = then
    held["list_is_the_one_of_the_first_start"] = (
        (held["list_sha256"] == then) if then else None
    )
    return held


def cache_stands(cache: dict[str, Any]) -> bool:
    return (
        cache["refused_because"] is None
        and cache["list_is_the_one_of_the_first_start"] is not False
    )


def why_the_cache_does_not_stand(cache: dict[str, Any]) -> str:
    return cache["refused_because"] or (
        "the list of the cache (digests.json) is not the one that stood when the queue "
        "first started (amendment A22, point 3)."
    )


def reading_of(runs: Path) -> dict[str, Any]:
    """The file that fixes the reading of the scores (addendum 2, section 4, point 3):
    whether it stands with every file that it names (``places.reading_refusal``), its
    SHA-256, and whether it is the file that stood when the first job on the test eyes
    started (None where the queue wrote down no such start)."""
    begun = runs / "test_eyes_begun.json"
    then = json.loads(begun.read_text()).get("reading_sha256") if begun.exists() else None
    now = places.reading_sha256()
    return {
        "file": "harness/reading.sha256",
        "refused_because": places.reading_refusal(),
        "sha256": now,
        "sha256_when_the_test_eyes_were_first_read": then,
        "as_when_the_test_eyes_were_first_read": (now == then) if then else None,
    }


def reading_stands(reading: dict[str, Any]) -> bool:
    return (
        reading["refused_because"] is None
        and reading["as_when_the_test_eyes_were_first_read"] is not False
    )


def freeze(runs: Path) -> tuple[bool, list[str]]:
    """Freeze the runs. Returns whether the queue has ended, and the lines to print:
    counts, the largest difference, the disagreements; never a score."""
    first = gathered(runs)
    agreement = agreement_of(
        per_volume_by_directory(runs, first), runs / "scores_second.json"
    )
    reading = reading_of(runs)
    cache = cache_of(runs)
    ended = bool(agreement["agree"]) and reading_stands(reading) and cache_stands(cache)
    if ended:
        (runs / "scores.json").write_text(json.dumps(first, indent=1))
    frozen: dict[str, Any] = {
        "what": "freeze of stage S of experiment 3D-1: weights, answers, thresholds, scores",
        "written": places.utc(),
        "queue_ended": ended,
        "protocol_sha256": places.sha256_of(places.PROTOCOL),
        "addenda_in_force": places.addenda_in_force(),
        "reading": reading,
        "reading_sha256": reading["sha256"],
        "cache": cache,
        "two_scorers": agreement,
        "files": digests_of(runs),
    }
    lines = [
        f"two scorers: {agreement.get('numbers_compared', 0)} numbers compared, largest "
        f"difference {agreement.get('largest_difference')}, agree: {bool(agreement['agree'])}"
    ]
    if ended:
        (runs / "SCORERS_DISAGREE.json").unlink(missing_ok=True)
        target = runs / "freeze.json"
        target.write_text(json.dumps(frozen, indent=1))
        (runs / "QUEUE_ENDED").write_text(places.utc() + "\n")
    else:
        (runs / "QUEUE_ENDED").unlink(missing_ok=True)
        stamp = places.utc().replace("-", "").replace(":", "")
        target = runs / f"freeze_not_ended_{stamp}.json"
        target.write_text(json.dumps(frozen, indent=1))
        if not agreement["agree"]:
            said = said_of(
                agreement,
                "the two scorers of experiment 3D-1 do not agree: the queue has not ended, "
                "and no score is printed or read before the coordinator has decided in writing",
            )
            (runs / "SCORERS_DISAGREE.json").write_text(json.dumps(said, indent=1))
            lines.append(
                "THE QUEUE HAS NOT ENDED: the two scorers do not agree. No score is printed."
            )
            lines += lines_of(agreement)
        else:
            (runs / "SCORERS_DISAGREE.json").unlink(missing_ok=True)
        if not reading_stands(reading):
            lines.append(
                "THE QUEUE HAS NOT ENDED: the reading of the scores is not fixed. "
                + (
                    reading["refused_because"]
                    or "harness/reading.sha256 is not the file that stood when the first "
                    "job on the test eyes started."
                )
            )
        if not cache_stands(cache):
            lines.append("THE QUEUE HAS NOT ENDED: " + why_the_cache_does_not_stand(cache))
    lines.append(
        f"{len(frozen['files'])} files in {target.name}, SHA-256 {places.sha256_of(target)}"
    )
    return ended, lines


def of_a_run(name: str) -> bool:
    """Whether a file that the first freeze names is of a run or of the rules (weights,
    answers, records with their thresholds and scores) or one of the two files of scores.
    The queue's own log, the logs of its jobs and their lists of opened files go on
    changing after the first freeze and say nothing of a score."""
    top = name.split("/")[0]
    if "/" not in name:
        return name in ("scores.json", "scores_second.json")
    return top not in ("logs", "opened")


def freeze_step_11(runs: Path) -> tuple[bool, list[str]]:
    """The second freeze (protocol, section 6, step 11; addendum 2, section 4, point 6):
    the runs of seeds 3 and 4 alone, in files of their own. No run of the first freeze is
    scored again: every file of a run that ``freeze.json`` names must still have its
    digest, and ``freeze.json`` itself is named by its digest. Returns whether step 11 has
    ended."""
    names = tuple(runs_of_step_11(runs))
    first_path = runs / "freeze.json"
    if not names or not first_path.exists() or not (runs / "QUEUE_ENDED").exists():
        return False, [
            "The second freeze needs the first: QUEUE_ENDED, freeze.json and the runs of "
            "step 11 as the queue wrote them down."
        ]
    first_freeze = json.loads(first_path.read_text())
    changed = sorted(
        name
        for name, digest in first_freeze["files"].items()
        if of_a_run(name)
        and (not (runs / name).exists() or places.sha256_of(runs / name) != digest)
    )
    later = gathered(runs, step_11=True)
    agreement = agreement_of(
        per_volume_by_directory(runs, later), runs / "scores_second_step_11.json"
    )
    reading = reading_of(runs)
    cache = cache_of(runs)
    as_frozen = reading["sha256"] == first_freeze.get("reading_sha256")
    not_read = sorted(set(names) - set(later["runs"]))
    ended = (
        bool(agreement["agree"])
        and not changed
        and not not_read
        and reading_stands(reading)
        and as_frozen
        and cache_stands(cache)
    )
    frozen = {
        "what": "second freeze of stage S of experiment 3D-1: the runs of seeds 3 and 4",
        "written": places.utc(),
        "step_11_ended": ended,
        "runs": list(names),
        "runs_without_their_test_part": not_read,
        "first_freeze_sha256": places.sha256_of(first_path),
        "files_of_the_first_freeze_with_another_digest_or_missing": changed,
        "reading": reading,
        "reading_is_the_one_of_the_first_freeze": as_frozen,
        "cache": cache,
        "two_scorers": agreement,
        "files": digests_of(runs, only=names),
    }
    lines = [
        f"second freeze: {len(names)} runs of seeds 3 and 4; two scorers: "
        f"{agreement.get('numbers_compared', 0)} numbers compared, largest difference "
        f"{agreement.get('largest_difference')}, agree: {bool(agreement['agree'])}"
    ]
    if ended:
        (runs / "scores_step_11.json").write_text(json.dumps(later, indent=1))
        (runs / "SCORERS_DISAGREE_STEP_11.json").unlink(missing_ok=True)
        target = runs / "freeze_step_11.json"
        target.write_text(json.dumps(frozen, indent=1))
        (runs / "STEP_11_ENDED").write_text(places.utc() + "\n")
    else:
        (runs / "STEP_11_ENDED").unlink(missing_ok=True)
        stamp = places.utc().replace("-", "").replace(":", "")
        target = runs / f"freeze_not_ended_step_11_{stamp}.json"
        target.write_text(json.dumps(frozen, indent=1))
        lines.append("STEP 11 HAS NOT ENDED. No score is printed.")
        if changed:
            lines.append(
                f"  {len(changed)} files of the first freeze are not as it left them"
            )
        if not_read:
            lines.append(f"  without their test part: {not_read}")
        if not reading_stands(reading) or not as_frozen:
            lines.append(
                "  harness/reading.sha256 is not the file of the first freeze, or what it "
                "names does not stand: " + (reading["refused_because"] or "another file")
            )
        if not cache_stands(cache):
            lines.append("  " + why_the_cache_does_not_stand(cache))
        if not agreement["agree"]:
            said = said_of(
                agreement,
                "the two scorers of experiment 3D-1 do not agree on the runs of seeds 3 and "
                "4: step 11 has not ended, and no score of them is printed or read before "
                "the coordinator has decided in writing",
            )
            (runs / "SCORERS_DISAGREE_STEP_11.json").write_text(json.dumps(said, indent=1))
            lines += lines_of(agreement)
    lines.append(
        f"{len(frozen['files'])} files in {target.name}, SHA-256 {places.sha256_of(target)}"
    )
    return ended, lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--threshold-fields", action="store_true")
    parser.add_argument("--step-11", action="store_true")
    args = parser.parse_args()
    runs = places.runs_root()
    if args.threshold_fields:
        ended, lines = hold_on_the_threshold_fields(runs, args.step_11)
    elif args.step_11:
        ended, lines = freeze_step_11(runs)
    else:
        ended, lines = freeze(runs)
    for line in lines:
        print(line)
    return 0 if ended else 1


if __name__ == "__main__":
    sys.exit(main())

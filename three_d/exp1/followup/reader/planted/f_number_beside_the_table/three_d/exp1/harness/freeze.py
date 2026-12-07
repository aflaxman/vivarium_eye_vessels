"""The freeze of stage S of experiment 3D-1 (protocol, section 6): hold the scores of the
harness against the second scorer's, write the SHA-256 of every file of the runs, and,
where the two scorers agree, mark the queue as ended.

    freeze.py

The two scorers agree when every score that a test reads, of every volume, is the same
to 1e-6 by both, no such score has a number by one scorer and none by the other, the
second scorer's file is there, and the second scorer made the mask "the scan could
show" itself from the instrument's cells (protocol, section 6).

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


def gathered(runs: Path) -> dict[str, Any]:
    """The sealed test parts of every record, by run and threshold set, and the rules'."""
    found: dict[str, Any] = {"runs": {}, "rules": {}}
    for path in sorted(runs.glob("*/record.json")):
        record = json.loads(path.read_text())
        if "test" in record:
            found["runs"][path.parent.name] = record["test"]["by_threshold_set"]
    rules = runs / "rules" / "rules.json"
    if rules.exists():
        found["rules"] = json.loads(rules.read_text()).get("test", {})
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


def compared(
    first: dict[str, dict[str, dict[str, float]]], second: dict[str, Any]
) -> dict[str, Any]:
    """Every score that a test reads, of every volume, by both scorers. A disagreement
    is one such score that differs by more than 1e-6, or that the harness gives and the
    second scorer does not, or that is a number by one and none by the other; it is kept
    with its run (the directory of the answers), its volume, its name and the size of
    the difference: no value of a score. A number that the second scorer alone gives
    (the runs of K beside a 2D answer) is read by nothing and is only counted."""
    numbers, largest, apart, missing, second_only = 0, 0.0, [], [], 0
    for directory, volumes in first.items():
        other = second["answers"].get(directory)
        if other is None:
            missing.append(directory)
            continue
        for volume, found in volumes.items():
            for name in scores.READ_BY_A_TEST:
                if name not in found:
                    second_only += name in other.get(volume, {})
                    continue
                if name not in other.get(volume, {}):
                    apart.append(
                        {
                            "run": directory,
                            "volume": volume,
                            "score": name,
                            "difference": "one scorer gives no number",
                        }
                    )
                    continue
                a, b = float(found[name]), float(other[volume][name])
                numbers += 1
                if math.isnan(a) and math.isnan(b):
                    continue
                if math.isnan(a) or math.isnan(b):
                    apart.append(
                        {
                            "run": directory,
                            "volume": volume,
                            "score": name,
                            "difference": "one scorer gives no number",
                        }
                    )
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
    return {
        "numbers_compared": numbers,
        "largest_difference": largest,
        "agree_to_1e-6": not apart and not missing and numbers > 0,
        "disagreements": len(apart),
        "numbers_apart": apart,
        "directories_without_a_second_score": missing,
        "numbers_of_the_second_scorer_alone": int(second_only),
    }


def agreement_of(runs: Path, first: dict[str, Any]) -> dict[str, Any]:
    """Whether the two scorers agree, with everything that says why not."""
    second_path = runs / "scores_second.json"
    if not second_path.exists():
        return {
            "agree": False,
            "agree_to_1e-6": False,
            "why": "no scores of the second scorer",
            "numbers_apart": [],
            "directories_without_a_second_score": [],
        }
    second = json.loads(second_path.read_text())
    found = compared(per_volume_by_directory(runs, first), second)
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


def digests_of(runs: Path) -> dict[str, str]:
    """The SHA-256 of every file of the runs: weights, answers, records with their
    thresholds and scores, of every arm."""
    return {
        str(path.relative_to(runs)): places.sha256_of(path)
        for path in sorted(runs.rglob("*"))
        if path.is_file()
        and path.name not in NOT_FILES_OF_THE_RUNS
        and not path.name.startswith("freeze_not_ended_")
    }


def freeze(runs: Path) -> tuple[bool, list[str]]:
    """Freeze the runs. Returns whether the queue has ended, and the lines to print:
    counts, the largest difference, the disagreements; never a score."""
    first = gathered(runs)
    agreement = agreement_of(runs, first)
    ended = bool(agreement["agree"])
    if ended:
        (runs / "scores.json").write_text(json.dumps(first, indent=1))
    frozen: dict[str, Any] = {
        "what": "freeze of stage S of experiment 3D-1: weights, answers, thresholds, scores",
        "written": places.utc(),
        "queue_ended": ended,
        "protocol_sha256": places.sha256_of(places.PROTOCOL),
        "addenda_in_force": places.addenda_in_force(),
        "two_scorers": agreement,
        "files": digests_of(runs),
    }
    lines = [
        f"two scorers: {agreement.get('numbers_compared', 0)} numbers compared, largest "
        f"difference {agreement.get('largest_difference')}, agree: {ended}"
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
        said = {
            "what": "the two scorers of experiment 3D-1 do not agree: the queue has not ended, "
            "and no score is printed or read before the coordinator has decided in writing",
            "written": places.utc(),
            "why": agreement.get("why"),
            "second_scorer_made_what_the_scan_could_show_itself": agreement.get(
                "second_scorer_made_what_the_scan_could_show_itself"
            ),
            "directories_without_a_second_score": agreement[
                "directories_without_a_second_score"
            ],
            "numbers_apart": agreement["numbers_apart"],
        }
        (runs / "SCORERS_DISAGREE.json").write_text(json.dumps(said, indent=1))
        lines.append(
            "THE QUEUE HAS NOT ENDED: the two scorers do not agree. No score is printed."
        )
        if agreement.get("why"):
            lines.append(f"  {agreement['why']}")
        if agreement.get("second_scorer_made_what_the_scan_could_show_itself") is False:
            lines.append("  the second scorer did not make 'the scan could show' itself")
        for directory in agreement["directories_without_a_second_score"]:
            lines.append(f"  no second score for {directory}")
        for one in agreement["numbers_apart"]:
            size = one["difference"]
            size = f"{size:.3g}" if isinstance(size, float) else size
            lines.append(
                f"  run {one['run']}, volume {one['volume']}, {one['score']}: differs by {size}"
            )
    lines.append(
        f"{len(frozen['files'])} files in {target.name}, SHA-256 {places.sha256_of(target)}"
    )
    return ended, lines


def main() -> int:
    ended, lines = freeze(places.runs_root())
    for line in lines:
        print(line)
    return 0 if ended else 1


if __name__ == "__main__":
    sys.exit(main())

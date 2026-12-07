"""Gather what was found on the made-up cases into ``gathered.json``.

Three runs of every case are held against each other: the clean copies read in one
process (``clean_pass.json``), the makings where they stand, each run as the harness runs
a making (``as_the_harness.jsonl``, written by the test that a making leaves everything
as it was), and, for some cases, the clean copies run twice as the harness runs a making
(``twice.json``). The same bytes must have been written every time.
"""

from __future__ import annotations

import json
import sys
from typing import Any

import tools


def main() -> int:
    names = tools.cases(tools.READING / "records")
    clean = json.loads((tools.FIX / "clean_pass.json").read_text())["cases"]
    lines = (tools.FIX / "as_the_harness.jsonl").read_text().splitlines()
    in_place: dict[str, Any] = {}
    more_than_once = []
    other_bytes_the_second_time = []
    for line in lines:
        held = json.loads(line)
        before = in_place.get(held["case"])
        if before is not None:
            # a part of the test that ran out of its time is run again case by case
            more_than_once.append(held["case"])
            if any(before[m]["sha256"] != held[m]["sha256"] for m in ("a", "b")):
                other_bytes_the_second_time.append(held["case"])
        in_place[held["case"]] = held
    twice = json.loads((tools.FIX / "twice.json").read_text())
    found: dict[str, Any] = {
        "cases_of_the_records": len(names),
        "clean_copies": {
            "cases_read": len(clean),
            "cases_not_read": [case for case in names if case not in clean],
            "the_runs_directory_is_not_the_one_the_records_list": [
                case
                for case in clean
                if not clean[case]["is_the_digest_that_the_records_list"]
            ],
            "the_two_makings_differ_in": {
                case: of["the_two_differ_in"]
                for case, of in clean.items()
                if of["the_two_differ_in"]
            },
            "cases_in_which_the_two_wrote_the_same_bytes": sum(
                of["the_two_wrote_the_same_bytes"] for of in clean.values()
            ),
            "names_in_another_order": [
                case for case, of in clean.items() if of["names_in_another_order"]
            ],
        },
        "as_the_harness_runs_a_making_where_they_stand": {
            "cases_held": len(in_place),
            "cases_not_held": [case for case in names if case not in in_place],
            "cases_held_more_than_once": sorted(set(more_than_once)),
            "other_bytes_the_second_time": other_bytes_the_second_time,
        },
        "twice": {"cases": len(twice)},
    }
    for making in ("a", "b"):
        found["clean_copies"][making] = {
            "words_differ_from_the_answer_in": {
                case: of[making]["words_differ_from_the_answer_in"]
                for case, of in clean.items()
                if of[making]["words_differ_from_the_answer_in"]
            },
            "differs_from_the_answer_in": {
                case: of[making]["differs_from_the_answer_in"]
                for case, of in clean.items()
                if of[making]["differs_from_the_answer_in"]
            },
            "not_of_the_form_of_the_harness": {
                case: of[making]["not_of_the_form_of_the_harness"]
                for case, of in clean.items()
                if of[making]["not_of_the_form_of_the_harness"]
            },
        }
        seconds = [of[making]["seconds"] for of in in_place.values()]
        found["as_the_harness_runs_a_making_where_they_stand"][making] = {
            "exit_codes_that_are_not_0": {
                case: of[making]["exit_code"]
                for case, of in in_place.items()
                if of[making]["exit_code"] != 0
            },
            "other_bytes_than_the_clean_copy_wrote": [
                case
                for case, of in in_place.items()
                if case not in clean or of[making]["sha256"] != clean[case][making]["sha256"]
            ],
            "printed_something": [
                case for case, of in in_place.items() if of[making]["printed"]
            ],
            "seconds_in_all": round(sum(seconds), 1),
            "seconds_of_the_longest_run": max(seconds) if seconds else None,
            "files_held_before_and_after_each_run": sorted(
                {of[making]["files_held_before_and_after"] for of in in_place.values()}
            ),
        }
        found["twice"][making] = {
            "not_the_same_bytes_twice": [
                case for case, of in twice.items() if not of[making]["the_same_bytes_twice"]
            ],
            "other_bytes_than_the_clean_copy_in_one_process": [
                case
                for case, of in twice.items()
                if of[making]["sha256"][0] != clean[case][making]["sha256"]
            ],
        }
    nothing = (
        len(clean) == len(in_place) == len(names)
        and not found["clean_copies"]["cases_not_read"]
        and not found["clean_copies"]["the_runs_directory_is_not_the_one_the_records_list"]
        and not found["clean_copies"]["the_two_makings_differ_in"]
        and not found["as_the_harness_runs_a_making_where_they_stand"]["cases_not_held"]
        and not other_bytes_the_second_time
        and len(twice) > 0
        and all(
            not found["clean_copies"][making][key]
            for making in ("a", "b")
            for key in found["clean_copies"][making]
        )
        and all(
            not found["as_the_harness_runs_a_making_where_they_stand"][making][key]
            for making in ("a", "b")
            for key in ("exit_codes_that_are_not_0", "other_bytes_than_the_clean_copy_wrote")
        )
        and all(
            not found["twice"][making][key]
            for making in ("a", "b")
            for key in found["twice"][making]
        )
    )
    found["no_difference_anywhere"] = nothing
    (tools.FIX / "gathered.json").write_text(json.dumps(found, indent=1) + "\n")
    print(json.dumps(found, indent=1))
    return 0 if nothing else 1


if __name__ == "__main__":
    sys.exit(main())

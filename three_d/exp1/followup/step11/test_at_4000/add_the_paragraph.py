"""Add one dated paragraph to the end of ``DEPARTURES.md`` of the mended copy: the two
tests that were added to the new test file after ``the_mend.diff`` was taken.

    add_the_paragraph.py --departures FILE --log FILE --test-file FILE

The count and the times of the last run of the whole file are read from its log, the time
at which the second test was added from the test file, and the clock when the paragraph
is written. Lines are added to the end of the file and nothing else is changed; where the
log does not say that 24 tests passed, or the paragraph stands already, nothing is
written.
"""

from __future__ import annotations

import argparse
import re
import sys
import textwrap
import time
from pathlib import Path

HEAD = "**Two tests more in the new test file"
FIRST = "test_an_arm_that_is_not_checked_or_has_no_word_leaves_its_row_at_2000_steps"
SECOND = "test_the_words_at_4000_steps_change_no_step_of_a_row"
BESIDE = "../followup/step11"


def clock_of(line: str) -> str:
    """Hours and minutes of a line that ``date -u`` printed."""
    found = re.search(r" (\d\d:\d\d):\d\d UTC 2026$", line.strip())
    assert found, line
    return found.group(1)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--departures", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--test-file", type=Path, required=True)
    args = parser.parse_args()
    lines = args.log.read_text().splitlines()
    dates = [line for line in lines if re.search(r"\d\d:\d\d:\d\d UTC 2026$", line)]
    began, ended = clock_of(dates[0]), clock_of(dates[-1])
    summary = [line for line in lines if re.search(r"=+ .*\d+ passed.* =+$", line)]
    assert len(summary) == 1 and "exit 0" in lines, "the whole file did not pass"
    found = re.fullmatch(r"=+ (\d+) passed in ([\d.]+)s \([\d:]+\) =+", summary[0])
    assert found and found.group(1) == "24", summary[0]
    seconds = round(float(found.group(2)))
    test_file = args.test_file.read_text()
    assert test_file.count(f"def {FIRST}(") == 1 and test_file.count(f"def {SECOND}(") == 1
    added = time.strftime("%H:%M", time.gmtime(args.test_file.stat().st_mtime))
    text = args.departures.read_text()
    if HEAD in text:
        print("the paragraph stands already: nothing is written")
        return 1
    assert text.endswith("when no process of the harness runs.\n")
    now = time.gmtime()
    assert time.strftime("%Y-%m-%d", now) == "2026-12-05"
    paragraph = (
        f"{HEAD} (written at {time.strftime('%H:%M', now)} UTC on 5 December 2026, in "
        f"the copy).** Two tests were added to `test_step_11_at_the_steps_of_the_row.py` "
        f"after `{BESIDE}/the_mend.diff` was taken. Each is lines put in at one place: no "
        "line that stood there was changed or taken away, and no line of `run_queue.py` or "
        "of any other code changed. The first, added at 15:26 UTC after the check of the "
        f'mend (`{BESIDE}/check.json`): `{FIRST}`. An arm of a row that is "not checked" '
        "at 2,000 steps, or has no entry there, leaves the row at 2,000 steps, unless "
        "another arm of the same row is not trained out. The second, added at "
        f"{added} UTC after the second check (`{BESIDE}/check_again.json`): `{SECOND}`. On "
        'made-up files of the word "trained out" that have the part `at_4000`, which the '
        "queue writes once an arm was trained again, a row is read at the steps that follow "
        "from the words of its own arms at 2,000 steps, whatever word stands at 4,000: a "
        "row one of whose arms was trained again for another row stays at 2,000 steps and "
        "gets its seeds 3 and 4 there, and a row one of whose own arms is not trained out "
        "at 2,000 steps is at 4,000. The two changes lie in "
        f"`{BESIDE}/one_test_more/the_one_test_more.diff` (53 lines added) and in "
        f"`{BESIDE}/test_at_4000/the_test_at_4000.diff` (36 lines added, and this "
        f"paragraph). With these two beside it, `{BESIDE}/the_mend.diff` is the whole "
        "change. The whole file since, on made-up runs folders: 23 passed in 234 s (15:31 "
        f"to 15:35 UTC; `{BESIDE}/one_test_more/tests_step_11_with_one_test_more.log`); 23 "
        "passed in 202 s (16:06 to 16:10 UTC, in a second copy of the same 50 files; "
        f"`{BESIDE}/check_again/second/tests_whole_file.log`); and with both tests in it 24 "
        f"passed in {seconds} s ({began} to {ended} UTC; "
        f"`{BESIDE}/test_at_4000/tests_whole_file.log`). black with 94 columns leaves the "
        "file as it is. The counts above this paragraph are those of their dated runs and "
        f"stand as they are. `{BESIDE}/digests_after.txt` was taken again after each of "
        "the two tests."
    )
    wrapped = textwrap.fill(
        paragraph, width=91, break_long_words=False, break_on_hyphens=False
    )
    assert max(len(line) for line in wrapped.splitlines()) <= 91
    with open(args.departures, "a") as handle:
        handle.write("\n" + wrapped + "\n")
    print(wrapped)
    return 0


if __name__ == "__main__":
    sys.exit(main())

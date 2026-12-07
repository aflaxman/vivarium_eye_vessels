"""Look at what the mended reading gave on the made-up cases (``../a/out``).

Holds the form of every output (FORMAT.md, 2.1, 2.3, 2.9, 2.11) and prints, for the cases
that amendment A26 added or changed, what ``CHANGED_BY_A26.md`` (part 3.2 and 3.4) says
their answers have: the words, the words on five seeds, the calls, the two readings and
some keys of ``extra``. Nothing but made-up records is behind these files.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "a" / "out"
RECORDS = HERE.parent / "records"
sys.path.insert(0, str(HERE.parent / "a"))
ROWS = ["S1", "S2", "S2x", "S3", "S4", "S4-K", "S5"]
KEYS = ["word", "word_on_three_seeds", "word_on_five_seeds", "two_readings", "sentences"]
KEYS += ["cut", "read_at_steps", "trained_out", "seeds_3_and_4", "extra", "comparisons"]
KEYS += ["comparisons_on_five_seeds", "comparisons_at_2000_steps"]
NOT_READ = {
    "scores.json does not stand or holds no runs",
    "test_eyes_begun.json does not stand or its cut is no number from 0 to 6",
    "a record has a form that the harness does not write",
}


def main() -> int:
    from test_read import SENTENCES_IN_ORDER  # the names of FORMAT.md, 2.9, in order

    cases = list(json.loads((RECORDS / "cases.json").read_text())["cases"])
    missing = [case for case in cases if not (OUT / f"{case}.json").exists()]
    others = sorted(p.stem for p in OUT.glob("*.json") if p.stem not in cases)
    print(f"{len(cases)} cases; without an output: {missing}; outputs of no case: {others}")
    faults = []
    for case in cases:
        if case in missing:
            continue
        text = (OUT / f"{case}.json").read_text()
        found = json.loads(text)
        if "NaN" in text or "Infinity" in text or list(found) != ROWS:
            faults.append((case, "rows or NaN"))
        for row, entry in found.items():
            if entry["word"] is None:
                if list(entry) != ["word", "not_read_because"]:
                    faults.append((case, row, "keys of a row that is not read"))
                if entry["not_read_because"] not in NOT_READ:
                    faults.append((case, row, "sentence of a row that is not read"))
                continue
            if list(entry) != KEYS:
                faults.append((case, row, "keys"))
            places = [SENTENCES_IN_ORDER.index(name) for name in entry["sentences"]]
            if places != sorted(set(places)):
                faults.append((case, row, "order of the sentences"))
            for name, c in entry["comparisons"].items():
                whole = c["n"] == 3 and all(x is not None for x in c["d"])
                tests = [c[k] for k in c if k.startswith(("counts", "stays", "within"))]
                if not whole and (any(tests) or c["caught_nine_in_ten"] is not None):
                    faults.append((case, row, name, "a test without three d_i"))
                if not whole and c["not_decided"] is not True:
                    faults.append((case, row, name, "not_decided without three d_i"))
    print("faults of form:", faults)
    for case in cases[64:]:
        if case in missing:
            continue
        found = json.loads((OUT / f"{case}.json").read_text())
        print(f"\n{case}")
        for row, entry in found.items():
            if entry["word"] is None:
                print(f"  {row}: no word: {entry['not_read_because']}")
                continue
            line = f"  {row}: {entry['word']}"
            if entry["word_on_three_seeds"] != entry["word"]:
                line += f" | on three: {entry['word_on_three_seeds']}"
            if entry["word_on_five_seeds"] is not None:
                line += f" | on five: {entry['word_on_five_seeds']}"
            if entry["seeds_3_and_4"]["called"]:
                line += f" | calls {entry['seeds_3_and_4']['arms']}"
                line += (
                    " (trained)" if entry["seeds_3_and_4"]["trained"] else " (not trained)"
                )
            if entry["two_readings"]:
                line += f" | two readings: {entry['two_readings']}"
            if entry["read_at_steps"] != 2000:
                line += f" | at {entry['read_at_steps']}"
            extra = {
                key: value
                for key, value in entry["extra"].items()
                if key
                in (
                    "word_with_thresholds_from_eye_6006",
                    "tubes_teach_more",
                    "wiring",
                    "depth",
                    "sign_against_2D-P_differs",
                    "passes_on",
                    "pass_earned_in",
                    "shortcut",
                    "counts_in",
                    "word_of_the_score",
                )
            }
            print(line + f"\n      {json.dumps(extra)}")
            said = [n for n in entry["sentences"] if n.split(".")[0] not in ROWS + ["U"]]
            if said:
                print(f"      {said}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

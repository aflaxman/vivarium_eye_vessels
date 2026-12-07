"""Print, for each row of the fixed reading, its word, the steps it is read at, the guard's words and its sentences.

Reads harness/runs/makings/making_1.json only. Prints no difference and no score.
"""
import json
import sys

with open(sys.argv[1]) as handle:
    making = json.load(handle)

for name, row in making.items():
    print("ROW", name)
    for key in (
        "word",
        "word_on_three_seeds",
        "word_on_five_seeds",
        "two_readings",
        "cut",
        "read_at_steps",
        "trained_out",
        "seeds_3_and_4",
        "sentences",
    ):
        print("  ", key, "->", json.dumps(row.get(key)))
    extra = row.get("extra", {})
    words_in_extra = {k: v for k, v in extra.items() if isinstance(v, str)}
    print("   words in extra ->", json.dumps(words_in_extra))
    print("   comparisons ->", list(row.get("comparisons", {}).keys()))
    print("   comparisons_at_2000_steps is null ->", row.get("comparisons_at_2000_steps") is None)
    print("   comparisons_on_five_seeds is null ->", row.get("comparisons_on_five_seeds") is None)

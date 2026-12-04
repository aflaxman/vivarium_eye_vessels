"""Which real pictures have a rendering of a layout held beside them, in any row file of the forms
experiment, of its check and of the content experiment.

A row file is a .jsonl under octa/forms or octa/restricted/forms. A row is a READING OF THE REAL PICTURE
when one of its fields says so (source, variant, label, role or case equal to "real"); every other row
that carries the key of a picture holds measures of a RENDERING made from a layout of that picture
(a candidate, a planted truth, a fitted form, a design point, a floor variant, a beam probe).
Identifiers only are read and printed: no value of a statistic.

Usage: python -I rendered.py OCTA_DIR
"""
import collections
import glob
import json
import os
import re
import sys

O = sys.argv[1]
FILES = sorted(
    glob.glob(O + "/forms/**/*.jsonl", recursive=True)
    + glob.glob(O + "/restricted/**/*.jsonl", recursive=True)
)


def set_of(key: str, row: dict, path: str) -> str:
    if re.fullmatch(r"train_\d+", key):
        return "rose1"
    if re.fullmatch(r"\d\d-\d\d_\d_[RL]", key):
        return "octagon"
    if re.fullmatch(r"good\d+", key):
        return "aroma"
    if re.fullmatch(r"\d+", key):
        return "giarratano"
    return "other:" + str(row.get("set", "")) + ":" + os.path.basename(path)


def is_real(row: dict) -> bool:
    return any(str(row.get(k, "")) == "real" for k in ("source", "variant", "label", "role", "case"))


rendered = collections.defaultdict(lambda: collections.defaultdict(set))  # set -> key -> files
real = collections.defaultdict(lambda: collections.defaultdict(set))
no_key = collections.Counter()
for path in FILES:
    rel = os.path.relpath(path, O)
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            key = row.get("key")
            if key is None:
                no_key[rel] += 1
                continue
            key = str(key)
            name = set_of(key, row, path)
            (real if is_real(row) else rendered)[name][key].add(rel)

print("row files read:", len(FILES))
print("files with rows that carry no key (not of a picture):", dict(no_key))
for name in sorted(set(rendered) | set(real)):
    keys_r = sorted(rendered[name])
    keys_real_only = sorted(set(real[name]) - set(rendered[name]))
    print(f"\n== {name}: {len(keys_r)} pictures with a rendering; {len(keys_real_only)} read as real pictures only")
    for key in keys_r:
        print(f"  {key}: " + "; ".join(sorted(rendered[name][key])))
    print("  real only:", ", ".join(keys_real_only))

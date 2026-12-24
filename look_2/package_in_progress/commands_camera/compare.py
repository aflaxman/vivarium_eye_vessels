"""Two files of digests, of six_as_before.py or of label_files.py, held against each other:
compare.py BEFORE.json AFTER.json. What differs is counted by the part of its name; entries that only
one of the two has are named by their part as well."""
import json
import re
import sys
from collections import Counter

before, after = (json.load(open(name)) for name in sys.argv[1:3])


def flat(found):
    out = {}
    for key, value in found.items():
        if isinstance(value, dict):
            out.update({f"{key} | {name}": one for name, one in value.items()})
        else:
            out[key] = value
    return out


def part(key):
    if " | " in key:
        return key.split(" | ")[1]
    return re.sub(r"\.\d+(?=\.|$)", ".#", key.split(".", 1)[1])


before, after = flat(before), flat(after)
both = before.keys() & after.keys()
other = sorted(key for key in both if before[key] != after[key])
print(len(before), "entries before,", len(after), "after,", len(both), "in both,", len(other), "differ")
for what, keys in (("differs", other), ("only before", before.keys() - after.keys()), ("only after", after.keys() - before.keys())):
    for name, count in sorted(Counter(part(key) for key in keys).items()):
        print(f"  {what}: {name} ({count})")
if "-v" in sys.argv:
    for key in other[:60]:
        print("   ", key, "\n       ", before[key], "\n       ", after[key])

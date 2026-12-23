"""A test with whole pictures, scored: which versions were taken for real, and how sure.

    python score_whole.py JOURNAL.jsonl KEY.json [WORDS.txt]
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

names, results = {}, {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    entry = json.loads(line)
    if entry["type"] == "started":
        names[entry["agentId"]] = int(entry["label"].split(":")[0].split()[-1])
    elif entry["type"] == "result" and entry.get("result"):
        results[names[entry["agentId"]]] = entry["result"]
key = {(k["reader"], k["picture"]): k for k in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))}
by_name, words = defaultdict(list), []
for reader in sorted(results):
    right = 0
    words.append(f"\n===== READER {reader}")
    for p in results[reader]["pictures"]:
        k = key[(reader, p["picture"])]
        lean = p["sure"] if p["call"] == "real" else 100 - p["sure"]
        by_name[(k["is"], k["name"])].append((p["call"] == "real", lean))
        right += p["call"] == k["is"]
        words.append(f"  {k['is']:9s} {k['name']:10s} called {p['call']:9s} {p['sure']:3d}: {p['what_tells']}")
    for entry, text in results[reader].items():
        if entry != "pictures":
            words.append(f"\n  [{entry}]\n  {text}")
    print(f"reader {reader}: right {right} of {len(results[reader]['pictures'])}")
for (kind, name), some in sorted(by_name.items()):
    print(f"{kind:9s} {name:10s} taken for real {sum(a for a, _ in some)} of {len(some)}; leaning to real {[b for _, b in some]}")
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text("\n".join(words) + "\n", encoding="utf-8")

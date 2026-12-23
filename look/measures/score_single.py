"""A test in which every reader saw one picture, scored. python score_single.py JOURNAL KEY [WORDS.txt]"""
import json, sys
from pathlib import Path
names, results = {}, {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    e = json.loads(line)
    if e["type"] == "started":
        names[e["agentId"]] = int(e["label"].split(":")[0].split()[-1])
    elif e["type"] == "result" and e.get("result"):
        results[names[e["agentId"]]] = e["result"]
key = {k["reader"]: k for k in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))}
words = []
for r in sorted(results, key=lambda r: (key[r]["is"], key[r]["name"])):
    v, k = results[r], key[r]
    print(f"{k['is']:9s} {k['name']:10s} called {v['call']:9s} {v['sure']:3d}")
    words.append(f"\n===== {k['is']} {k['name']} (reader {r}) called {v['call']} {v['sure']}\n" + "\n".join(f"  [{a}] {b}" for a, b in v.items() if a not in ("call", "sure")))
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text("\n".join(words) + "\n", encoding="utf-8")

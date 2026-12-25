"""A mixed test, scored: how the pictures of every version lean to real, and how far they lie from the published ones of the same reader: python score_mixed.py JOURNAL.jsonl KEY.json [WORDS.txt]"""
import json, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
names, results = {}, {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    e = json.loads(line)
    if e["type"] == "started": names[e["agentId"]] = int(e["label"].split(":")[0].split()[-1])
    elif e["type"] == "result" and e.get("result"): results[names[e["agentId"]]] = e["result"]
key = {(k["reader"], k["picture"]): k for k in json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))}; lean, far, called, words = defaultdict(list), defaultdict(list), defaultdict(list), []
for r in sorted(results):
    of = defaultdict(list); right = 0
    for p in results[r]["pictures"]:
        k = key[(r, p["picture"])]; v = "published" if k["is"] == "real" else k["name"].rsplit("_", 1)[0]; s = p["sure"] if p["call"] == "real" else 100 - p["sure"]; of[v].append(s); called[v].append(p["call"] == "real"); right += p["call"] == k["is"]; words.append(f"R{r} {k['is']:9s} {k['name']:14s} called {p['call']:9s} {p['sure']:3d}: {p['what_tells']}")
    for a, t in results[r].items():
        if a != "pictures": words.append(f"\n  [{a}]\n  {t}\n")
    real = np.mean(of["published"]); print(f"reader {r}: right {right:2d} of {len(results[r]['pictures'])}; leaning to real: " + "  ".join(f"{v} {np.mean(z):4.0f}" for v, z in sorted(of.items())))
    for v, z in of.items(): lean[v] += z; far[v].append(abs(np.mean(z) - real))
print(); [print(f"{v:10s} called real {sum(called[v]):2d} of {len(called[v]):2d}; leaning to real {np.mean(lean[v]):4.0f}; from the published ones of the same reader {np.mean(far[v]):4.0f}") for v in sorted(lean)]
V = [v for v in sorted(far) if v != "published"]; print("nearest to the published ones, readers:", {v: sum(1 for i in range(len(results)) if far[v][i] == min(far[w][i] for w in V)) for v in V})
if len(sys.argv) > 3: Path(sys.argv[3]).write_text("\n".join(words) + "\n", encoding="utf-8")

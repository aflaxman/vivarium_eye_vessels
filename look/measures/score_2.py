"""A tile test scored by how well a reader parts the two kinds, whatever name the reader gives them.

    python score_2.py JOURNAL.jsonl KEY.json

For every reader the share of pairs (a real, a simulated square) in which the real one leans more to
real: 1 parts them, 0 parts them under the wrong names, 0.5 cannot. For every version, over readers,
how far the reader's leaning parts it from the real squares of that reader, in the reader's own sense
of direction (max of the two): 0.5 cannot be told apart, 1 always.
"""
import json
import sys
from pathlib import Path

import numpy as np

names, results = {}, {}
for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    entry = json.loads(line)
    if entry["type"] == "started":
        names[entry["agentId"]] = int(entry["label"].split(":")[0].split()[-1])
    elif entry["type"] == "result" and entry.get("result"):
        results[names[entry["agentId"]]] = entry["result"]
key = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
rows = []
for reader, result in results.items():
    said = {s["tile"]: s for s in result["squares"]}
    for k in key:
        if k["reader"] == reader and k["tile"] in said:
            s = said[k["tile"]]
            rows.append({**k, "call": s["call"], "lean": s["sure"] if s["call"] == "real" else 100 - s["sure"]})


def auc(real, sim):
    real, sim = np.asarray(real, float), np.asarray(sim, float)
    return float(((real[:, None] > sim[None]) + 0.5 * (real[:, None] == sim[None])).mean())


sense = {}
for reader in sorted(results):
    mine = [r for r in rows if r["reader"] == reader]
    a = auc([r["lean"] for r in mine if r["is"] == "real"], [r["lean"] for r in mine if r["is"] != "real"])
    sense[reader] = 1 if a >= 0.5 else -1
    right = sum(r["call"] == r["is"] for r in mine)
    print(f"reader {reader}: parts them {a:.2f}, right {right} of {len(mine)}" + ("  (the names the wrong way round)" if a < 0.3 else ""))
print(f"\n{'version':12s}{'squares':>8s}{'taken for real':>16s}{'parted, by the reader own sense':>34s}{'readers in the right sense: taken for real':>44s}")
for v in sorted({r["variant"] for r in rows if r["is"] != "real"}):
    some = [r for r in rows if r["is"] != "real" and r["variant"] == v]
    won = []
    for r in some:
        real = [q["lean"] for q in rows if q["reader"] == r["reader"] and q["is"] == "real"]
        a = auc(real, [r["lean"]])
        won.append(a if sense[r["reader"]] > 0 else 1 - a)
    good = [r for r in some if sense[r["reader"]] > 0]
    print(f"{v:12s}{len(some):8d}{sum(r['call'] == 'real' for r in some):16d}{np.mean(won):34.2f}{sum(r['call'] == 'real' for r in good):32d} of {len(good)}")

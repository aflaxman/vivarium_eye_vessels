"""marks_of_web.py JOURNAL KEY: the mean mark (1 a spider's web, 7 tiny arteries and veins) of every kind of picture, reader by reader, with the
standard error over the readers of each mean and of each difference to the real pictures, and with what the readers wrote at the end."""
import json, sys
import numpy as np
names, results = {}, {}
for line in open(sys.argv[1], encoding="utf-8"):
    e = json.loads(line)
    if e["type"] == "started": names[e["agentId"]] = int(e["label"].split(":")[0].split()[-1])
    elif e["type"] == "result" and e.get("result"): results[names[e["agentId"]]] = e["result"]
key = {(k["reader"], k["picture"]): ("real" if k["is"] == "real" else k["name"].split("_")[0]) for k in json.load(open(sys.argv[2], encoding="utf-8"))}
kinds = ["real", "now", "older", "december"]
rows = []
for r in sorted(results):
    marks = {k: [] for k in kinds}
    for p in results[r]["pictures"]: marks[key[(r, p["picture"])]].append(float(p["mark"]))
    rows.append([np.mean(marks[k]) if marks[k] else np.nan for k in kinds])
    print(f"reader {r}: " + "  ".join(f"{k} {np.mean(marks[k]):.2f} {sorted(marks[k])}" for k in kinds))
rows = np.array(rows); n = len(rows)
print("mean of the readers: " + "  ".join(f"{k} {m:.2f} (se {s:.2f})" for k, m, s in zip(kinds, rows.mean(0), rows.std(0, ddof=1) / n ** .5)))
for i, k in enumerate(kinds[1:], 1):
    d = rows[:, i] - rows[:, 0]
    print(f"{k} less real: {d.mean():+.2f} (se {d.std(ddof=1) / n ** .5:.2f}), readers with a higher mark for {k}: {(d > 0).sum()} of {n}")
d = rows[:, 1] - rows[:, 2]; print(f"now less older: {d.mean():+.2f} (se {d.std(ddof=1) / n ** .5:.2f}); now higher: {(d > 0).sum()} of {n}")
if len(sys.argv) > 3:
    for r in sorted(results): print(f"===== reader {r}", results[r]["what_parts_the_highest_from_the_lowest"])

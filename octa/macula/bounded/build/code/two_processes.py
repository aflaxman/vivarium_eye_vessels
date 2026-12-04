"""The same eye in two processes: every pair of digests SEED__VARIANT__snap.json (the copy-and-close of
code/grow.py, hash seed of that process) and SEED__VARIANT__h101.json (a whole run in a fresh process with
PYTHONHASHSEED 101), leaf by leaf.   -> work/two_processes.md, work/two_processes.json
"""
import json

from common import DEV, JUDGE, WORK

rows: dict = {}
lines = ["# The same eye in two processes (state and node table, every leaf)", ""]
for name in ("S", "S0", "Bm", "B0", "Bs"):
    equal, differ, eyes = 0, [], []
    for seed in DEV + JUDGE:
        a = WORK / "digests" / f"{seed}__{name}__snap.json"
        b = WORK / "digests" / f"{seed}__{name}__h101.json"
        if not (a.exists() and b.exists()):
            continue
        da, db = json.loads(a.read_text()), json.loads(b.read_text())
        same = da["state"] == db["state"] and da["nodes"] == db["nodes"]
        eyes.append(seed)
        if same:
            equal += 1
        else:
            differ.append(seed)
    rows[name] = dict(compared=len(eyes), equal=equal, differ=differ, eyes=eyes)
    lines.append(f"- {name}: {equal} of {len(eyes)} eyes equal in every leaf of state and node table" + (f"; DIFFER: {differ}" if differ else "") + f" (eyes: {', '.join(map(str, eyes))})")
(WORK / "two_processes.md").write_text("\n".join(lines) + "\n")
(WORK / "two_processes.json").write_text(json.dumps(rows, indent=1))
print("\n".join(lines))

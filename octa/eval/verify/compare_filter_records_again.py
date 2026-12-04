"""The eight filter records made again by the code as it stands (verify/shadow3) against the records of runs/."""
import json
from pathlib import Path

EVAL = Path(__file__).resolve().parent.parent
skip = {"search_time_s", "eval_time_s", "written"}
n_same = 0
for p in sorted((EVAL / "runs").glob("filter__*.json")):
    q = EVAL / "verify" / "shadow3" / "eval" / "runs" / p.name
    if not q.exists():
        print(p.stem, "not made again")
        continue
    a, b = json.loads(p.read_text()), json.loads(q.read_text())
    differ = sorted(k for k in set(a) | set(b) if k not in skip and a.get(k) != b.get(k))
    n_same += not differ
    print(f"{p.stem:42s} identical in every field but the times: {not differ}" + (f"  differ: {differ}" if differ else ""))
print(f"{n_same} of 8 records come out again exactly")

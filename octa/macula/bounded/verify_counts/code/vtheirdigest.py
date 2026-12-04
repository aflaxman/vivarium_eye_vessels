"""My whole runs (fresh process, PYTHONHASHSEED 20261204) against the digests the colleague kept of the same
judging eyes (build/work/digests/SEED__VARIANT__snap.json: the copy-and-close of the colleague's grow.py),
leaf for leaf, by the colleague's own digest function.   -> tables/mine_against_their_digests.md"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
THEIRS = HERE.parent / "build" / "work" / "digests"
lines = ["| eye | variant | leaves of the colleague's state + node table | equal in my run | differ | only in one |", "|---|---|---|---|---|---|"]
total = same = 0
for path in sorted((HERE / "work" / "second").glob("bounded_*.json")):
    mine = json.loads(path.read_text())
    if "their_digest_state" not in mine:
        continue
    snap = THEIRS / f"{mine['seed']}__{mine['variant']}__snap.json"
    if not snap.exists():
        continue
    theirs = json.loads(snap.read_text())
    n = eq = dif = only = 0
    names = []
    for part, key in (("state", "their_digest_state"), ("nodes", "their_digest_nodes")):
        a, b = theirs[part], mine[key]
        for k in a:
            n += 1
            if k not in b:
                only += 1
                names.append(part + k)
            elif a[k] == b[k]:
                eq += 1
            else:
                dif += 1
                names.append(part + k)
        only += sum(k not in a for k in b)
        names += [part + k for k in b if k not in a]
    total += 1
    same += (dif == 0 and only == 0)
    lines.append(f"| {mine['seed']} | {mine['variant']} | {n} | {eq} | {dif} | {only} |" + (f" {names[:5]}" if names else ""))
lines += ["", f"{same} of {total} eye-variants equal in every leaf."]
(HERE / "tables" / "mine_against_their_digests.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))

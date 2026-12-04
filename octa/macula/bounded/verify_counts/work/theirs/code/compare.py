"""Compare two digests (work/digests/A.json, work/digests/B.json), leaf by leaf.

    py.sh code/compare.py A B [A B ...]      names without .json

Prints, for the growth state and for the node table: leaves of A, how many of them B has with the same
digest, the leaves that differ, and the leaves that only one of the two has.
"""
from __future__ import annotations

import json
import sys

from common import WORK


def compare(a_name: str, b_name: str) -> dict:
    a = json.loads((WORK / "digests" / f"{a_name}.json").read_text())
    b = json.loads((WORK / "digests" / f"{b_name}.json").read_text())
    out = {"a": a_name, "b": b_name}
    for part in ("state", "nodes"):
        da, db = a[part], b[part]
        common = [k for k in da if k in db]
        differ = [k for k in common if da[k] != db[k]]
        out[part] = dict(
            leaves_a=len(da),
            leaves_b=len(db),
            in_both=len(common),
            equal=len(common) - len(differ),
            differ=differ,
            only_a=[k for k in da if k not in db],
            only_b=[k for k in db if k not in da],
        )
    return out


def line(result: dict) -> str:
    parts = []
    for part in ("state", "nodes"):
        r = result[part]
        text = f"{part}: {r['equal']} of {r['leaves_a']} leaves of A equal in B"
        if r["differ"]:
            text += f"; DIFFER {r['differ'][:8]}{'...' if len(r['differ']) > 8 else ''}"
        if r["only_a"]:
            text += f"; only A {r['only_a'][:6]}"
        if r["only_b"]:
            text += f"; only B ({len(r['only_b'])}) {r['only_b'][:4]}{'...' if len(r['only_b']) > 4 else ''}"
        parts.append(text)
    return f"A = {result['a']}, B = {result['b']} | " + " | ".join(parts)


if __name__ == "__main__":
    names = sys.argv[1:]
    for a_name, b_name in zip(names[0::2], names[1::2]):
        print(line(compare(a_name, b_name)), flush=True)

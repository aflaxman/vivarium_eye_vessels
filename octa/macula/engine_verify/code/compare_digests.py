"""Compare the digests of two runs of an eye leaf by leaf (state and node table).

    python code/compare_digests.py EYE MODE_A MODE_B [--quiet]

Prints how many leaves each has, which are in one only and which differ. Exit code 0.
"""
import json
import sys

from common import WORK


def compare(eye: str, a: str, b: str) -> dict:
    da = json.loads((WORK / "digests" / f"{eye}__{a}.json").read_text())
    db = json.loads((WORK / "digests" / f"{eye}__{b}.json").read_text())
    result = {"eye": eye, "a": a, "b": b}
    for part in ("state", "nodes"):
        ka, kb = set(da[part]), set(db[part])
        both = ka & kb
        result[part] = dict(
            leaves_a=len(ka),
            leaves_b=len(kb),
            only_a=sorted(ka - kb),
            only_b=sorted(kb - ka),
            differ=sorted(k for k in both if da[part][k] != db[part][k]),
            arrays_equal=sum(1 for k in both if da[part][k] == db[part][k] and da[part][k].startswith("nd:")),
            equal=sum(1 for k in both if da[part][k] == db[part][k]),
        )
    return result


if __name__ == "__main__":
    eye, a, b = sys.argv[1:4]
    r = compare(eye, a, b)
    for part in ("state", "nodes"):
        d = r[part]
        print(
            f"{eye} {part}: {a} {d['leaves_a']} leaves, {b} {d['leaves_b']}; equal {d['equal']} "
            f"(arrays {d['arrays_equal']}); only {a}: {len(d['only_a'])}; only {b}: {len(d['only_b'])}; "
            f"differ: {len(d['differ'])}"
        )
        if "--quiet" not in sys.argv:
            for key in ("only_a", "only_b", "differ"):
                if d[key]:
                    print("   ", key, d[key][:60], "..." if len(d[key]) > 60 else "")

"""Leaf by leaf: is one whole run the same eye as another? (digests written by vgrow.py)

    videntity.py            -> tables/identity.md (the copy against the pinned engine and against the study's copy)
    videntity.py --two      -> tables/two_processes.md (pass 1 against pass 2, another PYTHONHASHSEED)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
WORK = HERE / "work"


def load(folder: str, engine: str, seed: int, variant: str) -> dict:
    return json.loads((WORK / folder / f"{engine}_{seed}_{variant}.json").read_text())


def compare(a: dict, b: dict) -> dict:
    """Leaves of run `a` (the reference) against run `b`."""
    da, db = a["digest"], b["digest"]
    common = [k for k in da if k in db]
    differ = [k for k in common if da[k] != db[k]]
    return dict(
        leaves_a=len(da), leaves_b=len(db), common=len(common), equal=len(common) - len(differ),
        differ=differ, only_a=[k for k in da if k not in db], only_b=[k for k in db if k not in da],
        state_a=sum(k.startswith("state") for k in da), nodes_a=sum(k.startswith("nodes") for k in da),
    )


def line(name: str, c: dict) -> str:
    keys = [k for k in c["differ"] if k.endswith("#keys")]
    other = [k for k in c["differ"] if not k.endswith("#keys")]
    return (
        f"| {name} | {c['state_a']} + {c['nodes_a']} | {c['equal']} | "
        f"{len(keys)} ({', '.join(k.replace('state', '').replace('/#keys', '') or 'state' for k in keys)}) | "
        f"{len(other)}{' (' + ', '.join(other[:6]) + ')' if other else ''} | {len(c['only_a'])} | {len(c['only_b'])} |"
    )


def main() -> None:
    two = "--two" in sys.argv
    out = []
    if not two:
        out.append("| reference run -> other run | leaves of the reference (state + node table) | equal | lists of keys that differ | other leaves that differ | leaves only in the reference | leaves only in the other |")
        out.append("|---|---|---|---|---|---|---|")
        extra: dict[str, set] = {}
        cases = []
        for seed in (3001, 2004, 103):
            cases.append((f"pinned U -> copy U, eye {seed}", ("ident", "pin", seed, "U"), ("eyes", "bounded", seed, "U")))
        for seed in (3001, 2004, 103):
            cases.append((f"study's copy U -> copy U, eye {seed}", ("ident", "study", seed, "U"), ("eyes", "bounded", seed, "U")))
        for seed in (3001, 2004, 103):
            cases.append((f"study's copy S -> copy S (bound off), eye {seed}", ("ident", "study", seed, "S"), ("eyes", "bounded", seed, "S")))
        for seed in (3001, 2004, 103):
            cases.append((f"study's copy S0 -> copy S0 (bound off), eye {seed}", ("ident", "study", seed, "S0"), ("eyes", "bounded", seed, "S0")))
        cases.append(("study's copy, stage without the hold -> copy, eye 3001", ("ident", "study", 3001, "NT"), ("ident", "bounded", 3001, "NT")))
        cases.append(("study's copy, rules while the eye develops -> copy, eye 103", ("ident", "study", 103, "DUR"), ("ident", "bounded", 103, "DUR")))
        cases.append(("copy U -> copy with refine_bound 2 and refine_slack 0.3 but no stage, eye 3001", ("eyes", "bounded", 3001, "U"), ("ident", "bounded", 3001, "B_NOSTAGE")))
        for name, ra, rb in cases:
            try:
                a, b = load(*ra), load(*rb)
            except FileNotFoundError as error:
                out.append(f"| {name} | missing: {error.filename} | | | | | |")
                continue
            c = compare(a, b)
            out.append(line(name, c))
            extra.setdefault(name.split(",")[0], set()).update(c["only_b"])
            for k in c["differ"]:
                if not k.endswith("#keys"):
                    print("DIFFERS", name, k)
        out.append("")
        for name, keys in extra.items():
            if keys:
                out.append(f"- leaves only in the other run, {name}: " + ", ".join(sorted(keys)))
        (HERE / "tables" / "identity.md").write_text("\n".join(out) + "\n")
    else:
        out.append("| eye | variant | leaves (state + node table) | equal | differ | hash seeds |")
        out.append("|---|---|---|---|---|---|")
        total = same = 0
        for path in sorted((WORK / "second").glob("bounded_*.json")):
            b = json.loads(path.read_text())
            a = load("eyes", "bounded", b["seed"], b["variant"])
            c = compare(a, b)
            ok = not c["differ"] and not c["only_a"] and not c["only_b"]
            total += 1
            same += ok
            out.append(f"| {b['seed']} | {b['variant']} | {c['state_a']} + {c['nodes_a']} | {c['equal']} | {len(c['differ']) + len(c['only_a']) + len(c['only_b'])} | {a['hash_seed']} / {b['hash_seed']} |")
        out.append("")
        out.append(f"{same} of {total} runs equal in every leaf.")
        (HERE / "tables" / "two_processes.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

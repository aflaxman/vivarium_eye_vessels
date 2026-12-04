"""The rows of the summary that the second builder returns, from results.json (second builder, 14:19 UTC; after numbers were seen). No PyTorch.

    python -I -B fe_return.py            writes ../return_rows.json and prints the rows in short

One row per set, test and k that this experiment ran whole: start minus scratch with both at 0.002, with both at
0.0003, the first test's unequal difference made again, and what the rule gives. Nothing is computed here: every
number and every word is read from results.json (the table maker's), and the form of a cell is fixed below.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def f4(x) -> str:
    return "–" if x is None else f"{x:+.4f}"


def one(d: dict) -> str:
    if not d or d.get("n", 0) < 3:
        return "not run"
    lo, hi = d["without_one_image"]
    return (f"{f4(d['mean'])} ± {d['sd']:.4f} (per draw {' / '.join(f4(x) for x in d['per_draw'])}; without one image {f4(lo)} to {f4(hi)}): {d['reading']}"
            + (f", {d['mark']}" if d["mark"] else ""))


def main() -> int:
    doc = json.loads((ROOT / "results.json").read_text())
    rows = []
    for test, t in doc["tests"].items():
        for k, kd in t["k"].items():
            for sname, s in kd["sets"].items():
                if s["statement"] == "incomplete":
                    continue
                tr = s["trainings"]
                cell = {}
                for r in ("fast", "slow"):
                    parts = [(f"training {n}: " if len(tr) == 2 else "") + one(kd["vs_scratch"][m][r]) for n, m in enumerate(tr, 1)]
                    if len(tr) == 2:
                        ap = s["apart"][r]
                        parts.append(f"the set reads {'the two trainings differ' if s[r] == 'differ' else s[r]}; training 1 minus training 2: {f4(ap['mean'])} ± {ap['sd']:.4f}")
                    else:
                        parts.append("ONE TRAINING")
                    cell[r] = " | ".join(parts)
                first = kd["vs_scratch"][tr[0]].get("first_test_unequal")
                reads = s["statement"] + (f"; {s['labels_or_time']}" if "labels_or_time" in s else "")
                if s["statement"] in ("it depends on the rate", "it depends on the training"):
                    reads += f" (at 0.002: {'the two trainings differ' if s['fast'] == 'differ' else s['fast']}; at 0.0003: {'the two trainings differ' if s['slow'] == 'differ' else s['slow']}; chosen on the k images: {s['chosen']})"
                rows.append({"test": test, "k": k, "start": sname + (" ‡" if test != "octa500_3m" and sname.startswith(("g1", "r2")) else "") + (" (one training)" if len(tr) == 1 else " (two trainings)"),
                             "both_fast": cell["fast"], "both_slow": cell["slow"],
                             "first_test_unequal": one(first) if first else "not a start of the first test", "reads": reads})
    (ROOT / "return_rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    for r in rows:
        print(f"{r['test']} k={r['k']} {r['start']}: {r['reads']}")
    print(len(rows), "rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())

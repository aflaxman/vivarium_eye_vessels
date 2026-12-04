"""The rows of the summary that is handed on, and the numbers of the DESCRIPTION, from results.json. No PyTorch.

    python -I -B fe_rows.py            writes ../summary_rows.json and prints it in short

A row is one set on one test at one k: start minus scratch with both at 0.002, with both at 0.0003, the first test's
unequal difference, and what the rule gives. Nothing is computed here that results.json does not hold, except three
things that are marked as descriptions: the mean of the two trainings of a set, what the higher rate gives a start
beyond what it gives scratch (the difference of the two equal-rate differences), and counts of signs.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402


def f4(x) -> str:
    return "–" if x is None else f"{x:+.4f}"


def one(d: dict) -> str:
    if not d or d.get("n", 0) < 3:
        return "not run"
    lo, hi = d["without_one_image"]
    return (f"{f4(d['mean'])} ± {d['sd']:.4f}; per draw {' / '.join(f4(x) for x in d['per_draw'])}; without one image {f4(lo)} to {f4(hi)}; {d['reading']}"
            + (f" ({d['mark']})" if d["mark"] else ""))


def main() -> int:
    plan, sha = fd_plan.load()
    doc = json.loads(fd_paths.RESULTS_JSON.read_text())
    rows, describe = [], {}
    for test, t in doc["tests"].items():
        for k, kd in t["k"].items():
            for sname, s in kd["sets"].items():
                tr = s["trainings"]
                both = {}
                for r in ("fast", "slow"):
                    both[r] = " | ".join((f"training {n}: " if len(tr) == 2 else "") + one(kd["vs_scratch"][m][r]) for n, m in enumerate(tr, 1))
                    if len(tr) == 2:
                        ap = s.get("apart", {}).get(r)
                        both[r] += f" | set: {s[r]}" + (f" | two trainings apart {f4(ap['mean'])} ± {ap['sd']:.4f}" if ap and ap["n"] == 3 else "")
                first = kd["vs_scratch"][tr[0]].get("first_test_unequal")
                rows.append({"test": test, "k": k, "start": sname + (" (one training)" if len(tr) == 1 else ""), "both_fast": both["fast"], "both_slow": both["slow"],
                             "first_test_unequal": one(first) if first else "not a start of the first test", "reads": s["statement"] + (f"; {s['labels_or_time']}" if "labels_or_time" in s else "")})
                ms = {r: [kd["vs_scratch"][m][r].get("mean") if kd["vs_scratch"][m][r]["n"] == 3 else None for m in tr] for r in ("fast", "slow")}
                if all(x is not None for r in ms for x in ms[r]):
                    describe.setdefault(test, {}).setdefault(k, {})[sname] = {
                        "mean_of_the_trainings_both_at_0.002": sum(ms["fast"]) / len(tr), "mean_of_the_trainings_both_at_0.0003": sum(ms["slow"]) / len(tr),
                        "what_the_higher_rate_gives_the_start_beyond_scratch": sum(ms["fast"]) / len(tr) - sum(ms["slow"]) / len(tr),
                        "image_draws_with_the_sign_of_the_mean": {r: [kd["vs_scratch"][m][r]["image_draws_with_the_sign_of_the_mean"] for m in tr] for r in ("fast", "slow")}}
            if "scratch" in kd["rate_effect"] and kd["rate_effect"]["scratch"]["n"] == 3:
                describe.setdefault(test, {}).setdefault(k, {})["scratch_0.002_minus_0.0003"] = one(kd["rate_effect"]["scratch"])
    out = {"addendum_sha256": sha, "rows": rows, "descriptions": describe}
    (fd_paths.REAL_ROOT / "summary_rows.json").write_text(json.dumps(out, indent=1))
    for r in rows:
        print(f"{r['test']} k={r['k']} {r['start']}: {r['reads']}\n   0.002:  {r['both_fast']}\n   0.0003: {r['both_slow']}\n   first:  {r['first_test_unequal']}")
    print(json.dumps(describe, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""The rows of the summary that is handed on, from results.json (no number typed by hand). No PyTorch.

    python3 -I -B fr_rows.py            writes ../summary_rows.json and prints it

One row per test, k, start and variant: the first test's number, this experiment's number under the variant, training
from scratch under the same variant, and the paired difference on the same draw with its reading by the rule.
"""
from __future__ import annotations

import json
from pathlib import Path

BUILD = Path(__file__).resolve().parent.parent
TESTS = {"rose1_svc": "ROSE-1 superficial (Dice, 5 validation images; validation part NOT clean for the project's pictures)",
         "giarratano": "Giarratano (Dice, 9 validation regions; validation part NOT clean for the project's pictures)"}
NAMES = {"nullcurves": "null set (random curves)", "kreitner": "earlier simulator (Kreitner et al. 2024)"}


def f(x: float, signed: bool = False) -> str:
    return f"{x:+.3f}" if signed else f"{x:.3f}"


def pm(r: dict) -> str:
    return f"{f(r['mean'])} ± {f(r['sd'])} ({' / '.join(f(x) for x in r['per_draw'])})"


def main() -> None:
    doc = json.loads((BUILD / "results.json").read_text())
    rows = []
    for b in doc["blocks"]:
        by = {(r["who"], r["init"]): r for r in b["scores"]}
        ts = {(r["variant"], r["a"]): r for r in b["to_scratch"]}
        eff = {(e["variant"], e["init"]): e for e in b["effects"]}
        for variant in ("rate", "long"):
            if variant not in b["variants"]:
                continue
            scratch_who = "base" if variant == "rate" else "long"
            for init in b["inits"][1:]:
                d, d0 = ts.get((variant, init)), ts.get(("first", init))
                if d is None or (variant, init) not in by:
                    continue
                s = by[(scratch_who, "scratch")]
                e = eff.get((variant, init))
                rows.append({
                    "test": TESTS[b["test"]], "k": str(b["k"]),
                    "start": f"{NAMES.get(init, init + ' ‡')}; variant {variant.upper()} ({'start at 0.002, first test`s steps' if variant == 'rate' else 'first test`s rates, 4 x steps'})".replace("`", "'"),
                    "first_test": f"{pm(by[('first', init)])} at 0.0003; minus scratch {f(d0['mean'], True)} ± {f(d0['sd'])} -> {d0['reading']}",
                    "this_test": f"{pm(by[(variant, init)])}" + ("" if e is None else f"; minus the first test's run of the same start {f(e['mean'], True)} ± {f(e['sd'])} (between the two experiments)"),
                    "from_scratch": f"{pm(s)} ({s['steps']} steps at {s['lr']:g}" + ("; the first test's cell made again, identical" if scratch_who == "base" else "") + ")",
                    "minus_scratch_reads": f"{f(d['mean'], True)} ± {f(d['sd'])} ({' / '.join(f(x, True) for x in d['per_draw'])}) -> {d['reading']}" + (f" [{d['why']}]" if d["why"] else "")
                                           + f"; end loss minus scratch {f(d['loss_mean'], True)}, score on its training images minus scratch {f(d['fit_mean'], True)}"
                                           + (" (lower in every draw)" if d["fit_lower_in_every_draw"] else ""),
                })
        e = eff.get(("slow", "scratch"))
        if e is not None and ("slow", "scratch") in by:
            rows.append({"test": TESTS[b["test"]], "k": str(b["k"]), "start": "from scratch; variant SLOW (the control: 0.0003, first test's steps)",
                         "first_test": f"{pm(by[('first', 'scratch')])} at 0.002", "this_test": pm(by[("slow", "scratch")]),
                         "from_scratch": f"{pm(by[('base', 'scratch')])} (base: 0.002; the first test's cell made again, identical)",
                         "minus_scratch_reads": f"{f(e['mean'], True)} ± {f(e['sd'])} ({' / '.join(f(x, True) for x in e['per_draw'])}) -> {e['reading']}" + (f" [{e['why']}]" if e["why"] else "")
                                                + f"; end loss {f(e['loss_mean'], True)}, score on its training images {f(e['fit_mean'], True)}"})
        e = eff.get(("long", "scratch"))
        if e is not None and ("long", "scratch") in by:
            rows.append({"test": TESTS[b["test"]], "k": str(b["k"]), "start": "from scratch; variant LONG (0.002, 4 x steps)",
                         "first_test": f"{pm(by[('first', 'scratch')])} at 0.002, first test's steps", "this_test": pm(by[("long", "scratch")]),
                         "from_scratch": f"{pm(by[('base', 'scratch')])} (base: the first test's cell made again, identical)",
                         "minus_scratch_reads": f"{f(e['mean'], True)} ± {f(e['sd'])} ({' / '.join(f(x, True) for x in e['per_draw'])}) -> {e['reading']}" + (f" [{e['why']}]" if e["why"] else "")
                                                + f"; end loss {f(e['loss_mean'], True)}, score on its training images {f(e['fit_mean'], True)}"})
    (BUILD / "summary_rows.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    print(json.dumps(rows, indent=1, ensure_ascii=False))
    print(len(rows), "rows")


if __name__ == "__main__":
    main()

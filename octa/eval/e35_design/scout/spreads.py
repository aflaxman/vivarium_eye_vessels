"""E35 scout: the spreads that the four few-label experiments measured, computed again from their own records
(validation-part records in the experiments' folders; nothing of eval/runs, no picture, no test part)."""
from __future__ import annotations

import json
import re
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

EVAL = Path(__file__).resolve().parent.parent.parent
HERE = Path(__file__).resolve().parent
FOLDERS = {"E27": EVAL / "few_dev" / "runs", "E27b": EVAL / "few_rate" / "build" / "runs", "E27c": EVAL / "few_equal" / "build" / "runs", "E27d": EVAL / "draws" / "build" / "runs"}
# which trainings (seeds of the pre-training) belong to one simulated set
SETS = {
    "E27c": {"nullcurves": ["nullcurves", "nullcurves_t2"], "kreitner": ["kreitner", "kreitner_t2"], "g1lumen_units_inner": ["g1lumen_units_inner", "g1lumen_units_inner_t2"],
             "g1_units_inner": ["g1_units_inner", "g1_units_inner_t2"]},
    "E27d": {"U": ["U_s0", "U_s1", "U_s2"], "null": ["null_s0", "null_s1", "null_s2"], "earlier": ["earlier_s0", "earlier_s1"]},
}


def load() -> dict:
    cells: dict = defaultdict(dict)  # (exp, test, k, variant, init) -> {draw: rec}
    for exp, folder in FOLDERS.items():
        for p in sorted(folder.glob("*.json")):
            r = json.loads(p.read_text())
            if r.get("k") in (0, None) or r.get("draw") is None:
                continue
            variant = r.get("variant") or ("first" if exp == "E27" else "?")
            prim = r["primary"]
            wg = r.get("wider_grid") or {}
            cells[(exp, r["test_set"], int(r["k"]), variant, r["init"])][int(r["draw"])] = {
                "score": r["summary"][prim]["mean"], "lr": r["lr"], "steps": r["steps"], "seed": r["seed"], "threshold": r["threshold"], "loss_last": r["loss_last"],
                "select_score": r["select_score"], "train_time_s": r["train_time_s"], "wider": (wg.get("summary") or {}).get(prim, {}).get("mean"), "wider_threshold": wg.get("threshold"),
                "primary": prim, "pred_fraction": r["summary"]["pred_fraction"]["mean"], "label_fraction": r["summary"]["label_fraction"]["mean"], "n_val": r["n_test"],
                "ceiling": (r.get("output_check") or {}).get("ceiling")}
    return cells


def stat(v: list[float]) -> dict:
    a = np.array(v, float)
    return {"n": int(len(a)), "mean": float(a.mean()), "sd": float(a.std(ddof=1)) if len(a) > 1 else None, "min": float(a.min()), "max": float(a.max()), "range": float(a.max() - a.min())}


def main() -> None:
    cells = load()
    out: dict = {"arms": [], "seed_pairs": [], "gain_vs_scratch": []}
    for key in sorted(cells):
        exp, test, k, variant, init = key
        d = cells[key]
        draws = sorted(d)
        s = stat([d[i]["score"] for i in draws])
        out["arms"].append({"exp": exp, "test": test, "k": k, "variant": variant, "init": init, "lr": d[draws[0]]["lr"], "steps": d[draws[0]]["steps"], "draws": draws, "primary": d[draws[0]]["primary"],
                            "per_draw": [round(d[i]["score"], 4) for i in draws], **{f"score_{a}": b for a, b in s.items()}, "loss_last": [round(d[i]["loss_last"], 3) for i in draws],
                            "thresholds": [d[i]["threshold"] for i in draws], "ceilings": [d[i]["ceiling"] for i in draws],
                            "train_time_s": [round(d[i]["train_time_s"]) for i in draws], "marked_share": [round(d[i]["pred_fraction"], 3) for i in draws],
                            "labelled_share_of_validation": round(d[draws[0]]["label_fraction"], 3)})
        if init != "scratch":
            sk = (exp, test, k, "base" if (exp == "E27b" and variant == "rate") else variant, "scratch")
            if sk in cells and all(i in cells[sk] for i in draws):
                g = [d[i]["score"] - cells[sk][i]["score"] for i in draws]
                gs = stat(g)
                out["gain_vs_scratch"].append({"exp": exp, "test": test, "k": k, "variant": variant, "init": init, "lr_start": d[draws[0]]["lr"], "lr_scratch": cells[sk][draws[0]]["lr"],
                                               "per_draw": [round(x, 4) for x in g], "mean": gs["mean"], "sd_over_draws": gs["sd"]})
    for exp, sets in SETS.items():
        for (e, test, k, variant, init) in sorted(cells):
            pass
        keys = sorted({(t, k, v) for (e, t, k, v, i) in cells if e == exp})
        for test, k, variant in keys:
            for sname, members in sets.items():
                have = [m for m in members if (exp, test, k, variant, m) in cells]
                for a, b in combinations(have, 2):
                    da, db = cells[(exp, test, k, variant, a)], cells[(exp, test, k, variant, b)]
                    common = sorted(set(da) & set(db))
                    diffs = [da[i]["score"] - db[i]["score"] for i in common]
                    out["seed_pairs"].append({"exp": exp, "test": test, "k": k, "variant": variant, "set": sname, "a": a, "b": b, "per_draw": [round(x, 4) for x in diffs],
                                              "mean": float(np.mean(diffs)), "largest_single": float(np.max(np.abs(diffs)))})
    (HERE / "spreads.json").write_text(json.dumps(out, indent=1))
    print("ARMS: exp test k variant init lr | per draw | mean sd | end loss | thresholds | ceilings")
    for r in out["arms"]:
        if r["init"] == "scratch" or r["exp"] in ("E27", "E27b"):
            print(f"{r['exp']:5s} {r['test']:11s} k{r['k']:<2d} {r['variant']:5s} {r['init']:22s} lr {r['lr']:<6g} steps {r['steps']:<4d} {r['primary']:5s} {r['per_draw']} mean {r['score_mean']:.4f} sd {r['score_sd'] if r['score_sd'] is None else round(r['score_sd'], 4)} "
                  f"loss {r['loss_last']} thr {r['thresholds']} ceil {r['ceilings']} t {r['train_time_s']} marked {r['marked_share']} labelled {r['labelled_share_of_validation']}")
    print("\nGAINS: start minus scratch of the same draw")
    for r in out["gain_vs_scratch"]:
        print(f"{r['exp']:5s} {r['test']:11s} k{r['k']:<2d} {r['variant']:5s} {r['init']:22s} lr {r['lr_start']} vs {r['lr_scratch']}: {r['per_draw']} mean {r['mean']:+.4f} sd {r['sd_over_draws'] if r['sd_over_draws'] is None else round(r['sd_over_draws'], 4)}")
    print("\nSEED PAIRS: two trainings (seeds of the pre-training) of one set, same draw of the labelled images")
    for r in out["seed_pairs"]:
        print(f"{r['exp']:5s} {r['test']:11s} k{r['k']:<2d} {r['variant']:5s} {r['set']:20s} {r['a']} - {r['b']}: {r['per_draw']} mean {r['mean']:+.4f} largest single {r['largest_single']:.4f}")


if __name__ == "__main__":
    main()

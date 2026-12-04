"""The diagnosis again, from the records of the FIRST few-label test alone (eval/few_dev/runs), by code of my own.

No PyTorch, no picture: JSON records only. Nothing of the builder's code or of the first test's code is imported.

For every test, k and pre-trained start, on each of the three draws, against the run FROM SCRATCH OF THE SAME DRAW:
  d_loss   loss at the end (the record's loss_last: mean of the last 50 steps) minus that of scratch
  d_fit    score on the k trained images (the record's select_score: the primary score on the k images at the
           threshold chosen on them) minus that of scratch
  d_val    validation score (mean of the per-image primary score of the validation images) minus that of scratch
and the counts: in how many of the four starts is d_loss > 0 / d_fit < 0 / d_val < 0 in EVERY draw.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parents[3]
FIRST = EVAL / "few_dev" / "runs"
OUT = Path(__file__).resolve().parents[1] / "out"

TESTS = ["giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"]
KS = [1, 5, 20]
DRAWS = [0, 1, 2]


def mean(v):
    return sum(v) / len(v)


def sd(v):
    return statistics.stdev(v) if len(v) > 1 else float("nan")


def spearman(a, b):
    """Rank correlation without ties handling beyond average ranks."""
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for m in range(i, j + 1):
                r[order[m]] = (i + j) / 2.0
            i = j + 1
        return r
    ra, rb = ranks(a), ranks(b)
    ma, mb = mean(ra), mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else float("nan")


def main() -> None:
    recs = {}
    n_zero = 0
    for p in sorted(FIRST.glob("*.json")):
        r = json.loads(p.read_text())
        if r.get("k", 0) == 0 or r.get("steps", 0) == 0:
            n_zero += 1
            continue
        prim = r["primary"]
        val = mean([row[prim] for row in r["per_image"]])
        recs[(r["test_set"], r["k"], r["draw"], r["init"])] = {
            "loss_last": r["loss_last"], "loss_first": r["loss_first"], "fit": r["select_score"], "val": val, "thr": r["threshold"],
            "lr": r["lr"], "steps": r["steps"], "seed": r["seed"], "curve_len": len(r.get("curve") or []),
            "marked": mean([row["pred_fraction"] for row in r["per_image"]]), "labelled": mean([row["label_fraction"] for row in r["per_image"]]),
            "trained_on": r["trained_on"], "primary": prim,
        }
    print(f"records read: {len(recs)} trainings, {n_zero} readings without training")
    assert len(recs) == 180, len(recs)
    print("records with a non-empty `curve`:", sum(v["curve_len"] > 0 for v in recs.values()))
    lrs = sorted({(k[3] == "scratch", v["lr"]) for k, v in recs.items()})
    print("rates (from scratch?, rate):", lrs)
    out = {"cells": {}, "counts": {}}
    print()
    print("test         k  | loss higher | fit lower | val lower | all three | val higher | rank agreement fit~val | starts with all three")
    for test in TESTS:
        inits = sorted({k[3] for k in recs if k[0] == test and k[3] != "scratch"})
        for k in KS:
            cnt = {"loss_higher": 0, "fit_lower": 0, "val_lower": 0, "all_three": 0, "val_higher": 0, "fit_and_val_lower": 0}
            names_all = []
            for init in inits:
                dl, df, dv = [], [], []
                for d in DRAWS:
                    a, s = recs[(test, k, d, init)], recs[(test, k, d, "scratch")]
                    assert a["trained_on"] == s["trained_on"] and a["seed"] == s["seed"] and a["steps"] == s["steps"], (test, k, d, init)
                    dl.append(a["loss_last"] - s["loss_last"])
                    df.append(a["fit"] - s["fit"])
                    dv.append(a["val"] - s["val"])
                lh, fl, vl, vh = all(x > 0 for x in dl), all(x < 0 for x in df), all(x < 0 for x in dv), all(x > 0 for x in dv)
                cnt["loss_higher"] += lh
                cnt["fit_lower"] += fl
                cnt["val_lower"] += vl
                cnt["val_higher"] += vh
                cnt["all_three"] += lh and fl and vl
                cnt["fit_and_val_lower"] += fl and vl
                if lh and fl and vl:
                    names_all.append(init)
                out["cells"][f"{test}|{k}|{init}"] = {
                    "d_loss": dl, "d_fit": df, "d_val": dv, "m_loss": mean(dl), "m_fit": mean(df), "m_val": mean(dv),
                    "loss": [recs[(test, k, d, init)]["loss_last"] for d in DRAWS], "fit": [recs[(test, k, d, init)]["fit"] for d in DRAWS],
                    "val": [recs[(test, k, d, init)]["val"] for d in DRAWS], "thr": [recs[(test, k, d, init)]["thr"] for d in DRAWS],
                    "marked": [recs[(test, k, d, init)]["marked"] for d in DRAWS],
                    "loss_higher_every_draw": lh, "fit_lower_every_draw": fl, "val_lower_every_draw": vl}
            out["cells"][f"{test}|{k}|scratch"] = {
                "loss": [recs[(test, k, d, "scratch")]["loss_last"] for d in DRAWS], "fit": [recs[(test, k, d, "scratch")]["fit"] for d in DRAWS],
                "val": [recs[(test, k, d, "scratch")]["val"] for d in DRAWS], "thr": [recs[(test, k, d, "scratch")]["thr"] for d in DRAWS],
                "marked": [recs[(test, k, d, "scratch")]["marked"] for d in DRAWS], "labelled": [recs[(test, k, d, "scratch")]["labelled"] for d in DRAWS]}
            rho = []
            for d in DRAWS:
                five = ["scratch"] + inits
                rho.append(spearman([recs[(test, k, d, i)]["fit"] for i in five], [recs[(test, k, d, i)]["val"] for i in five]))
            cnt["rank_agreement"] = mean(rho)
            cnt["rank_agreement_per_draw"] = rho
            out["counts"][f"{test}|{k}"] = cnt
            print(f"{test:12s} {k:2d} |   {cnt['loss_higher']} of 4    |  {cnt['fit_lower']} of 4   |  {cnt['val_lower']} of 4   |  {cnt['all_three']} of 4   |  {cnt['val_higher']} of 4    |  {mean(rho):+.2f}  | {names_all}")
    for test, k in (("rose1_svc", 20), ("rose1_svc", 5), ("rose1_svc", 1), ("giarratano", 20), ("giarratano", 1), ("octa500_3m", 20), ("rose1_dvc", 20)):
        print()
        print(f"{test}, k = {k}: per draw (0 / 1 / 2), then the mean difference to scratch (loss, fit on the k images, validation); thresholds; marked share")
        inits = sorted({kk[3] for kk in recs if kk[0] == test and kk[3] != "scratch"})
        c = out["cells"][f"{test}|{k}|scratch"]
        f3 = lambda v: " / ".join(f"{x:.3f}" for x in v)  # noqa: E731
        print(f"  {'scratch':18s} loss {f3(c['loss'])} | fit {f3(c['fit'])} | val {f3(c['val'])} | thr {c['thr']} | marked {f3(c['marked'])} (labelled {f3(c['labelled'])})")
        for init in inits:
            c = out["cells"][f"{test}|{k}|{init}"]
            ratio = c["m_fit"] / c["m_val"] if c["m_val"] else float("nan")
            print(f"  {init:18s} loss {f3(c['loss'])} | fit {f3(c['fit'])} | val {f3(c['val'])} | thr {c['thr']} | marked {f3(c['marked'])} || "
                  f"d_loss {c['m_loss']:+.4f}  d_fit {c['m_fit']:+.4f}  d_val {c['m_val']:+.4f}  fit/val deficit {ratio:.2f}  "
                  f"fit minus val per start: {mean(c['fit']) - mean(c['val']):.3f}")
        s = out["cells"][f"{test}|{k}|scratch"]
        print(f"  scratch: fit minus val {mean(s['fit']) - mean(s['val']):.3f}")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "diagnosis_mine.json").write_text(json.dumps(out, indent=1))
    print("\nwritten:", OUT / "diagnosis_mine.json")


if __name__ == "__main__":
    sys.exit(main())

"""Task 4: saved networks scored again from their weights, with the numpy network and the scores of vlib.py.

    python -I -B rescore.py TAG TEST SEED [TAG TEST SEED ...]   -> out/rescore__<tag>__<test>__s<seed>.json (numbers only)

Per network: Dice (mask tests) or cl-F1 at 3 px (deep) at the threshold of its record, at the threshold that makes it mark the
graders' fraction over the development part, and over a grid; all on the development part and on the validation part alone.
The record's own per-picture scores are held against mine. No probability map is written anywhere.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib as v  # noqa: E402

GRID = [round(0.05 * i, 2) for i in range(1, 20)] + [0.97, 0.98, 0.99, 0.995, 0.998]


def score_at(probs, samples, thr, deep):
    rows = []
    for p, s in zip(probs, samples):
        valid = s["valid"] if s["valid"] is not None else np.ones(p.shape, bool)
        pred = (p >= thr) & valid
        target = s["target"] & valid
        row = dict(dice=v.dice(pred, target), pred_fraction=float(pred.sum()) / float(valid.sum()))
        if deep:
            row.update(v.cl_scores(pred, s["centre"] & valid))
        rows.append(row)
    return rows


def means(rows, samples, key):
    a = np.array([r[key] for r in rows])
    val = np.array([s["part"] == "val" for s in samples])
    return dict(dev=float(a.mean()), train_part=float(a[~val].mean()), val_part=float(a[val].mean()))


def one(tag: str, test: str, seed: int) -> dict:
    t0 = time.time()
    rec = json.loads((v.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
    sd = v.read_weights(v.WEIGHTS / f"{tag}__{test}__unet__s{seed}.pt")
    samples = v.dev(test)
    assert [("train_" if test.startswith("rose1") else "") + s["sid"] for s in samples] == [r["sid"] for r in rec["per_image"]]
    probs = [v.predict(sd, s) for s in samples]
    deep = test == "rose1_dvc"
    key = "cl_f1" if deep else "dice"
    thr = rec["threshold"]
    rows = score_at(probs, samples, thr, deep)
    theirs = np.array([r[key] for r in rec["per_image"]])
    mine = np.array([r[key] for r in rows])
    theirs_frac = np.array([r["pred_fraction"] for r in rec["per_image"]])
    mine_frac = np.array([r["pred_fraction"] for r in rows])
    # the graders' marked fraction over the development part: pooled over valid pixels
    valids = [s["valid"] if s["valid"] is not None else np.ones(p.shape, bool) for p, s in zip(probs, samples)]
    label_fraction = float(np.mean([(s["target"] & m).sum() / m.sum() for s, m in zip(samples, valids)]))
    allp = np.concatenate([p[m] for p, m in zip(probs, valids)])
    thr_fraction = float(np.quantile(allp, 1.0 - label_fraction))
    rows_f = score_at(probs, samples, thr_fraction, deep)
    # the threshold that gives each PICTURE the fraction of its own label (a stricter equal-amount reading)
    rows_own = []
    for p, s, m in zip(probs, samples, valids):
        f = float((s["target"] & m).sum()) / float(m.sum())
        t = float(np.quantile(p[m], 1.0 - f)) if f > 0 else 2.0
        rows_own.append(score_at([p], [s], t, deep)[0])
    grid = {}
    grid_rows_early = {t: score_at(probs, samples, t, deep) for t in GRID}
    for t in GRID:
        r = grid_rows_early[t]
        grid[str(t)] = dict(means(r, samples, key), marked=float(np.mean([x["pred_fraction"] for x in r])))
    # like for like with the filter, whose numbers were searched on the real TRAINING part: the grid threshold that is best on
    # the training part alone, read on the validation part
    is_val = np.array([s["part"] == "val" for s in samples])
    grid_rows = grid_rows_early
    best_t = max(GRID, key=lambda t: float(np.mean([r[key] for r, m in zip(grid_rows[t], is_val) if not m])))
    rows_tb = grid_rows[best_t]
    out = dict(tag=tag, test=test, seed=seed, primary=key, record_threshold=thr, n=len(samples), seconds=round(time.time() - t0),
               threshold_best_on_training_part=best_t, at_threshold_best_on_training_part=means(rows_tb, samples, key),
               marked_at_graders_fraction=float(np.mean([r["pred_fraction"] for r in rows_f])),
               per_picture_at_graders_fraction=[float(r[key]) for r in rows_f], per_picture_at_training_best=[float(r[key]) for r in rows_tb],
               per_picture_at_own_fraction=[float(r[key]) for r in rows_own],
               record_mean=float(theirs.mean()), mine_at_record_threshold=means(rows, samples, key),
               largest_difference_per_picture=float(np.abs(theirs - mine).max()),
               largest_difference_of_marked_fraction=float(np.abs(theirs_frac - mine_frac).max()),
               marked_at_record_threshold=float(mine_frac.mean()), graders_fraction=label_fraction,
               threshold_at_graders_fraction=thr_fraction, at_graders_fraction=means(rows_f, samples, key),
               at_each_pictures_own_fraction=means(rows_own, samples, key), grid=grid,
               best_on_grid=max(((k, g["dev"]) for k, g in grid.items()), key=lambda kv: kv[1]),
               per_picture=[dict(sid=s["sid"], part=s["part"], mine=float(a), record=float(b)) for s, a, b in zip(samples, mine, theirs)])
    (v.OUT / f"rescore__{tag}__{test}__s{seed}.json").write_text(json.dumps(out, indent=1))
    print(f"{tag} on {test} s{seed}: record {theirs.mean():.4f} mine {mine.mean():.4f} (largest difference per picture {np.abs(theirs - mine).max():.5f}; "
          f"marked {mine_frac.mean():.4f} against graders {label_fraction:.4f}); at the graders' fraction (thr {thr_fraction:.3f}) "
          f"{out['at_graders_fraction']}; validation part at the record's threshold {out['mine_at_record_threshold']['val_part']:.4f}; "
          f"best on grid {out['best_on_grid']}; {out['seconds']} s", flush=True)
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    for i in range(0, len(args), 3):
        if (v.OUT / f"rescore__{args[i]}__{args[i + 1]}__s{int(args[i + 2])}.json").exists() and "--again" not in args:
            continue
        if not (v.WEIGHTS / f"{args[i]}__{args[i + 1]}__unet__s{int(args[i + 2])}.pt").exists() or not (v.RUNS_DEV / f"dev__sim__{args[i]}__{args[i + 1]}__unet__s{int(args[i + 2])}.json").exists():
            print("no weights or record yet:", args[i], args[i + 1], args[i + 2], flush=True)
            continue
        one(args[i], args[i + 1], int(args[i + 2]))

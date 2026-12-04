"""The numbers of the colleague's account, made again from the per-image values of the records with my own sums.

Reads runs/, runs_dev/ and runs_superseded/filter_search_two_step/; prints each claim beside what the records give.
"""
import json
from pathlib import Path

import numpy as np

EVAL = Path(__file__).resolve().parent.parent
TESTS = ("giarratano", "rose1_svc", "octa500_3m", "rose1_dvc")
PRIMARY = {"giarratano": "dice", "rose1_svc": "dice", "octa500_3m": "dice", "rose1_dvc": "cl_f1"}


def rec(name: str, folder: str = "runs") -> dict:
    return json.loads((EVAL / folder / f"{name}.json").read_text())


def vals(r: dict, key: str) -> np.ndarray:
    return np.array([x[key] for x in r["per_image"]])


def ms(v: np.ndarray) -> str:
    return f"{v.mean():.3f} +- {v.std(ddof=1):.3f}"


out = {}
print("== filter rows: two steps -> joint (test part), and on how many test images the joint row is better")
for test in TESTS:
    p = PRIMARY[test]
    best = {}
    for method in ("adaptive_threshold", "vesselness"):
        new, old = rec(f"filter__{test}__{method}"), rec(f"filter_twostep__{test}__{method}", "runs_superseded/filter_search_two_step")
        d = vals(new, p) - vals(old, p)
        best[method] = new
        print(f"  {test:11s} {method:19s} training {old['train_score']:.3f} -> {new['train_score']:.3f}; test {vals(old, p).mean():.3f} -> {vals(new, p).mean():.3f}; "
              f"joint better on {(d > 0).sum()} of {len(d)}; joint >= two-step on training images: {new['train_score'] >= old['train_score']}")
    by_train = max(best, key=lambda m: best[m]["train_score"])
    by_test = max(best, key=lambda m: vals(best[m], p).mean())
    out[test] = {"best_by_train": by_train, "best_by_test": by_test}
    print(f"  {test:11s} best filter by training score: {by_train}; by test score: {by_test}")

print("== earlier simulator (seed 0) and null set against the best filter and each other, test part, per image")
for test in TESTS:
    p = PRIMARY[test]
    f = rec(f"filter__{test}__{out[test]['best_by_train']}")
    k = rec(f"sim__kreitner__{test}__unet__s0")
    n = rec(f"sim__nullcurves__{test}__unet__s0")
    s = rec(f"sup__{test}__unet__s0")
    d = vals(k, p) - vals(f, p)
    dn = vals(k, p) - vals(n, p)
    print(f"  {test:11s} filter {ms(vals(f, p))}; earlier simulator {ms(vals(k, p))} (minus filter {d.mean():+.3f}, better on {(d > 0).sum()} of {len(d)}); "
          f"null set {ms(vals(n, p))}; earlier simulator minus null {dn.mean():+.3f} +- {dn.std(ddof=1):.3f} (better on {(dn > 0).sum()} of {len(dn)}); all labels {vals(s, p).mean():.3f}")
    extra = {key: (round(float(vals(n, key).mean()), 3), round(float(vals(k, key).mean()), 3)) for key in ("dice", "cldice", "cl_f1", "cl_f1_t1", "cl_recall", "pred_fraction", "label_fraction")}
    print(f"  {'':11s} null set / earlier simulator: {extra}")
    fr = EVAL / "runs" / f"sim__kreitner__{test}__frnet__s0.json"
    if fr.exists():
        d2 = vals(json.loads(fr.read_text()), p) - vals(f, p)
        print(f"  {'':11s} full-resolution network of the earlier simulator minus filter {d2.mean():+.3f}, better on {(d2 > 0).sum()} of {len(d2)} ({vals(json.loads(fr.read_text()), p).mean():.3f})")
st = rec("sim__kreitnerstroke__octa500_3m__unet__s0")
print(f"  stroke-label row on OCTA-500: {vals(st, 'dice').mean():.3f}")

print("== few labels on Giarratano: scratch, null set, earlier simulator (Dice, mean over three draws)")
for k in (1, 2, 5, 10, 20):
    m = {init: np.array([vals(rec(f"few__giarratano__unet__k{k}__d{d}__{init}"), "dice").mean() for d in range(3)]) for init in ("scratch", "nullcurves", "kreitner")}
    gn, gk, pair = m["nullcurves"] - m["scratch"], m["kreitner"] - m["scratch"], m["kreitner"] - m["nullcurves"]
    print(f"  k={k:2d} scratch {m['scratch'].mean():.3f}; null {m['nullcurves'].mean():.3f} ({gn.mean():+.3f} +- {gn.std(ddof=1):.3f}); earlier {m['kreitner'].mean():.3f} "
          f"({gk.mean():+.3f} +- {gk.std(ddof=1):.3f}); earlier minus null {pair.mean():+.3f} +- {pair.std(ddof=1):.3f}  per draw {np.round(pair, 3).tolist()}")
few = [rec(p.stem) for p in sorted((EVAL / "runs").glob("few__giarratano__unet__*__nullcurves.json"))]
print(f"  {len(few)} few-label records after the null set; all start from lr {set(r['lr'] for r in few)}, seeds {sorted(set(r['seed'] for r in few))}; train_ids equal to the scratch run's of the same draw: "
      f"{all(r['train_ids'] == rec(r['name'].replace('nullcurves', 'scratch'))['train_ids'] and r['steps'] == rec(r['name'].replace('nullcurves', 'scratch'))['steps'] for r in few)}")

print("== the bar of the development mode: whole development part / validation part (seeds pooled: mean of the per-seed means)")
diffs = []
for test in TESTS:
    p = PRIMARY[test]
    f = rec(f"dev__filter__{test}__{out[test]['best_by_train']}", "runs_dev")
    val_ids = set(f["dev_parts"]["val"])

    def both(r: dict) -> tuple[float, float]:
        v = vals(r, p)
        w = np.array([x[p] for x in r["per_image"] if x["sid"] in val_ids])
        return float(v.mean()), float(w.mean())

    line = f"  {test:11s} filter ({out[test]['best_by_train']}) {both(f)[0]:.3f} / {both(f)[1]:.3f}"
    for tag in ("nullcurves", "kreitner"):
        rs = [json.loads(q.read_text()) for q in sorted((EVAL / "runs_dev").glob(f"dev__sim__{tag}__{test}__unet__s*.json"))]
        a = np.array([both(r) for r in rs])
        sd = a[:, 0].std(ddof=1) if len(rs) > 1 else float("nan")
        line += f"; {tag} {a[:, 0].mean():.3f} / {a[:, 1].mean():.3f} ({len(rs)} seeds, SD {sd:.3f}; per seed {np.round(a[:, 0], 3).tolist()})"
        t = rec(f"sim__{tag}__{test}__unet__s0")
        diffs.append((f"{tag} {test}", a[0, 0] - vals(t, p).mean()))
    sup = rec(f"sup__{test}__unet__s0")
    line += f"; all labels, validation part (select_score) {sup['select_score']:.3f}"
    diffs.append((f"filter {test}", both(f)[0] - vals(rec(f"filter__{test}__{out[test]['best_by_train']}"), p).mean()))
    print(line)
for test in ("giarratano", "octa500_3m"):
    a, b = rec(f"dev__sim__kreitner__{test}__frnet__s0", "runs_dev"), rec(f"sim__kreitner__{test}__frnet__s0")
    diffs.append((f"kreitner frnet {test}", vals(a, "dice").mean() - vals(b, "dice").mean()))
    print(f"  {test}: full-resolution network of the earlier simulator, development part {vals(a, 'dice').mean():.3f}")
a, b = rec("dev__sim__kreitnerstroke__octa500_3m__unet__s0", "runs_dev"), rec("sim__kreitnerstroke__octa500_3m__unet__s0")
diffs.append(("kreitnerstroke octa500_3m", vals(a, "dice").mean() - vals(b, "dice").mean()))
print(f"  stroke label on OCTA-500, development part {vals(a, 'dice').mean():.3f}")
d = np.array([x for _, x in diffs])
print(f"  development part minus test part over {len(d)} rows: {d.min():+.3f} ({diffs[int(d.argmin())][0]}) to {d.max():+.3f} ({diffs[int(d.argmax())][0]}); "
      f"median of |difference| {np.median(np.abs(d)):.3f}")

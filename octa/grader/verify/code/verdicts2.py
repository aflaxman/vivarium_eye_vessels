"""Task 4 after the restart: one table of every network read again from its weights (out/rescore__*.json), and the pairs that
came in late (second trainings, the variants of block C). Reads my own files only. Numbers only.

    python -I -B verdicts2.py -> out/verdicts2.json, out/verdicts2.txt
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib as v

rows = {}
for p in sorted(v.OUT.glob("rescore__*.json")):
    r = json.loads(p.read_text())
    key = "cl_f1" if r["test"] == "rose1_dvc" else "dice"
    val = np.array([x["part"] == "val" for x in r["per_picture"]])
    rows.setdefault((r["test"], r["tag"]), []).append(dict(
        seed=r["seed"], record=r["record_mean"], own=r["mine_at_record_threshold"]["dev"], own_val=r["mine_at_record_threshold"]["val_part"],
        frac=r["at_graders_fraction"]["dev"], frac_val=r["at_graders_fraction"]["val_part"], fitted_val=r["at_threshold_best_on_training_part"]["val_part"],
        best=r["best_on_grid"][1], best_thr=r["best_on_grid"][0], thr=r["record_threshold"], thr_fitted=r["threshold_best_on_training_part"],
        marked=r["marked_at_record_threshold"], graders=r["graders_fraction"], diff=r["largest_difference_per_picture"],
        pp_frac=r["per_picture_at_graders_fraction"], pp_own=[x["mine"] for x in r["per_picture"]], val=val.tolist()))
lines = []
def say(s=""):
    lines.append(s); print(s, flush=True)
say("test | set | seeds | own thr (dev, val) | graders' fraction (dev, val) | thr fitted on training part, read on val | best of grid | thr | marked (graders)")
for (test, tag), rs in sorted(rows.items()):
    rs.sort(key=lambda r: r["seed"])
    f = lambda k: " / ".join(f"{r[k]:.4f}" for r in rs)
    say(f"{test} | {tag} | {[r['seed'] for r in rs]} | {f('own')} , {f('own_val')} | {f('frac')} , {f('frac_val')} | {f('fitted_val')} | {f('best')} at {[r['best_thr'] for r in rs]} | {[r['thr'] for r in rs]} | {f('marked')} ({rs[0]['graders']:.4f})")
say(f"\nnetworks read again: {sum(len(x) for x in rows.values())}; largest difference of a picture's score from its record: {max(r['diff'] for x in rows.values() for r in x):.5f}")

def m(test, tag, k):
    return [r[k] for r in rows.get((test, tag), [])]
PAIRS = [("rose1_svc", "g1_units_svc", "r2_units_all_svc"), ("rose1_svc", "g1_sprouts_svc", "r2_sprouts_all_svc"),
         ("rose1_svc", "g1s_units_svc", "r2_units_all_svc"), ("rose1_svc", "g1s_units_svc", "g1_units_svc"),
         ("rose1_svc", "g1w_units_svc", "g1_units_svc"), ("rose1_svc", "g1w_units_svc", "r2_units_all_svc"),
         ("rose1_svc", "g1l_units_svc", "g1_units_svc"), ("rose1_svc", "g1l_units_svc", "r2_units_all_svc"),
         ("giarratano", "g1_units_svc", "r2_units_all_svc"), ("giarratano", "g1_sprouts_svc", "r2_sprouts_all_svc"),
         ("giarratano", "g1s_units_svc", "g1_units_svc"), ("giarratano", "g1s_units_svc", "r2_units_all_svc"),
         ("rose1_dvc", "g1_units_dvc", "g1old_units_dvc"), ("rose1_dvc", "g1_sprouts_dvc", "g1old_sprouts_dvc"),
         ("rose1_dvc", "g1s_units_dvc", "g1_units_dvc"), ("rose1_dvc", "g1s_units_dvc", "g1old_units_dvc"),
         ("rose1_dvc", "g1l_units_dvc", "g1_units_dvc"), ("rose1_dvc", "g1l_units_dvc", "g1old_units_dvc"),
         ("octa500_3m", "g1_units_inner", "r2_units_all_inner"), ("octa500_3m", "g1lumen_units_inner", "r2_units_all_inner"),
         ("octa500_3m", "g1lumen_units_inner", "g1_units_inner"), ("octa500_3m", "g1_sprouts_inner", "r2_sprouts_all_inner"),
         ("octa500_3m", "g1lumen_sprouts_inner", "r2_sprouts_all_inner"), ("octa500_3m", "g1lumen_sprouts_inner", "g1_sprouts_inner"),
         ("octa500_3m", "g1lumen_units_inner", "r2_units_loss_inner_large2")]
out = {"pairs": []}
say("\nnew minus old, points; in brackets the smallest and the largest pairing of trainings; spread = largest minus smallest training of a side")
for test, a, b in PAIRS:
    if (test, a) not in rows or (test, b) not in rows:
        continue
    doc = dict(test=test, new=a, old=b, seeds_new=m(test, a, "seed"), seeds_old=m(test, b, "seed"))
    txt = []
    for k in ("own", "own_val", "frac", "frac_val", "fitted_val", "best"):
        xa, xb = m(test, a, k), m(test, b, k)
        d = 100 * (np.mean(xa) - np.mean(xb))
        lo, hi = 100 * min(p - q for p in xa for q in xb), 100 * max(p - q for p in xa for q in xb)
        sp = [round(100 * (max(x) - min(x)), 2) if len(x) > 1 else None for x in (xa, xb)]
        doc[k] = dict(difference=round(d, 2), pairings=[round(lo, 2), round(hi, 2)], spread=sp, new=[round(x, 4) for x in xa], old=[round(x, 4) for x in xb])
        txt.append(f"{k} {d:+.2f} [{lo:+.2f}, {hi:+.2f}] spread {sp}")
    doc["new_own_minus_old_best"] = round(100 * (np.mean(m(test, a, "own")) - np.mean(m(test, b, "best"))), 2)
    ra, rb = rows[(test, a)][0], rows[(test, b)][0]
    for name, k in (("frac", "pp_frac"), ("own", "pp_own")):
        d = np.array(ra[k]) - np.array(rb[k]); val = np.array(ra["val"])
        doc[f"pictures_{name}"] = dict(higher=int((d > 0).sum()), of=len(d), mean=round(100 * float(d.mean()), 2), se=round(100 * float(d.std(ddof=1) / np.sqrt(len(d))), 2),
                                       val_higher=int((d[val] > 0).sum()), val_of=int(val.sum()))
    out["pairs"].append(doc)
    say(f"{test}: {a} {doc['seeds_new']} minus {b} {doc['seeds_old']}: " + "; ".join(txt) + f"; new at own minus old at best {doc['new_own_minus_old_best']:+.2f}; pictures higher at the graders' fraction "
        f"{doc['pictures_frac']['higher']} of {doc['pictures_frac']['of']} (validation {doc['pictures_frac']['val_higher']} of {doc['pictures_frac']['val_of']}), at own thresholds {doc['pictures_own']['higher']} of {doc['pictures_own']['of']}")
out["networks"] = {f"{t}__{g}": [{k: x for k, x in r.items() if not k.startswith("pp_") and k != "val"} for r in rs] for (t, g), rs in rows.items()}
(v.OUT / "verdicts2.json").write_text(json.dumps(out, indent=1))
(v.OUT / "verdicts2.txt").write_text("\n".join(lines) + "\n")

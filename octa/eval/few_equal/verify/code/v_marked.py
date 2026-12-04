"""Giarratano, k = 5: the marked share of every arm beside its score, and the labelled share of the regions (numbers only). No PyTorch."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import v_common as vc  # noqa: E402
import v_tables as vt  # noqa: E402

sys.path.insert(0, str(vc.THEIRS))
import fd_paths  # noqa: E402,F401

os.environ.update(fd_paths.THREAD_ENV)
import fd_guards  # noqa: E402

watch = vc.Watch().install()
fd_guards.install()
out: dict = {}
for test in ("giarratano", "octa500_3m", "rose1_svc"):
    tr = fd_guards.load_part(test, "train")
    va = fd_guards.load_part(test, "val")

    def share(s) -> float:  # noqa: ANN001
        t = s.target.astype(bool)
        if s.valid is not None:
            return float((t & s.valid).sum() / s.valid.sum())
        return float(t.mean())

    by = {s.sid.split("_")[-1]: share(s) for s in tr}
    out[test] = {"labelled share, training part (mean, min, max)": [round(vc.mean(list(by.values())), 4), round(min(by.values()), 4), round(max(by.values()), 4)],
                 "labelled share, validation part (mean, min, max)": [round(vc.mean([share(s) for s in va]), 4), round(min(share(s) for s in va), 4), round(max(share(s) for s in va), 4)]}
    for k in (1, 5, 20):
        out[test][f"labelled share of the k = {k} images of draws 0, 1, 2"] = [round(vc.mean([by[i] for i in vc.my_draw(test, k, d)]), 4) for d in vc.DRAWS]
print(json.dumps(out, indent=1))
print("watch:", watch.counts())
rows = []
for d in vc.DRAWS:
    for i in ["scratch", "nullcurves", "kreitner", "g1_units_svc", "g1_sprouts_svc"]:
        for v in ("fast", "slow"):
            r = vt.rec3(v, "giarratano", 5, d, i)
            rows.append((d, i, v, vc.rows_mean(r["per_image"]), vc.mean([x["pred_fraction"] for x in r["per_image"]]), r["threshold"], r["select_score"]))
print("Giarratano k = 5: draw, arm, rate, validation Dice, marked share on validation (labelled 0.3713), threshold, score on the k images")
for r in rows:
    print(f"  d{r[0]} {r[1]:16s} {r[2]}: {r[3]:.4f}  marked {r[4]:.4f}  thr {r[5]}  fit {r[6]:.4f}")
import statistics
xs, ys = [r[4] for r in rows], [r[3] for r in rows]
for d in vc.DRAWS:
    x = [r[4] for r in rows if r[0] == d]
    y = [r[3] for r in rows if r[0] == d]
    mx, my = statistics.mean(x), statistics.mean(y)
    cor = sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** 0.5
    print(f"  draw {d}: correlation of marked share and Dice over the ten arms: {cor:+.2f}")
out["giarratano_rows"] = rows
(vc.OUT / "marked.json").write_text(json.dumps(out, indent=1))

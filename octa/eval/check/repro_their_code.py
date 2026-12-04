"""Audit, task 4: run one stored experiment again from scratch with the colleague's code as it now
stands, into a folder of the audit (nothing under eval/runs or eval/weights is written).

    python -I repro_their_code.py sup giarratano unet
    python -I repro_their_code.py sim giarratano unet

The thread count comes from OCTA_EVAL_THREADS (set it to the count of the stored record)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "code"
sys.path.insert(0, str(CODE))
import paths  # noqa: E402

REAL_RUNS = paths.RUNS
paths.RUNS = HERE / "out" / "repro_runs"
paths.WEIGHTS = HERE / "out" / "repro_weights"
import experiments as ex  # noqa: E402

kind, test, net = sys.argv[1:4]
if kind == "sup":
    name = f"sup__{test}__{net}__s0"
    rec = ex.supervised(test, net)
elif kind == "sim":
    name = f"sim__kreitner__{test}__{net}__s0"
    rec = ex.simulated(REAL_RUNS.parent / "simsets" / "kreitner2024", "kreitner", test, net)
else:
    raise SystemExit("kind must be sup or sim")
old = json.loads((REAL_RUNS / f"{name}.json").read_text())
p = rec["primary"]
a = {r["sid"]: r for r in old["per_image"]}
b = {r["sid"]: r for r in rec["per_image"]}
diffs = [abs(a[s][p] - b[s][p]) for s in a]
print(f"REPRO {name}: stored {p} {old['summary'][p]['mean']:.6f} thr {old['threshold']} threads {old.get('threads')} | "
      f"again {rec['summary'][p]['mean']:.6f} thr {rec['threshold']} threads {rec.get('threads')} | "
      f"max per-image difference {max(diffs):.6f}; identical per image: {all(d == 0 for d in diffs)}", flush=True)
for k in ("dice", "cldice", "cl_f1", "cl_f1_t1", "pred_fraction"):
    print(f"    {k:14s} stored {old['summary'][k]['mean']:.4f}  again {rec['summary'][k]['mean']:.4f}  difference {rec['summary'][k]['mean'] - old['summary'][k]['mean']:+.4f}")
print(f"    loss_first stored {old['loss_first']:.6f} again {rec['loss_first']:.6f}; loss_last stored {old['loss_last']:.6f} again {rec['loss_last']:.6f}")

"""The beds at 2 mm nasal of eight eyes, measured with the judge's code (m1): mean and SD."""
import sys, json, time
from pathlib import Path
import numpy as np
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
import calib as C
import assemble as A
from plan import eye_plan

W = C.W
seeds = [int(s) for s in sys.argv[1].split(",")]
params = {}
for item in sys.argv[2:]:
    k, v = item.split("=", 1)
    node = params
    keys = k.split(".")
    for kk in keys[:-1]:
        node = node.setdefault(kk, {})
    node[keys[-1]] = eval(v)
rows_all = {}
t0 = time.time()
for seed in seeds:
    prefix = W / "nets" / f"calib_{seed}"
    A.make(seed, (2.0, 0.0), 1.6, 0.4, prefix=prefix, params=params)
    rows, out = C.measure(prefix)
    rows_all[seed] = rows
    C.show(rows, eye_plan(seed)["traits"], f"seed {seed}")
print()
summary = {}
for b in (1, 2, 3):
    def col(f):
        return np.array([f(rows_all[s][b]) for s in seeds])
    L = col(lambda r: r["L"]); la = col(lambda r: r["loops"].get("mean_um2", np.nan)); lm = col(lambda r: r["loops"].get("median_um2", np.nan))
    cl = col(lambda r: r["closed"]); lu = col(lambda r: r["lumen"]["mean"]); ls = col(lambda r: r["lumen"]["sd"]); st = col(lambda r: r["strand_mean_um"]); to = col(lambda r: r["tortuosity"])
    wide = col(lambda r: (r["art"] + r["ven"]) / max(r["L_all"], 1e-9))
    summary[b] = dict(L=[L.mean(), L.std(ddof=1)], loop_wall=[np.nanmean(la), np.nanstd(la, ddof=1)], loop_median=float(np.nanmean(lm)), closed=float(cl.mean()), lumen=[lu.mean(), ls.mean()], strand=float(st.mean()), tortuosity=float(to.mean()), wide_share=float(wide.mean()))
    print(f"bed {b}: L {L.mean():.1f} +- {L.std(ddof=1):.1f} [target {C.TARGET_L[b]}] | loop wall to wall {np.nanmean(la):.0f} +- {np.nanstd(la, ddof=1):.0f} [target {C.TARGET_A[b]}] median {np.nanmean(lm):.0f} | closed {cl.mean():.2f} | lumen {lu.mean():.2f} (sd {ls.mean():.2f}) | strand {st.mean():.0f} um | tortuosity {to.mean():.3f} | labelled arteriole or venule {100*wide.mean():.1f} % of length")
print(f"{time.time() - t0:.0f} s")
(W / "calib8_last.json").write_text(json.dumps({"params": params, "summary": summary}, default=float, indent=1))

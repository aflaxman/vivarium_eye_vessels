import sys, json, numpy as np
import assemble as A, measure as M
from beds import ROLE_NAMES
def run(seed, params, label):
    res = A.make(seed, (0.0, 0.0), 3.0, 0.6, params=params); t = M.tables_of(res)
    r = np.hypot(t["mx"], t["my"]); cap = (t["kind"] == 3) & (r < 1.4) & np.isfinite(t["flow"]); w = t["length"][cap]; v = t["rbc"][cap]; q = 1e6 * np.abs(t["flow"][cap])
    nt = (t["role"] != 0) & (r < 1.4) & np.isfinite(t["flow"])
    feed = sum(u["flow"] for u in res["out"]["units"] if u["vtype"] == 1 and np.hypot(u["x"], u["y"]) < 1.4)
    up = np.array([u["arterial_pressure_mmhg"] for u in res["meta"]["units"] if u["vessel"] == 1 and u["arterial_pressure_mmhg"] is not None]); up = up[np.isfinite(up)]
    byb = {b: round(float(np.average(t["rbc"][cap & (t["bed"] == b)], weights=t["length"][cap & (t["bed"] == b)])), 2) for b in (1, 2, 3)}
    lens = {k: round(float(t["length"][nt & (t["kind"] == k)].sum() / (np.pi * 1.4**2)), 1) for k in (1, 2, 3)}
    print(label, seed, "| cap speed mean %.2f cv %.2f med %.2f <0.1: %.3f <0.05: %.3f | flow pL/s mean %.1f med %.1f | lumen %.2f sd %.2f | by bed %s deep/(s+i) %.2f | L by kind %s | path %.2f mm | dP mmHg p5 %.0f p50 %.0f p95 %.0f"
          % (np.average(v, weights=w), np.sqrt(np.average((v - np.average(v, weights=w))**2, weights=w)) / np.average(v, weights=w), np.median(v), np.average(v < 0.1, weights=w), np.average(v < 0.05, weights=w),
             np.average(q, weights=w), np.median(q), np.average(t["d_um"][cap], weights=w), np.sqrt(np.average((t["d_um"][cap] - np.average(t["d_um"][cap], weights=w))**2, weights=w)), byb,
             byb[3] / float(np.average(t["rbc"][cap & np.isin(t["bed"], (1, 2))], weights=t["length"][cap & np.isin(t["bed"], (1, 2))])), lens,
             (np.abs(t["flow"][nt]) * t["length"][nt]).sum() / feed, *np.percentile(up, [5, 50, 95])), flush=True)
    return res
if __name__ == "__main__":
    for spec in sys.argv[1:]:
        params = json.loads(spec)
        for seed in (2001, 57):
            run(seed, params, spec)

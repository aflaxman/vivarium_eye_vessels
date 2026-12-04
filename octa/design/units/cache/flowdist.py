import sys, json, numpy as np
import assemble as A, measure as M
params = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
for seed in (2001,):
    res = A.make(seed, (0.0, 0.0), 3.0, 0.6, params=params); t = M.tables_of(res)
    r = np.hypot(t["mx"], t["my"]); nt = (t["role"] != 0) & (r < 1.4) & np.isfinite(t["flow"])
    q = 1e6 * np.abs(t["flow"][nt]); L = t["length"][nt]; role = t["role"][nt]
    edges = [0, 1, 2, 6, 12, 20, 40, 61, 100, 150, 300, 1e9]
    print("flow band pL/s | share of length | share of flow x length | mean lumen")
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (q >= lo) & (q < hi)
        print(f"{lo:6g}-{hi:6g}  {L[m].sum() / L.sum():.3f}  {(q[m] * L[m]).sum() / (q * L).sum():.3f}  {np.average(t['d_um'][nt][m], weights=L[m]) if m.any() else 0:.2f}")
    print("mean flow all non-drawn", np.average(q, weights=L).round(1), "total length per mm2", (L.sum() / (np.pi * 1.4**2)).round(1))
    mesh = np.isin(role, (3, 4, 8, 10))
    print("of which vessels laid as mesh (capillary, ring, bridge, border): length share", (L[mesh].sum() / L.sum()).round(3), "mean flow", np.average(q[mesh], weights=L[mesh]).round(1))

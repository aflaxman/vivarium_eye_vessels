import sys, json, numpy as np
import assemble as A, measure as M
runs = dict(
    A=dict(points=dict(svp=300.0, icp=250.0, dcp=200.0), extra_links=dict(svp=0.9, icp=0.3, dcp=0.15)),
    B=dict(points=dict(svp=340.0, icp=230.0, dcp=180.0), extra_links=dict(svp=0.7, icp=0.4, dcp=0.3)),
    C=dict(points=dict(svp=380.0, icp=210.0, dcp=160.0), extra_links=dict(svp=0.5, icp=0.5, dcp=0.4)),
    D=dict(points=dict(svp=340.0, icp=250.0, dcp=200.0), extra_links=dict(svp=1.0, icp=0.2, dcp=0.0)),
)
names = sys.argv[1:] or list(runs)
for name in names:
    params = runs[name] if name in runs else json.loads(name)
    rows = []
    for seed in (2001, 57):
        res = A.make(seed, (2.0, 0.0), 1.0, 0.7, params=params); res["t"] = M.tables_of(res); t = res["t"]
        net = M.chan_network(t); ins = M.in_square(t, (2.0, 0.0), 1.0); box = (1.5, -0.5, 2.5, 0.5)
        row = []
        for k in range(4):
            cap = (net == k) & (t["d_um"] < 10)
            faces = M.loops(M.raster(t, net == k, box)); big = faces[faces >= 300]
            lab = M.loops(M.raster(t, t["bed"] == k, box)); labbig = lab[lab >= 300]
            row.append((round(t["length"][ins & cap].sum(), 1), len(big), int(big.mean()) if len(big) else 0, round(big.sum() / 1e6, 2), len(labbig), int(labbig.mean()) if len(labbig) else 0, round(labbig.sum() / 1e6, 2)))
        cap = (t["kind"] == 3) & ins & np.isfinite(t["flow"]); v = t["rbc"][cap]; w = t["length"][cap]
        rows.append((row, round(float(np.average(v, weights=w)), 2), round(float(np.average(v < 0.1, weights=w)), 3)))
    print(name, params)
    for k, nm in enumerate(("nfl", "svp", "icp", "dcp")):
        print("   ", nm, "L(cap<10, by depth)", [r[0][k][0] for r in rows], "| loops>=300um2 by depth: n, mean, enclosed", [r[0][k][1:4] for r in rows], "| by label:", [r[0][k][4:7] for r in rows])
    print("    capillary red-cell speed mean, share<0.1:", [(r[1], r[2]) for r in rows], flush=True)

"""Length per area of each bed in the 1 x 1 mm square 2 mm nasal of the fovea (built with a wide margin)."""
import sys, numpy as np
import assemble as A
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
res = A.make(seed, (2.0, 0.0), 1.0, 0.7)
out, geo, hyd = res["out"], res["geometry"], res["hydraulics"]
net = out["net"]; links = net.links
L = geo["link_length"]; r = hyd["radius"]; role = hyd["role"]; bed = links["bed"]; kind = hyd["kind"]
mx = 0.5 * (net.x[links["a"]] + net.x[links["b"]]); my = 0.5 * (net.y[links["a"]] + net.y[links["b"]])
ins = (np.abs(mx - 2.0) < 0.5) & (np.abs(my) < 0.5) & (hyd["active"] | (role == 0))
q = np.abs(hyd["flow"]); rbc = A.red_cell_speed(hyd["flow"], r)
print("eye density", out["eye"]["density"], out["eye"]["density_bed"], "lumen", out["eye"]["lumen_um"])
for b in range(5):
    m = ins & (bed == b)
    small = m & (2e3 * r < 10.0)
    print("bed", b, "all", L[m].sum().round(2), "tree", L[m & (role == 0)].sum().round(2), "non-tree", L[m & (role != 0)].sum().round(2), "under 10 um", L[small].sum().round(2),
          "capillary kind", L[m & (kind == 3)].sum().round(2), "mean lumen of non-tree", (2e3 * np.average(r[m & (role != 0)], weights=L[m & (role != 0)])).round(2) if (m & (role != 0)).any() else None)
cap = ins & (kind == 3)
print("capillary red-cell speed mean", np.average(rbc[cap], weights=L[cap]).round(2), "flow pL/s", (1e6 * np.average(q[cap], weights=L[cap])).round(1))
up = np.array([v for v in hyd["unit_pressure"].values() if np.isfinite(v)]); print("pressure pct", np.percentile(up, [5, 50, 95]).round(1), "regressed share", hyd["regressed"].sum() / (hyd["in_system"] & (links["role"] != 0)).sum())

import numpy as np, sys
import assemble as A
from beds import ROLE_NAMES
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 2001
cx = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
side = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
res = A.make(seed, (cx, 0.0), side, 0.5)
out, geo, hyd = res["out"], res["geometry"], res["hydraulics"]
net = out["net"]; links = net.links
q = np.abs(hyd["flow"]); L = geo["link_length"]; r = hyd["radius"]; role = hyd["role"]; bed = links["bed"]; kind = hyd["kind"]
mx = 0.5 * (net.x[links["a"]] + net.x[links["b"]]); my = 0.5 * (net.y[links["a"]] + net.y[links["b"]])
half = side / 2; area = side * side
ins = (np.abs(mx - cx) < half) & (np.abs(my) < half) & hyd["active"] | ((np.abs(mx - cx) < half) & (np.abs(my) < half) & (role == 0))
units = [u for u in out["units"] if abs(u["x"] - cx) < half and abs(u["y"]) < half and u["vtype"] == 1]
Q = sum(u["flow"] for u in units)
print("eye flow ul/min", round(out["eye"]["blood_flow_ul_min"], 1), "lumen", round(out["eye"]["lumen_um"], 2), "feeding units", len(units), "Q per mm2", Q / area, "= ul/min/mm2", Q / area * 60)
nt = (role != 0) & ins & np.isfinite(q)
print("non-tree vessels: length/mm2", (L[nt].sum() / area).round(1), "flow-weighted path mm", ((q[nt] * L[nt]).sum() / Q).round(3), "transit s", ((np.pi * r[nt] ** 2 * L[nt]).sum() / Q).round(2))
rbc = A.red_cell_speed(hyd["flow"], r)
for r_ in range(1, 11):
    m = nt & (role == r_)
    if m.any(): print(f"  {ROLE_NAMES[r_]:32s} L/mm2 {L[m].sum() / area:6.2f}  flow pL/s {1e6 * np.average(q[m], weights=L[m]):6.1f}  lumen um {2e3 * np.average(r[m], weights=L[m]):5.2f}  red-cell speed {np.average(rbc[m], weights=L[m]):5.2f}")
for b in range(5):
    m = nt & (bed == b)
    if m.any(): print("bed", b, "L/mm2: all", (L[m].sum() / area).round(2), "kind artery", (L[m & (kind == 1)].sum() / area).round(2), "vein", (L[m & (kind == 2)].sum() / area).round(2), "capillary", (L[m & (kind == 3)].sum() / area).round(2))
cap = nt & (kind == 3)
w = L[cap]; mean = np.average(rbc[cap], weights=w); sd = np.sqrt(np.average((rbc[cap] - mean) ** 2, weights=w))
print("capillaries: red-cell speed mean", mean.round(2), "cv", (sd / mean).round(2), "pct 5 25 50 75 95", np.percentile(rbc[cap], [5, 25, 50, 75, 95]).round(2), "share under 0.1", np.average(rbc[cap] < 0.1, weights=w).round(3), "flow pL/s mean", (1e6 * np.average(q[cap], weights=w)).round(1))
d = 2e3 * r[cap]; print("capillary lumen um: mean", np.average(d, weights=w).round(2), "sd", np.sqrt(np.average((d - np.average(d, weights=w)) ** 2, weights=w)).round(2), "range", d.min().round(1), d.max().round(1))
for b in range(4):
    m = cap & (bed == b)
    if m.any(): print("   bed", b, "capillary red-cell speed mean", np.average(rbc[m], weights=L[m]).round(2), "median", np.median(rbc[m]).round(2))
up = np.array([v for v in hyd["unit_pressure"].values() if np.isfinite(v)])
print("pressure at the base of feeding twigs above the venules, mmHg pct", np.percentile(up, [5, 25, 50, 75, 95]).round(1))
sysl = hyd["in_system"] & (role != 0)
print("regressed", hyd["regressed"].sum(), "blind", (hyd["in_system"] & ~hyd["active"] & ~hyd["regressed"]).sum(), "of", (hyd["in_system"] & (links["role"] != 0)).sum(), "rounds", hyd["rounds"], "seconds", res["meta"]["seconds"])
import look
sheet, _ = look.slabs(res["nodes"], res["segments"], (cx, 0), side, int(round(304 * side / 3)), scale=2 if side <= 3 else 1)
sheet.save(f"cache/try_{seed}_{side:g}mm.png")

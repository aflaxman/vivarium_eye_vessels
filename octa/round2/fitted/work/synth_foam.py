"""A bed of the pattern on a uniform synthetic field, drawn as a tracing and measured with the
code that measures the real tracings. Usage: synth_foam.py PROTO OUT.json key=value ..."""
import json, sys, time
import numpy as np
sys.path.insert(0, sys.argv[1])
import pattern as P
import graphstats as G

args = dict(a.split("=") for a in sys.argv[3:])
p = dict(P.PATTERN)
for k in list(args):
    if k in p and not isinstance(p[k], tuple):
        p[k] = float(args.pop(k))
p["cell_passes"] = int(p["cell_passes"])
cells = float(args.get("cells", 208.0))       # islands per mm2
aspect = float(args.get("aspect", 1.0))
axis_wave = (float(args.get("axis_lo", 0.4)), float(args.get("axis_hi", 1.0)))
warp_um = float(args.get("warp", 5.0))
width_um = float(args.get("width", 15.0))
loss = float(args.get("loss", 0.0))
seeds = [int(v) for v in args.get("seeds", "1,2").split(",")]
png = args.get("png")
side = 2.7
stats_all, true = [], []
t0 = time.time()
for seed in seeds:
    half = side / 2
    box = (-half, -half, half, half)
    axis_noise = P.Noise(seed, 7, axis_wave, components=2)
    def fields(xy):
        ang = 0.5 * np.arctan2(axis_noise(xy[:, 0], xy[:, 1], 1), axis_noise(xy[:, 0], xy[:, 1], 0))
        return dict(n=np.full(len(xy), cells), aspect=np.full(len(xy), aspect), axis=ang, kind=np.zeros(len(xy), int))
    m = P.bed_mesh(seed, 100, box, fields, p, pad=0.3)
    v = m["vertex"]; a, b = m["a"], m["b"]
    nv = len(v)
    alive = P.without_blind_ends(nv, a, b, np.ones(len(a), bool), np.zeros(nv, bool))
    k1, k2 = P.wall_key(m)
    a, b, k1, k2 = a[alive], b[alive], k1[alive], k2[alive]
    v = P.relax(v, a, b, np.ones(nv, bool))
    before, after = P.run_on(v, a, b)
    zero = np.zeros(len(a))
    warp = P.Noise(seed, 100 + P.S_WARP, (0.045, 0.14), components=2)
    geo = P.course_pieces(v[:, 0], v[:, 1], np.zeros(nv), a, b, before, after, np.zeros(len(a), bool), zero, zero, zero, np.ones(nv), warp, 1e-3 * warp_um, 0.010)
    x, y = geo["x"], geo["y"]
    pa, pb = geo["a"], geo["b"]
    inner = 0.9
    mx, my = 0.5 * (x[pa] + x[pb]), 0.5 * (y[pa] + y[pb])
    sel = (np.abs(mx) < inner) & (np.abs(my) < inner)
    length = np.hypot(x[pa] - x[pb], y[pa] - y[pb])
    L = length[sel].sum() / (2 * inner) ** 2
    cells_in = ((np.abs(m["cell_xy"][:, 0]) < inner) & (np.abs(m["cell_xy"][:, 1]) < inner)).sum() / (2 * inner) ** 2
    deg = np.bincount(np.r_[a, b], minlength=nv)
    vin = (np.abs(v[:, 0]) < inner) & (np.abs(v[:, 1]) < inner)
    junctions = ((deg >= 3) & vin).sum() / (2 * inner) ** 2
    true.append(dict(length=float(L), cells=float(cells_in), junctions=float(junctions), strand_um=float(L / max(1.5 * junctions, 1e-9) * 1e3)))
    keep = np.ones(len(pa), bool)
    if loss > 0:  # crude loss: whole walls dropped by a hash of their two cells
        keep = P.hash01(seed, 100 + P.S_LOSS, k1, k2)[geo["link"]] >= loss
    for cx, cy in ((-0.45, -0.45), (0.45, -0.45), (-0.45, 0.45), (0.45, 0.45)):
        mask = P.tracing(x[pa][keep], y[pa][keep], x[pb][keep], y[pb][keep], np.full(int(keep.sum()), width_um), (cx, cy), 0.9)
        st = G.measure_mask(mask, 9.9)
        st["align"] = G.loop_alignment(st, 9.9)
        stats_all.append(st)
    if png and seed == seeds[0]:
        from PIL import Image
        mask = P.tracing(x[pa][keep], y[pa][keep], x[pb][keep], y[pb][keep], np.full(int(keep.sum()), width_um), (0, 0), 0.9)
        Image.fromarray((mask * 255).astype(np.uint8)).resize((637, 637), Image.NEAREST).save(png)
s = G.summary(stats_all)
s["loop_alignment"] = float(np.nanmean([st["align"] for st in stats_all]))
out = dict(args=dict(cells=cells, aspect=aspect, warp=warp_um, width=width_um, loss=loss), true={k: float(np.mean([t[k] for t in true])) for k in true[0]}, traced=s, seconds=time.time() - t0)
json.dump(out, open(sys.argv[2], "w"), indent=1)
t = out["true"]
print(f"true: L {t['length']:.1f} cells {t['cells']:.0f} SF {t['length'] / np.sqrt(max(t['cells'], 1)):.2f} strand {t['strand_um']:.0f} um | traced: skel {s['skeleton_mm_per_mm2']['mean']:.1f} frac {s['vessel_fraction']['mean']:.2f} loops/mm2 {s['loops_per_mm2']['mean']:.0f} area mean {s['loop_area_um2']['mean']:.0f} med {s['loop_area_um2']['median']:.0f} cv {s['loop_area_um2']['cv']:.2f} elong med {s['loop_elongation_400']['median']:.2f} >2 {s['loop_elongation_400']['share_over_2']:.2f} branch med {s['thin_branch_length_um']['median']:.0f} tort med {s['tortuosity_40']['median']:.3f} p90 {s['tortuosity_40']['p90']:.2f} deg4 {s['junction_degree']['share_4_or_more']:.2f} angL {s['angle_largest_deg']['median']:.0f} angS {s['angle_smallest_deg']['median']:.0f} order {s['order_windows']['mean']:.2f} align {s['loop_alignment']:.2f} dens cv {s['density_windows_mm_per_mm2']['cv']:.2f} free {s['free_ends_per_mm2']['mean']:.0f} bg in loops {s['share_of_background_in_loops']['mean']:.2f} ({out['seconds']:.1f} s)")

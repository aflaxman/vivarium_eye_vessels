"""B1 (S6): the capillary-free zone made of empty cells (3.2, step 3), on real kept vessels.

Bed 1 of the rig with the three kinds of places, 3 x 3 mm at the fovea of a grown eye.
Measures the capillary length per area against the distance from the wall of kept arteries and
veins (I1, I2, I3), how much of the bed is cut into parts, and which parts have no feeding or
no draining place (H3). Usage: b1_sleeve.py SEED
"""
import json, pickle, sys, time
import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import speclib as sl
from speclib import P, UM
from tissue import hash01

seed = int(sys.argv[1]); t0 = time.time()
eye = sl.Eye(seed)
half = float(sys.argv[2]) if len(sys.argv) > 2 else 1.5
variant = sys.argv[3] if len(sys.argv) > 3 else "spec"
core = 1.5
box = (-half, half, -half, half)
ves = eye.vessel_samples((-half - 1.2, half + 1.2, -half - 1.2, half + 1.2))
ring = sl.ring_centres(eye)
n_fn, axis, stretch, kind, edge_distance = sl.bed_fields(eye, 1, ves, sleeve_vtypes=(1, 2) if variant == "spec" else (1,))
mesh = sl.plexus_mesh(seed, sl.S_CELL + 10, box, n_fn, axis, stretch, kind, ring)
v, e = mesh["vertex"], mesh["edges"]
alive = np.ones(len(e), bool)
while True:
    deg = np.bincount(e[alive].ravel(), minlength=len(v))
    bad = alive & ((deg[e[:, 0]] == 1) | (deg[e[:, 1]] == 1))
    if not bad.any(): break
    alive &= ~bad
e, border, isring = e[alive], mesh["border"][alive], mesh["ring"][alive]
length = np.hypot(*(v[e[:, 0]] - v[e[:, 1]]).T)
out = dict(seed=seed, free_zone_um=eye.t["free_zone_um"], centres=int(len(mesh["centres"])), strip_centres=int((mesh["kind"] == 3).sum()),
           bed_mm=float(length.sum()), border_mm=float(length[border & ~isring].sum()), border_share=float(length[border & ~isring].sum() / length.sum()))

# the sleeve variable f along kept vessels
kept = ves["kept"]
sheet = eye.bed1_sheet_depth(ves["xy"][kept, 0], ves["xy"][kept, 1])
f = 1.0 - sl.smoothstep((1e3 * (sheet - ves["depth"][kept] - ves["radius"][kept]) - 30.0) / 40.0)
lum = 2e3 * ves["radius"][kept]; w = ves["weight"][kept]; vt = ves["vtype"][kept]
inbox = (np.abs(ves["xy"][kept]) < half).all(axis=1)
classes = ((15, 20), (20, 30), (30, 45), (45, 70), (70, 400))
out["kept_vessels"] = {}
for name, t in (("arteries", 1), ("veins", 2)):
    for lo, hi in classes:
        m = inbox & (vt == t) & (lum >= lo) & (lum < hi)
        if m.any():
            out["kept_vessels"][f"{name} {lo}-{hi} um"] = dict(mm=float(w[m].sum()), f_mean=float(np.average(f[m], weights=w[m])),
                                                               share_f_above_half=float(w[m & (f > 0.5)].sum() / w[m].sum()), share_f_one=float(w[m & (f > 0.999)].sum() / w[m].sum()))

# profiles of capillary length per area against the distance from the wall
def subsample(a, b, step=0.003):
    L = np.hypot(*(b - a).T); cnt = np.maximum(np.ceil(L / step).astype(int), 1)
    seg = np.repeat(np.arange(len(a)), cnt); first = np.cumsum(cnt) - cnt
    t = (np.arange(cnt.sum()) - first[seg] + 0.5) / cnt[seg]
    return a[seg] + (b[seg] - a[seg]) * t[:, None], (L / cnt)[seg], seg
cap_xy, cap_w, cap_seg = subsample(v[e[:, 0]], v[e[:, 1]])
g = np.arange(-half + 0.002, half, 0.004); gx, gy = np.meshgrid(g, g); grid = np.column_stack([gx.ravel(), gy.ravel()]); cell_area = 0.004**2
bins = np.arange(-0.01, 0.1651, 0.005)
def profile(mask_vessel):
    tree = cKDTree(ves["xy"][mask_vessel]); rad = ves["radius"][mask_vessel]
    def wall(q):
        d, i = tree.query(q, distance_upper_bound=0.25)
        ok = np.isfinite(d)
        out_ = np.full(len(q), np.inf); out_[ok] = d[ok] - rad[i[ok]]
        return out_
    far = lambda q: np.hypot(q[:, 0], q[:, 1]) > 0.7
    dc = wall(cap_xy); dg = wall(grid)
    mc = far(cap_xy) & np.isfinite(dc); mg = far(grid) & np.isfinite(dg)
    num = np.histogram(dc[mc], bins=bins, weights=cap_w[mc])[0]; den = np.histogram(dg[mg], bins=bins)[0] * cell_area
    return num / np.maximum(den, 1e-12), den
out["profiles"] = {}
mids = 0.5 * (bins[1:] + bins[:-1])
for name, t, lo, hi, keptflag in [(f"kept arteries {lo}-{hi} um", 1, lo, hi, True) for lo, hi in classes] + [(f"kept veins {lo}-{hi} um", 2, lo, hi, True) for lo, hi in classes] + [("pathway arteries (below the cut)", 1, 0, 400, False), ("pathway veins (below the cut)", 2, 0, 400, False)]:
    mv = (ves["vtype"] == t) & (2e3 * ves["radius"] >= lo) & (2e3 * ves["radius"] < hi) & (ves["kept"] == keptflag) & (np.abs(ves["xy"]) < half + 0.2).all(axis=1)
    if mv.sum() * 0.004 < 0.6:      # less than 0.6 mm of such vessel
        continue
    dens, area = profile(mv)
    plateau = float(np.average(dens[(mids > 0.1) & (mids < 0.16)], weights=area[(mids > 0.1) & (mids < 0.16)]))
    inside20 = (mids > 0) & (mids < 0.02)
    upto90 = (mids > 0) & (mids < 0.09)
    half_at = next((float(1e3 * bins[k]) for k in range(len(mids)) if mids[k] > 0 and dens[k] >= 0.5 * plateau), None)
    peak = int(np.argmax(np.where(mids > 0, dens, 0)))
    out["profiles"][name] = dict(vessel_mm=float(mv.sum() * 0.004), plateau=plateau,
                                 within_20um_over_plateau=float(np.average(dens[inside20], weights=area[inside20]) / plateau),
                                 width_by_missing_length_um=float(1e3 * ((1.0 - dens[upto90] / plateau) * 0.005).sum()),
                                 half_plateau_from_um=half_at, peak_over_plateau=float(dens[peak] / plateau), peak_at_um=float(1e3 * mids[peak]),
                                 density_by_5um_bin_from_minus10=[round(float(x), 1) for x in dens])

# connected parts of the bed and their places
used = np.unique(e); remap = np.full(len(v), -1); remap[used] = np.arange(len(used)); ee = remap[e]; vv = v[used]
ncomp, label = connected_components(sparse.coo_matrix((np.ones(len(ee)), (ee[:, 0], ee[:, 1])), shape=(len(vv), len(vv))), directed=False)
comp_len = np.bincount(label[ee[:, 0]], weights=length, minlength=ncomp)
touches = np.zeros(ncomp, bool); touches[label[(np.abs(vv) > half - 0.3).any(axis=1)]] = True
pitch = 0.25; angle = 0.5 * np.pi * float(hash01(seed, 900, np.int64(17)))
i, j = np.meshgrid(np.arange(-14, 14), np.arange(-14, 14)); i, j = i.ravel(), j.ravel()
rad = 0.2 * pitch * np.sqrt(hash01(seed, 901, i, j, np.int64(1))); ang = 2 * np.pi * hash01(seed, 901, i, j, np.int64(2))
cx, cy = pitch * (i + 0.5), pitch * (j + 0.5)
q = np.column_stack([cx * np.cos(angle) - cy * np.sin(angle) + rad * np.cos(ang), cx * np.sin(angle) + cy * np.cos(angle) + rad * np.sin(ang)])
feeding = (i + j) % 2 == 0
k_place = kind(q)
exists = (np.abs(q) < half).all(axis=1) & (eye.fill_in(1, q[:, 0], q[:, 1]) >= 0.5) & np.isin(k_place, (0, 2)) & (edge_distance(q) > 0)
lattice_in_box = (np.abs(q) < half).all(axis=1) & (edge_distance(q) > 0)
out["places"] = dict(cells_in_box=int(lattice_in_box.sum()), of_them_in_a_sleeve_kind_1_or_3=int((lattice_in_box & np.isin(k_place, (1, 3))).sum()),
                     of_them_kind_2=int((lattice_in_box & (k_place == 2)).sum()), exist=int(exists.sum()))
direct = hash01(seed, 902, i, j) < 0.21
mid = 0.5 * (vv[ee[:, 0]] + vv[ee[:, 1]]); tree = cKDTree(mid)
def to_segments(points, a, b, k=12):
    """Distance from each point to the nearest segment (a, b), looking at the k segments with the nearest middles."""
    _, cand = tree.query(points, k=k)
    best = np.full(len(points), np.inf); which = np.zeros(len(points), np.int64)
    for c in range(k):
        s0, s1 = a[cand[:, c]], b[cand[:, c]]
        d = s1 - s0; t = np.clip(((points - s0) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0.0, 1.0)
        dist_c = np.hypot(*(points - s0 - d * t[:, None]).T)
        better = dist_c < best; best[better] = dist_c[better]; which[better] = cand[better, c]
    return best, which
dist, near = to_segments(q[exists], vv[ee[:, 0]], vv[ee[:, 1]])
found = dist < 0.12
miss_xy = q[exists][~found]
out["places"]["missed_inside_central_3mm_plus_margin"] = int((np.abs(miss_xy) < core + 0.4).all(axis=1).sum()) if len(miss_xy) else 0
out["places"]["missed_kinds"] = [int(x) for x in k_place[exists][~found]]
out["places"]["missed_xy"] = [[round(float(x), 3), round(float(y), 3)] for x, y in miss_xy]
out["places"]["no_capillary_within_0.12_mm"] = int((~found).sum())
out["places"]["distance_to_capillary_um_median_p95_max"] = [float(1e3 * np.median(dist)), float(1e3 * np.percentile(dist, 95)), float(1e3 * dist.max())]
comp_of_place = label[ee[near[found], 0]]
fe = feeding[exists][found] & ~direct[exists][found]; dr = ~feeding[exists][found]
has_f = np.zeros(ncomp, bool); has_f[comp_of_place[fe]] = True
has_d = np.zeros(ncomp, bool); has_d[comp_of_place[dr]] = True
inside = ~touches
in_core = (np.abs(mid) < core).all(axis=1)
core_len = np.bincount(label[ee[:, 0]], weights=length * in_core, minlength=ncomp)
bad_part = inside & ~(has_f & has_d)
out["core"] = dict(bed1_mm_in_central_3mm=float(core_len.sum()), parts_with_capillaries_there=int((core_len > 0).sum()),
                   largest_part_share_there=float(core_len.max() / core_len.sum()),
                   parts_of_at_least_1_mm_there=int((core_len >= 1.0).sum()),
                   removed_mm_there=float(core_len[bad_part].sum()), H3_share_of_bed1_there=float(core_len[bad_part].sum() / core_len.sum()),
                   border_share_there=float((length * in_core * (border & ~isring)).sum() / core_len.sum()),
                   density_bed1_mm_per_mm2_there=float(core_len.sum() / (2 * core) ** 2))
n_f = np.bincount(comp_of_place[fe], minlength=ncomp); n_d = np.bincount(comp_of_place[dr], minlength=ncomp)
touch_core = core_len > 0
out["removed_parts"] = dict(count_touching_central_3mm=int((bad_part & touch_core).sum()), with_feeding_places_only=int((bad_part & touch_core & has_f).sum()),
                            with_draining_places_only=int((bad_part & touch_core & has_d).sum()), with_no_place=int((bad_part & touch_core & ~has_f & ~has_d).sum()),
                            feeding_places_in_them=int(n_f[bad_part & touch_core].sum()), draining_places_in_them=int(n_d[bad_part & touch_core].sum()),
                            feeding_places_of_bed1_in_central_3mm=int((fe & (np.abs(q[exists][found]) < core).all(axis=1)).sum()),
                            largest_removed_mm=float(core_len[bad_part].max()) if bad_part.any() else 0.0)
out["parts"] = dict(count=int(ncomp), wholly_inside_field=int(inside.sum()),
                    inside_sizes_mm_capillary=sorted([round(float(x), 2) for x in comp_len[inside]], reverse=True)[:25],
                    inside_without_feeding_or_draining_place=int((inside & ~(has_f & has_d)).sum()),
                    their_length_mm=float(comp_len[inside & ~(has_f & has_d)].sum()),
                    H3_share_of_bed_length=float(comp_len[inside & ~(has_f & has_d)].sum() / comp_len.sum()),
                    largest_part_share=float(comp_len.max() / comp_len.sum()),
                    parts_touching_border_without_both=int((touches & ~(has_f & has_d)).sum()),
                    their_length_mm_border=float(comp_len[touches & ~(has_f & has_d)].sum()))
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open(f"b1_{seed}_{half}_{variant}.json", "w"), indent=1)
pickle.dump(dict(vertex=v, edges=e, border=border, ring=isring, label=label[remap[e[:, 0]]], comp_ok=(has_f & has_d), touches=touches,
                 ves={k: ves[k] for k in ("xy", "radius", "vtype", "kept")}, places=q[exists], feeding=feeding[exists] & ~direct[exists], draining=~feeding[exists]), open(f"b1_{seed}_{half}_{variant}.pkl", "wb"))
brief = {k: out[k] for k in ("seed", "free_zone_um", "border_share", "places", "core", "removed_parts", "parts", "seconds")}
print(json.dumps(brief, indent=1))
for name, p in out["profiles"].items():
    print(f"{name:34s} mm {p['vessel_mm']:.1f} plateau {p['plateau']:.1f} | within 20 um/plateau {p['within_20um_over_plateau']:.2f} | width by missing {p['width_by_missing_length_um']:.1f} um | half from {p['half_plateau_from_um']} | peak {p['peak_over_plateau']:.2f} x plateau at {p['peak_at_um']:.0f} um")
    print("      ", p["density_by_5um_bin_from_minus10"][:24])

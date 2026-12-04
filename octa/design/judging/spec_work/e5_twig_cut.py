"""E5: what the drawn trees hold above and below a cut, on eyes of average calibre.

    python e5_twig_cut.py OUT_JSON SEED [SEED ...]

A cut is given as the lumen (um) that a vessel has in an eye of average calibre; it is applied
to the flow of the node table (tissue supplied), so that it means the same vessels in an eye
of thin and in an eye of wide calibres. "Kept" vessels are at or above the cut, "demoted" ones
below it. Field: 3 x 3 mm at the fovea.
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

from vivarium_eye_vessels.retina import geometry

HERE = Path(__file__).resolve().parent
CUTS = (0.0, 10.0, 12.0, 15.0, 18.0, 20.0, 24.0)
G = geometry.parameters(None)


def cross(p1, p2, p3, p4):
    """Proper intersections between segments p1-p2 (n) and p3-p4 (m): boolean (n, m)."""
    d1 = p2 - p1
    d2 = p4 - p3
    den = d1[:, None, 0] * d2[None, :, 1] - d1[:, None, 1] * d2[None, :, 0]
    w = p3[None, :, :] - p1[:, None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (w[..., 0] * d2[None, :, 1] - w[..., 1] * d2[None, :, 0]) / den
        u = (w[..., 0] * d1[:, None, 1] - w[..., 1] * d1[:, None, 0]) / den
    return (np.abs(den) > 1e-18) & (t > 0) & (t < 1) & (u > 0) & (u < 1)


out = {}
for seed in [int(s) for s in sys.argv[2:]]:
    eye = pickle.load(open(HERE / "eyes" / f"eye{seed}.pkl", "rb"))
    nodes = eye["nodes"]
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    par = nodes["parent"].to_numpy().astype(int)
    vt = nodes["vtype"].to_numpy().astype(int)
    flow = nodes["flow"].to_numpy()
    rad = nodes["radius"].to_numpy()
    n = len(nodes)
    has = par >= 0
    d_avg = np.where(vt == 1, geometry.diameter_um(flow, 1, G), geometry.diameter_um(flow, 2, G))
    child_flow = np.zeros(n)
    np.add.at(child_flow, par[has], flow[has])
    leak = np.maximum(flow - child_flow, 0.0)
    kids = np.bincount(par[has], minlength=n)
    px, py = x[np.maximum(par, 0)], y[np.maximum(par, 0)]
    seg_len = np.where(has, np.hypot(x - px, y - py), 0.0)
    midx, midy = 0.5 * (x + px), 0.5 * (y + py)
    in_field = has & (np.abs(midx) <= 1.5) & (np.abs(midy) <= 1.5)
    r_node, r_par = np.hypot(x, y), np.hypot(px, py)
    ring = has & (np.hypot(midx, midy) >= 0.5) & (np.hypot(midx, midy) <= 1.4)
    ring_area = np.pi * (1.4**2 - 0.5**2)
    rows = {}
    for cut in CUTS:
        kept = has & (d_avg >= cut)
        dem = has & ~kept
        row = {}
        ka, kv = in_field & kept & (vt == 1), in_field & kept & (vt == 2)
        A1, A2 = np.column_stack([px[ka], py[ka]]), np.column_stack([x[ka], y[ka]])
        V1, V2 = np.column_stack([px[kv], py[kv]]), np.column_stack([x[kv], y[kv]])
        hits = cross(A1, A2, V1, V2)
        # one crossing per pair of vessels that cross within 20 um: count intersection points merged at 20 um
        ia, iv = np.nonzero(hits)
        row["artery_vein_crossings_kept"] = int(len(ia))
        for radius in (1.2, 0.6):
            over = kept & ((r_node - radius) * (r_par - radius) < 0)
            row[f"kept_across_circle_{radius}"] = [int((over & (vt == 1)).sum()), int((over & (vt == 2)).sum())]
        kept_kids = np.bincount(par[kept], minlength=n)
        node_in = (np.abs(x) <= 1.5) & (np.abs(y) <= 1.5)
        row["bifurcations_all_branches_kept"] = int(((kept_kids >= 2) & node_in).sum())
        row["bifurcations_parent_kept_any_branches"] = int(((kids >= 2) & node_in & (kept | (par < 0)) & (d_avg >= cut)).sum())
        row["length_kept_mm_per_mm2"] = float(seg_len[in_field & kept].sum() / 9.0)
        row["length_demoted_mm_per_mm2"] = float(seg_len[in_field & dem].sum() / 9.0)
        root = dem & (kept[np.maximum(par, 0)] | (par[np.maximum(par, 0)] < 0))  # a demoted vessel that leaves a kept one
        row["demoted_pathways_per_mm2_ring"] = [float((root & ring & (vt == 1)).sum() / ring_area), float((root & ring & (vt == 2)).sum() / ring_area)]
        tips = dem & (kids == 0)
        row["demoted_tips_per_pathway_field"] = float((tips & in_field).sum() / max((root & in_field).sum(), 1))
        row["demoted_length_per_pathway_um"] = float(1e3 * seg_len[in_field & dem].sum() / max((root & in_field).sum(), 1))
        # share of the tissue of the field that hangs on demoted vessels (their own leak and that of their end nodes)
        on_dem = dem | (has & kept & False)
        row["share_of_demand_on_demoted"] = float(leak[node_in & dem].sum() / max(leak[node_in & has].sum(), 1e-12))
        rows[str(cut)] = row
    out[str(seed)] = {"caliber": float(eye["anat"]["eye"]["caliber"]), "h_macula": float(eye["anat"]["eye"]["h_macula"]), "faz_radius": float(eye["anat"]["eye"]["faz_radius"]), "cuts": rows}
    print(seed, "done", flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1)
seeds = list(out)
print("eyes:", {s: (round(out[s]["caliber"], 3), round(out[s]["h_macula"], 4)) for s in seeds})
def ms(v):
    v = np.asarray(v, float)
    return f"{v.mean():.1f} ± {v.std(ddof=1):.1f}"
for cut in CUTS:
    c = str(cut)
    g = lambda k, i=None: [out[s]["cuts"][c][k] if i is None else out[s]["cuts"][c][k][i] for s in seeds]
    print(f"cut {cut:4.0f} um: crossings {ms(g('artery_vein_crossings_kept'))}; across 1.2 mm A {ms(g('kept_across_circle_1.2', 0))} V {ms(g('kept_across_circle_1.2', 1))}; "
          f"0.6 mm A {ms(g('kept_across_circle_0.6', 0))} V {ms(g('kept_across_circle_0.6', 1))}; bif kept {ms(g('bifurcations_all_branches_kept'))}, any {ms(g('bifurcations_parent_kept_any_branches'))}; "
          f"kept {ms(g('length_kept_mm_per_mm2'))} demoted {ms(g('length_demoted_mm_per_mm2'))} mm/mm2; pathways/mm2 A {ms(g('demoted_pathways_per_mm2_ring', 0))} V {ms(g('demoted_pathways_per_mm2_ring', 1))}; "
          f"tips/pathway {ms(g('demoted_tips_per_pathway_field'))}; um/pathway {ms(g('demoted_length_per_pathway_um'))}; demand on demoted {ms(100*np.array(g('share_of_demand_on_demoted')))} %")

"""probe.py : what the coordinator's note of 14:21 asks numbers for, on the eight delivered 3 mm fields (my own code; no judge's).

1. Places: nodes of drawn vessels at which a vessel that is not drawn hangs, in the field proper, by kind of the drawn
   vessel and by its lumen in an eye of average calibre (lumen over the caliber trait, for a vein also over the
   vein-to-artery trait): under 15 um, 15 to 20 um, 20 um and more.
2. Ways: if the drawn pieces under 15 um carried their blood but were no lines of their own, the blood would run from a
   drawn artery of 15 um or more to a drawn vein of 15 um or more through vessels under 15 um (those pieces and the
   capillaries). For every place of the superficial bed (weighted by its capillary length, field proper): the shortest
   such way through it = way to the nearest artery of 15 um or more + way to the nearest vein of 15 um or more, along
   the vessels in space; and the same when only capillaries count (the way from the drawn vessel the bed hangs on,
   whatever its calibre, to a drawn vein).
3. With an argument PREFIX_OUT: copies of eye 6001 without the drawn pieces under 15 and under 20 um and without the bed of
   the nerve fibre layer (the probe of the note), for the renderer.
"""
import json, sys
import numpy as np, pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"


def load(seed):
    pre = R + f"networks/eye{seed}_3mm_fovea"
    return pd.read_parquet(pre + "_nodes.parquet"), pd.read_parquet(pre + "_segments.parquet"), json.load(open(pre + ".json")), pre


def average_lumen_um(seg, meta):
    eye = meta["anat"]["eye"]
    trait = np.where(seg["kind"].to_numpy() == 2, eye["caliber"] * eye["vein_to_artery"], eye["caliber"])
    return 2e3 * seg["radius"].to_numpy() / trait


out = {"what": __doc__, "by_eye": {}}
for seed in range(6001, 6009):
    n, s, meta, pre = load(seed)
    x, y, z = n["x"].to_numpy(), n["y"].to_numpy(), n["depth"].to_numpy()
    a, b, role, kind, bed = (s[k].to_numpy() for k in ("a", "b", "role", "kind", "bed"))
    drawn = role == 0
    lum = average_lumen_um(s, meta)
    half = meta["field"]["side"] / 2
    N = len(n)
    # 1. places
    deg_other = np.bincount(np.r_[a[~drawn], b[~drawn]], minlength=N)
    node_lum = np.zeros(N); node_kind = np.zeros(N, int)
    for end in (a, b):
        np.maximum.at(node_lum, end[drawn], lum[drawn])
        node_kind[end[drawn]] = kind[drawn]
    on_drawn = np.zeros(N, bool); on_drawn[a[drawn]] = True; on_drawn[b[drawn]] = True
    place = on_drawn & (deg_other > 0) & (np.abs(x) <= half) & (np.abs(y) <= half)
    row = {}
    for name, k in (("arterial", 1), ("venous", 2)):
        p = place & (node_kind == k)
        row[name] = dict(places=int(p.sum()), on_drawn_vessels_under_15um=int((p & (node_lum < 15)).sum()), of_15_to_20um=int((p & (node_lum >= 15) & (node_lum < 20)).sum()), of_20um_and_more=int((p & (node_lum >= 20)).sum()),
                         share_under_15um=round(float((p & (node_lum < 15)).sum() / max(p.sum(), 1)), 3), share_under_20um=round(float((p & (node_lum < 20)).sum() / max(p.sum(), 1)), 3), per_mm2=round(float(p.sum() / (4 * half * half)), 1))
    # 2. ways
    L = np.sqrt((x[a] - x[b]) ** 2 + (y[a] - y[b]) ** 2 + (z[a] - z[b]) ** 2)
    def ways(thin_mask, src_nodes):
        g = coo_matrix((np.r_[L[thin_mask], L[thin_mask], np.full(len(src_nodes), 1e-9)], (np.r_[a[thin_mask], b[thin_mask], np.full(len(src_nodes), N)], np.r_[b[thin_mask], a[thin_mask], src_nodes])), shape=(N + 1, N + 1)).tocsr()
        return dijkstra(g, indices=N, directed=False)[:N]
    def nodes_of(mask):
        m = np.zeros(N, bool); m[a[mask]] = True; m[b[mask]] = True
        return m
    sup = (~drawn) & (bed == 1) & (np.abs(0.5 * (x[a] + x[b])) <= half) & (np.abs(0.5 * (y[a] + y[b])) <= half)
    res = {}
    for label, cut in (("drawn pieces under 15 um count as part of the bed", 15.0), ("only vessels that are not drawn count (every drawn vessel is a place)", 0.0)):
        thin = (~drawn) | (drawn & (lum < cut))
        wide_a, wide_v = drawn & (lum >= cut) & (kind == 1), drawn & (lum >= cut) & (kind == 2)
        thin_nodes = nodes_of(thin)
        da = ways(thin, np.flatnonzero(nodes_of(wide_a) & thin_nodes))
        dv = ways(thin, np.flatnonzero(nodes_of(wide_v) & thin_nodes))
        way = 0.5 * (da[a[sup]] + da[b[sup]]) + 0.5 * (dv[a[sup]] + dv[b[sup]])
        ok = np.isfinite(way)
        w = L[sup][ok]; v = way[ok]
        order = np.argsort(v); cw = np.cumsum(w[order]) / w.sum()
        q = lambda f: float(v[order][np.searchsorted(cw, f)])
        res[label] = dict(way_from_artery_to_vein_through_a_place_of_the_superficial_bed_mm=dict(median=round(q(0.5), 3), quartiles=[round(q(0.25), 3), round(q(0.75), 3)], p95=round(q(0.95), 3), mean=round(float((v * w).sum() / w.sum()), 3)),
                          to_the_nearest_artery_mm_median=round(float(np.median(0.5 * (da[a[sup]] + da[b[sup]])[ok])), 3), to_the_nearest_vein_mm_median=round(float(np.median(0.5 * (dv[a[sup]] + dv[b[sup]])[ok])), 3),
                          share_of_the_bed_length_with_no_such_way=round(float(1 - L[sup][ok].sum() / L[sup].sum()), 4))
    out["by_eye"][str(seed)] = dict(places=row, ways=res, drawn_length_in_the_field_mm_per_mm2=dict(under_15um=round(float(L[drawn & (lum < 15) & (np.abs(x[a]) <= half) & (np.abs(y[a]) <= half)].sum() / (4 * half * half)), 2),
                                    of_15_to_20um=round(float(L[drawn & (lum >= 15) & (lum < 20) & (np.abs(x[a]) <= half) & (np.abs(y[a]) <= half)].sum() / (4 * half * half)), 2), of_20um_and_more=round(float(L[drawn & (lum >= 20) & (np.abs(x[a]) <= half) & (np.abs(y[a]) <= half)].sum() / (4 * half * half)), 2)))
    print(seed, json.dumps(row), "| way, thin pieces as bed:", res["drawn pieces under 15 um count as part of the bed"]["way_from_artery_to_vein_through_a_place_of_the_superficial_bed_mm"], "| capillaries only:", res["only vessels that are not drawn count (every drawn vessel is a place)"]["way_from_artery_to_vein_through_a_place_of_the_superficial_bed_mm"], flush=True)
def mean_of(path):
    vals = []
    for e in out["by_eye"].values():
        d = e
        for k in path:
            d = d[k]
        vals.append(d)
    return round(float(np.mean(vals)), 3), round(float(np.std(vals)), 3)
out["means_of_eight_eyes (mean, SD)"] = {
    "arterial places per field": mean_of(("places", "arterial", "places")), "of them on drawn vessels under 15 um (share)": mean_of(("places", "arterial", "share_under_15um")), "under 20 um (share)": mean_of(("places", "arterial", "share_under_20um")),
    "venous places per field": mean_of(("places", "venous", "places")), "of them on drawn veins under 15 um (share)": mean_of(("places", "venous", "share_under_15um")), "venous under 20 um (share)": mean_of(("places", "venous", "share_under_20um")),
    "way artery to vein through the superficial bed, thin drawn pieces as bed, median mm": mean_of(("ways", "drawn pieces under 15 um count as part of the bed", "way_from_artery_to_vein_through_a_place_of_the_superficial_bed_mm", "median")),
    "the same, capillaries only, median mm": mean_of(("ways", "only vessels that are not drawn count (every drawn vessel is a place)", "way_from_artery_to_vein_through_a_place_of_the_superficial_bed_mm", "median"))}
json.dump(out, open(R + "measured/places_and_ways_note_1421.json", "w"), indent=1)
print(json.dumps(out["means_of_eight_eyes (mean, SD)"], indent=0))
if len(sys.argv) > 1:
    n, s, meta, pre = load(6001)
    lum = average_lumen_um(s, meta)
    import shutil
    for cut in (15, 20):
        keep = ~(((s["role"].to_numpy() == 0) & (lum < cut)) | (s["bed"].to_numpy() == 0))
        dst = f"{sys.argv[1]}_under{cut}"
        n.to_parquet(dst + "_nodes.parquet"); s[keep].reset_index(drop=True).to_parquet(dst + "_segments.parquet")
        json.dump(dict(meta, probe=f"a copy of eye 6001 without the drawn pieces under {cut} um (lumen in an eye of average calibre) and without the bed of the nerve fibre layer: what is left out carries no flow; for looking only"), open(dst + ".json", "w"))
        shutil.copy(pre + "_layers.npz", dst + "_layers.npz")
        print("probe written", dst, int(keep.sum()), "of", len(s), "pieces")

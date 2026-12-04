"""Tables of the holes over the eyes measured (rec/holes/e*.json and .npz). Each number by itself: mean (least to most) over eyes.
    python jb_holesum.py [OUT.json] [--eyes 7113,6803,...]"""
import glob, json, sys
from collections import Counter
from pathlib import Path
import numpy as np

J = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
only = None
if "--eyes" in args:
    k = args.index("--eyes")
    only = {int(v) for v in args[k + 1].split(",")}
    del args[k : k + 2]
recs = {}
for path in sorted(glob.glob(str(J / "rec" / "holes" / "e*.json"))):
    r = json.load(open(path))
    if only is None or r["eye"] in only:
        recs[r["eye"]] = r
eyes = sorted(recs)
STATES = ("D", "A", "F")
VIEWS = ("bed1", "slab10", "slab", "slab15", "all")
REGIONS = ("whole image (6 x 6 mm)", "centre (1 mm circle)", "ring 0.5 to 1.5 mm", "inner ring inferior", "inner ring superior", "inner ring nasal", "inner ring temporal", "outer ring inferior", "outer ring superior", "outer ring nasal", "outer ring temporal")


def mm(values, digits=1):
    v = np.asarray(list(values), float)
    return "-" if len(v) == 0 else f"{v.mean():.{digits}f} ({v.min():.{digits}f} to {v.max():.{digits}f})"


out = {"eyes": eyes, "fresh": [e for e in eyes if e >= 7000], "judged_before": [e for e in eyes if e < 7000]}
lines = [f"eyes ({len(eyes)}): {eyes}"]
# share of each bed in the views
share = {}
for bed in ("bed 0", "bed 1", "bed 2", "bed 3", "between beds"):
    share[bed] = {k: mm((recs[e]["length_mm_in_the_6mm_field"]["A"][bed][k] for e in eyes), 3) for k in ("share_above_10um_over_it", "share_above_the_boundary", "share_above_15um_under_it")}
    share[bed]["mm_A"] = mm(recs[e]["length_mm_in_the_6mm_field"]["A"][bed]["mm"] for e in eyes)
    share[bed]["mm_F"] = mm(recs[e]["length_mm_in_the_6mm_field"]["F"][bed]["mm"] for e in eyes)
    share[bed]["mm_D"] = mm(recs[e]["length_mm_in_the_6mm_field"]["D"][bed]["mm"] for e in eyes)
out["what_each_view_holds (share of a bed's length in slab10, slab, slab15; mm in the 6 mm field by state)"] = share
lines.append("VIEWS hold: " + "; ".join(f"{b}: slab10 {v['share_above_10um_over_it']}, slab {v['share_above_the_boundary']}, slab15 {v['share_above_15um_under_it']}; mm A {v['mm_A']} F {v['mm_F']} D {v['mm_D']}" for b, v in share.items()))
tab = {}
for view in VIEWS:
    for st in STATES:
        rows = [recs[e]["views"][view][st] for e in eyes]
        t = {}
        circ = [r["three_largest_circles (um across, x, y, where)"] for r in rows]
        t["largest_circle_um"] = mm(c[0][0] for c in circ)
        t["mean_of_the_three_largest_circles_um"] = mm(np.mean([x[0] for x in c]) for c in circ)
        t["where_the_largest_lies"] = dict(Counter(c[0][3] for c in circ))
        if "deficits" in rows[0]:
            d = [r["deficits"] for r in rows]
            t["share_beyond_30um_pct"] = {rg: mm((x[rg]["share_beyond_30um_%"] for x in d), 2) for rg in REGIONS}
            t["deficits_per_mm2"] = {rg: mm((x[rg]["deficits_per_mm2"] for x in d), 1) for rg in REGIONS}
            t["mean_of_the_ten_largest_um2"] = {rg: mm((x[rg]["mean_of_the_ten_largest_um2"] for x in d), 0) for rg in REGIONS}
            big = [r["deficits_above_28000um2_outside_the_centre (um2, x, y, where)"] for r in rows]
            t["deficits_above_28000um2_outside_the_centre_per_eye"] = mm((len(b) for b in big), 1)
            t["their_places"] = dict(Counter(b_[3] for b in big for b_ in b))
            t["the_largest_of_them_um2"] = max([b_[0] for b in big for b_ in b], default=0)
        for mask in ("graph", "picture"):
            it = [r[mask] for r in rows]
            w1 = [x["within_1mm_of_the_fovea"] for x in it]
            f6 = [x["in_the_6mm_field"] for x in it]
            w75 = [x["within_0.75mm"] for x in it]
            places = [p for x in f6 for p in x["above_0.03mm2 (mm2, x, y, where, minor axis um)"]]
            t[mask] = dict(within_1mm=dict(spaces=mm((x["spaces"] for x in w1), 0), mean_area_um2=mm((x["mean_area_um2"] for x in w1), 0), mean_minor_axis_um=mm((x["mean_minor_axis_um"] for x in w1), 1),
                                           largest_mm2=mm((x["largest_mm2"] for x in w1), 4), above_003=mm((x["above_0.03mm2"] for x in w1), 2), eyes_with_one_above_003=sum(1 for x in w1 if x["above_0.03mm2"] > 0),
                                           eyes_with_three_or_more=sum(1 for x in w1 if x["above_0.03mm2"] >= 3)),
                           field=dict(above_003=mm((x["above_0.03mm2"] for x in f6), 1), above_005=mm((x["above_0.05mm2"] for x in f6), 1), largest_mm2=mm((x["largest_mm2"] for x in f6), 4), where_above_003=dict(Counter(p[3] for p in places))),
                           within_075=dict(ten_largest_mm2=mm((x["mean_of_the_ten_largest_mm2"] for x in w75), 4), twenty_largest_mm2=mm((x["mean_of_the_twenty_largest_mm2"] for x in w75), 4)),
                           by_distance={ring: [round(float(np.mean([x["by_distance_from_the_margin (spaces, mean area um2, mean width um)"][ring][1] for x in it if ring in x["by_distance_from_the_margin (spaces, mean area um2, mean width um)"]])), 0),
                                               round(float(np.mean([x["by_distance_from_the_margin (spaces, mean area um2, mean width um)"][ring][2] for x in it if ring in x["by_distance_from_the_margin (spaces, mean area um2, mean width um)"]])), 1)]
                                        for ring in ("0-100um", "100-200um", "200-300um", "300-400um", "400-500um", "600-700um", "800-900um") if any(ring in x["by_distance_from_the_margin (spaces, mean area um2, mean width um)"] for x in it)})
        tab[f"{view}|{st}"] = t
out["tables"] = tab
# ---- a large circle that only one order has: the largest circles of A at which F has less than half, and the reverse
cross = {}
for view in ("bed1", "slab", "all"):
    for st, other in (("A", "F"), ("F", "A"), ("A", "D"), ("D", "A")):
        rows = [(e, c) for e in eyes for c in recs[e]["largest_circles_and_the_same_place_in_the_other_states"][f"{view}|{st}"]]
        lone = [(e, c["um"], c["x"], c["y"], c["where"], c["the_same_place_in"][other]) for e, c in rows if c["the_same_place_in"][other] < 0.5 * c["um"]]
        first = [(e, c) for e in eyes for c in recs[e]["largest_circles_and_the_same_place_in_the_other_states"][f"{view}|{st}"][:1]]
        cross[f"{view}: of the three largest circles of {st} per eye, those where {other} has less than half"] = dict(
            circles=len(lone), eyes=len({x[0] for x in lone}), of_circles=len(rows), where=dict(Counter(x[4] for x in lone)), um=mm(x[1] for x in lone),
            eyes_whose_largest_is_such=sum(1 for e, c in first if c["the_same_place_in"][other] < 0.5 * c["um"]), examples=sorted(lone, key=lambda x: -x[1])[:6])
out["holes_that_only_one_state_has"] = cross
# ---- the rule of Krawitz: a space whose area and width are 2 SD above the mean of its annulus (100 um rings from the margin of the zone)
krawitz = {}
for view in ("bed1", "slab", "slab15"):
    for mask in ("graph", "picture"):
        data = {st: {e: {c: np.load(J / "rec" / "holes" / f"e{e}.npz")[f"{view}|{st}|{mask}|{c}"] for c in ("area", "minor", "dist")} for e in eyes} for st in STATES}
        for ref in ("self", "D"):
            for st in STATES:
                src = st if ref == "self" else "D"
                pooled = {c: np.concatenate([data[src][e][c] for e in eyes]) for c in ("area", "minor", "dist")}
                ring = np.minimum((pooled["dist"] / 0.1).astype(int), 9)
                thr_a = np.array([pooled["area"][ring == k].mean() + 2 * pooled["area"][ring == k].std() if (ring == k).sum() > 3 else np.inf for k in range(10)])
                thr_w = np.array([pooled["minor"][ring == k].mean() + 2 * pooled["minor"][ring == k].std() if (ring == k).sum() > 3 else np.inf for k in range(10)])
                res300, res1000, n300, n1000 = [], [], [], []
                for e in eyes:
                    d = data[st][e]
                    k = np.minimum((d["dist"] / 0.1).astype(int), 9)
                    flag = (d["area"] >= thr_a[k]) & (d["minor"] >= thr_w[k])
                    for lim, res, cnt in ((0.3, res300, n300), (1.0, res1000, n1000)):
                        m = d["dist"] < lim
                        res.append(100 * d["area"][m & flag].sum() / max(d["area"][m].sum(), 1e-12))
                        cnt.append(int((m & flag).sum()))
                krawitz[f"{view}|{mask}|{st}|limits of {'its own eyes' if ref == 'self' else 'the delivered pattern'}"] = dict(
                    within_300um_pct_median=round(float(np.median(res300)), 2), within_300um_pct=mm(res300, 2), within_1000um_pct_median=round(float(np.median(res1000)), 2), within_1000um_pct=mm(res1000, 2),
                    spaces_flagged_within_1000um_per_eye=mm(n1000, 1))
out["rule_of_two_standard_deviations (share of the area of the spaces that lies in flagged spaces)"] = krawitz
Path(args[0] if args else J / "rec" / "holes_summary.json").write_text(json.dumps(out, indent=1) + "\n")
print("\n".join(lines))
for view in VIEWS:
    for st in STATES:
        t = tab[f"{view}|{st}"]
        s = f"{view} {st}: largest circle {t['largest_circle_um']} um, lies {t['where_the_largest_lies']}"
        if "share_beyond_30um_pct" in t:
            s += f" | beyond 30 um: whole {t['share_beyond_30um_pct']['whole image (6 x 6 mm)']}, ring {t['share_beyond_30um_pct']['ring 0.5 to 1.5 mm']} | ten largest whole {t['mean_of_the_ten_largest_um2']['whole image (6 x 6 mm)']} | >28000 outside centre per eye {t['deficits_above_28000um2_outside_the_centre_per_eye']} {t['their_places']}"
        p = t["picture"]
        s += f" | PICTURE MASK within 1 mm: spaces {p['within_1mm']['spaces']}, area {p['within_1mm']['mean_area_um2']}, largest {p['within_1mm']['largest_mm2']}, >0.03: {p['within_1mm']['above_003']} (eyes with one {p['within_1mm']['eyes_with_one_above_003']}, with three {p['within_1mm']['eyes_with_three_or_more']}); field >0.03: {p['field']['above_003']} {p['field']['where_above_003']}"
        print(s)
for k, v in cross.items():
    print(k, "|", {kk: vv for kk, vv in v.items() if kk != "examples"}, "| e.g.", v["examples"][:3])

"""last_exp_read.py : the three short experiments of work/last_exp.sh beside the delivered state (judge's records; the tracing code measure/ringdir.py) -> measured/last_experiments.json"""
import json, os, sys
import numpy as np
R = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined/"
sys.path.insert(0, R + "measure")
import ringdir as RD
J = lambda p: json.load(open(p)) if os.path.exists(p) else None
out = {"what": __doc__}
def third(d):
    c = d["crossings_of_vessels_with_different_labels"]
    return {k: c[k]["lumens_overlap_in_depth (round 2's rule)"] for k in ("superficial x intermediate", "intermediate x deep")}
def zone(d):
    z = d["zone"]["zones_by_bed"]
    return {b: round(z[b]["largest_inscribed_circle_um"]) for b in ("intermediate", "deep")}
def bands(d):
    b = d["zone"]["superficial_capillaries_cos2_to_the_radius_in_bands_from_the_edge_um"]
    return {k: round(b[k]["cos2"], 3) for k in b if isinstance(b[k], dict) and "cos2" in b[k]}
def tracing_code(prefix):
    r = RD.measure(RD.draw(prefix))
    return {f"{lo}-{hi}um": round(float(r[f"cos2_{lo}_{hi}um"]), 3) for lo, hi in RD.BANDS if r.get(f"cos2_{lo}_{hi}um") is not None}
def b1(d):
    return round(d["wiring"]["ends_and_islands"]["share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)"]["superficial"], 3)
def rings(d):
    r = d["basic"]["rings_about_the_centre"]
    key = [k for k in r if "superficial" in k.lower()]
    return {k: (r[k][3:10] if isinstance(r[k], list) else None) for k in key[:2]}
e = {}
for s in (6002, 6003):
    a, b = J(R + f"work/x/icp7_{s}.third.json"), J(R + f"measured/judge/{s}_fovea3.third.json")
    za, zb = J(R + f"work/x/icp7_{s}.m.json"), J(R + f"measured/judge/{s}_fovea3.json")
    if a and za:
        e[str(s)] = {"lumens through each other, experiment": third(a), "delivered": third(b), "largest circle of the zone um, experiment": zone(za), "delivered ": zone(zb)}
out["icp7: the intermediate bed begins 7 um beyond the critical thickness (delivered 2, v1 12)"] = e
e = {}
for s in (6004, 6006):
    za, zb = J(R + f"work/x/lean_{s}.m.json"), J(R + f"measured/judge/{s}_fovea3.json")
    if za:
        e[str(s)] = {"judge's bands, experiment": bands(za), "delivered": bands(zb), "tracing code, experiment": tracing_code(R + f"work/x/lean_{s}"), "delivered ": tracing_code(R + f"networks/eye{s}_3mm_fovea")}
out["lean: a vessel leaves the ring at 20 to 60 degrees (delivered 35 to 70)"] = e
e = {}
for s in (6004, 6008):
    a, b = J(R + f"work/x/dip9_{s}.m.json"), J(R + f"measured/judge/{s}_fovea3.json")
    if a and "wiring" in a:
        e[str(s)] = {"B1, experiment": b1(a), "delivered": b1(b), "rings, experiment": rings(a), "delivered ": rings(b)}
out["dip9: the dip of the superficial length at 9 % (delivered 17 %, v1 none)"] = e
json.dump(out, open(R + "measured/last_experiments.json", "w"), indent=1)
print(json.dumps(out, indent=1)[:6000])

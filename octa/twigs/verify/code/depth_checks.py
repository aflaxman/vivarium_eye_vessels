"""Verification, part 3: what the recommended rule does to the targets of depth of the specification.

H2 (drawn vessels whose wall is below z_inl_opl: target 0), rule 5 of section 3.4 (the lower wall of a drawn
vessel stays 6 um above z_inl_opl), G4 (an artery and a vein of the node table whose lumens overlap in space:
target 0), and where the drawn length lies by layer. My own code; the rule applied with twigs.apply.

    run.sh verify/code/depth_checks.py  -> printed; verify/work/depth_checks.json
"""
import json, pickle, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "code"))
sys.path.insert(0, str(HERE / "code"))
import twigs as T
import net_checks as NC

def layer(net, name, x, y):
    gx, gy = net.layers["x"].astype(float), net.layers["y"].astype(float)
    u = np.clip((x - gx[0]) / (gx[1] - gx[0]), 0, len(gx) - 1)
    v = np.clip((y - gy[0]) / (gy[1] - gy[0]), 0, len(gy) - 1)
    return ndi.map_coordinates(net.layers[name].astype(float), [v, u], order=1, mode="nearest")

def measure(net, rows):
    nodes, seg = net.nodes, net.segments
    x, y, z = (nodes[c].to_numpy(float) for c in ("x", "y", "depth"))
    a, b = rows["a"], rows["b"]
    mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
    r = seg["radius"].to_numpy(float)[rows["piece"]]
    inside = (np.abs(mx) <= 1.5) & (np.abs(my) <= 1.5)
    plane = np.hypot(x[a] - x[b], y[a] - y[b])
    ipl, opl = layer(net, "z_ipl_inl", mx, my), layer(net, "z_inl_opl", mx, my)
    total = plane[inside].sum()
    out = {"drawn_length_mm": float(total), "centre_below_ipl_inl_share": float(plane[inside & (mz > ipl)].sum() / total), "wall_within_6um_of_inl_opl_or_below_share": float(plane[inside & (mz + r > opl - 0.006)].sum() / total), "wall_below_inl_opl_share": float(plane[inside & (mz + r > opl)].sum() / total), "wall_below_inl_opl_mm": float(plane[inside & (mz + r > opl)].sum()), "kept_15_centre_below_ipl_inl_mm": float(plane[inside & (mz > ipl) & (rows["average_um"] >= 15)].sum())}
    # artery-vein crossings of ALL drawn pieces in the plane, and how many have lumens that overlap in depth
    art = np.nonzero(inside & (rows["vtype"] == 1))[0]
    ven = np.nonzero(rows["vtype"] == 2)[0]
    q1, q2 = np.c_[x[a[ven]], y[a[ven]]], np.c_[x[b[ven]], y[b[ven]]]
    finder = cKDTree(0.5 * (q1 + q2))
    places, overlaps = [], []
    for i in art:
        p1, p2 = np.array([x[a[i]], y[a[i]]]), np.array([x[b[i]], y[b[i]]])
        near = finder.query_ball_point(0.5 * (p1 + p2), 0.05)
        if not near:
            continue
        near = np.array(near)
        hit = NC.segments_cross(p1, p2, q1[near], q2[near])
        for j in near[hit]:
            places.append(0.5 * (p1 + p2))
            overlaps.append(abs(mz[i] - mz[ven[j]]) < r[i] + r[ven[j]])
    keep = []
    for k, pl in enumerate(places):
        if all(np.hypot(*(pl - places[m])) > 0.02 for m in keep):
            keep.append(k)
    out["artery_vein_crossings_all_drawn"] = len(keep)
    out["of_them_lumens_overlap_in_depth"] = int(sum(overlaps[k] for k in keep))
    return out

result = {}
for design, eye_id in (("lobules", 6003), ("fitted", 6002), ("sprouts", 6001), ("lobules", 6001), ("fitted", 6001)):
    net0 = T.load(NC.PREFIX[design].format(eye=eye_id, mm=3))
    eye = NC.eye_table(eye_id)
    rows = NC.on_rows(net0, eye)
    entry = {"as delivered": measure(net0, rows)}
    for rule in ("T6@20", "T6+T3@20"):
        entry[rule] = measure(T.apply(net0, rule, eye), rows)
    result[f"{design} {eye_id}"] = entry
    print(f"=== {design} {eye_id}")
    for k in entry["as delivered"]:
        print(f"   {k:44s} " + " | ".join(f"{name}: {entry[name][k]:.4g}" for name in entry))
(HERE / "work" / "depth_checks.json").write_text(json.dumps(result, indent=1) + "\n")

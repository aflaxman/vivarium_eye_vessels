"""check_copy, rule A1: do two saved fields of one eye hold the same tissue where both save it? My own comparison (nothing of an earlier judge).

    cc_same_tissue.py PREFIX_ONE PREFIX_TWO

A piece is in a file when its middle lies in field and margin, so every piece whose middle lies in the INTERSECTION of the two save boxes (less
1e-6 mm at its rim, where the two files may cut one piece differently by rounding) has to be in both files: the same two end nodes (x, y and depth
rounded to 1 nm), the same lumen (bits), kind, bed and role, and the same direction. Not compared: the column link (numbered through the built
box), flow, speed and pressure (not solved). The column unit is reported apart."""
import json, sys
import numpy as np
import pandas as pd

one, two = sys.argv[1], sys.argv[2]


def load(prefix):
    meta = json.load(open(prefix + ".json"))
    nodes = pd.read_parquet(prefix + "_nodes.parquet")
    seg = pd.read_parquet(prefix + "_segments.parquet")
    cx, cy = meta["field"]["centre"]; h = meta["field"]["side"] / 2; m = meta["field"]["margin"]
    return dict(nodes=nodes, seg=seg, proper=(cx - h, cy - h, cx + h, cy + h), save=(cx - h - m, cy - h - m, cx + h + m, cy + h + m), seed=meta["seed"], halo=meta["built"]["halo"])


def table(f, box):
    n, s = f["nodes"], f["seg"]
    x, y, z = n["x"].to_numpy(), n["y"].to_numpy(), n["depth"].to_numpy()
    a, b = s["a"].to_numpy(), s["b"].to_numpy()
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    eps = 1e-6
    sel = (mx > box[0] + eps) & (mx < box[2] - eps) & (my > box[1] + eps) & (my < box[3] - eps)
    q = lambda v: np.round(v * 1e6).astype(np.int64)
    ka = np.column_stack([q(x[a]), q(y[a]), q(z[a])]); kb = np.column_stack([q(x[b]), q(y[b]), q(z[b])])
    # the two ends in an order of their own (the smaller key first), and whether the piece runs that way
    swap = (ka[:, 0] > kb[:, 0]) | ((ka[:, 0] == kb[:, 0]) & ((ka[:, 1] > kb[:, 1]) | ((ka[:, 1] == kb[:, 1]) & (ka[:, 2] > kb[:, 2]))))
    lo = np.where(swap[:, None], kb, ka); hi = np.where(swap[:, None], ka, kb)
    t = pd.DataFrame(dict(x0=lo[:, 0], y0=lo[:, 1], z0=lo[:, 2], x1=hi[:, 0], y1=hi[:, 1], z1=hi[:, 2], forward=~swap, radius=s["radius"].to_numpy(), kind=s["kind"].to_numpy(),
                          bed=s["bed"].to_numpy(), role=s["role"].to_numpy(), unit=s["unit"].to_numpy(), mx=mx, my=my, mm=np.hypot(x[a] - x[b], y[a] - y[b])))
    return t[sel].reset_index(drop=True)


f1, f2 = load(one), load(two)
assert f1["seed"] == f2["seed"], "two eyes"
box = (max(f1["save"][0], f2["save"][0]), max(f1["save"][1], f2["save"][1]), min(f1["save"][2], f2["save"][2]), min(f1["save"][3], f2["save"][3]))
out = dict(one=one.rsplit("/", 1)[-1], two=two.rsplit("/", 1)[-1], seed=f1["seed"], halos=[f1["halo"], f2["halo"]], common_box=[round(v, 4) for v in box])
if box[2] <= box[0] or box[3] <= box[1]:
    out["verdict"] = "the two save boxes do not overlap"
    print(json.dumps(out)); sys.exit(0)
t1, t2 = table(f1, box), table(f2, box)
keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
d1, d2 = int(t1.duplicated(keys).sum()), int(t2.duplicated(keys).sum())
m = t1.merge(t2, on=keys, how="outer", suffixes=("_1", "_2"), indicator=True)
only1, only2, both = m[m["_merge"] == "left_only"], m[m["_merge"] == "right_only"], m[m["_merge"] == "both"]


def where(t, sfx):
    rows = t.sort_values("mm" + sfx, ascending=False).head(8)
    return [[round(float(r["mx" + sfx]), 3), round(float(r["my" + sfx]), 3), int(r["bed" + sfx]), int(r["role" + sfx])] for _, r in rows.iterrows()]


def by(t, sfx):
    return {f"bed{int(k[0])}/role{int(k[1])}": int(c) for k, c in zip(*np.unique(np.column_stack([t["bed" + sfx], t["role" + sfx]]).astype(int), axis=0, return_counts=True))} if len(t) else {}


def dist_to_rim(t, sfx):
    if not len(t):
        return None
    mx, my = t["mx" + sfx].to_numpy(), t["my" + sfx].to_numpy()
    return round(float(np.minimum.reduce([mx - box[0], box[2] - mx, my - box[1], box[3] - my]).max()), 4)


out.update(pieces_in_the_common_box=[len(t1), len(t2)], rows_with_the_same_two_ends_twice=[d1, d2], in_both=int(len(both)),
           only_in_one=dict(pieces=int(len(only1)), mm=round(float(only1["mm_1"].sum()), 4), by=by(only1, "_1"), where=where(only1, "_1"), farthest_from_the_rim_of_the_common_box_mm=dist_to_rim(only1, "_1")),
           only_in_two=dict(pieces=int(len(only2)), mm=round(float(only2["mm_2"].sum()), 4), by=by(only2, "_2"), where=where(only2, "_2"), farthest_from_the_rim_of_the_common_box_mm=dist_to_rim(only2, "_2")))
r1, r2 = both["radius_1"].to_numpy(), both["radius_2"].to_numpy()
out["of_those_in_both"] = dict(another_lumen=int((r1 != r2).sum()), largest_difference_of_lumen_um=float(2e3 * np.abs(r1 - r2).max()) if len(both) else 0.0,
                               another_kind=int((both["kind_1"] != both["kind_2"]).sum()), another_bed=int((both["bed_1"] != both["bed_2"]).sum()),
                               another_role=int((both["role_1"] != both["role_2"]).sum()), another_direction=int((both["forward_1"] != both["forward_2"]).sum()),
                               another_unit=int((both["unit_1"] != both["unit_2"]).sum()))
# in the intersection of the fields proper
pb = (max(f1["proper"][0], f2["proper"][0]), max(f1["proper"][1], f2["proper"][1]), min(f1["proper"][2], f2["proper"][2]), min(f1["proper"][3], f2["proper"][3]))
inp = lambda t, sfx: int(((t["mx" + sfx] > pb[0]) & (t["mx" + sfx] < pb[2]) & (t["my" + sfx] > pb[1]) & (t["my" + sfx] < pb[3])).sum()) if len(t) else 0
out["in_the_common_field_proper"] = dict(only_in_one=inp(only1, "_1"), only_in_two=inp(only2, "_2"))
# how far inside the rim of the common box the pieces without partner lie, bed by bed (bed 4 split by role: 11 = the links of the nerve fibre bed)
def depth_by_bed(t, sfx):
    if not len(t):
        return {}
    mx, my = t["mx" + sfx].to_numpy(), t["my" + sfx].to_numpy()
    dep = np.minimum.reduce([mx - box[0], box[2] - mx, my - box[1], box[3] - my])
    bed, role = t["bed" + sfx].to_numpy().astype(int), t["role" + sfx].to_numpy().astype(int)
    name = np.where(bed == 4, np.where(role == 11, 40, 41), bed)
    label = {0: "nerve fibre bed", 1: "superficial", 2: "intermediate", 3: "deep", 40: "links of the nerve fibre bed", 41: "between beds, other"}
    return {label[int(k)]: dict(pieces=int((name == k).sum()), farthest_mm=round(float(dep[name == k].max()), 4)) for k in np.unique(name)}


out["without_partner_by_bed"] = dict(only_in_one=depth_by_bed(only1, "_1"), only_in_two=depth_by_bed(only2, "_2"))
lum = both[r1 != r2]
if len(lum):
    mx, my = lum["mx_1"].to_numpy(), lum["my_1"].to_numpy()
    dep = np.minimum.reduce([mx - box[0], box[2] - mx, my - box[1], box[3] - my])
    out["another_lumen_farthest_from_the_rim_mm"] = round(float(dep.max()), 4)
    out["another_lumen_by_bed"] = {str(int(k)): int(c) for k, c in zip(*np.unique(lum["bed_1"].to_numpy(), return_counts=True))}
ob = out["of_those_in_both"]
out["same"] = bool(len(only1) == 0 and len(only2) == 0 and ob["another_lumen"] == 0 and ob["another_kind"] == 0 and ob["another_bed"] == 0 and ob["another_role"] == 0 and ob["another_direction"] == 0)
print(json.dumps(out))

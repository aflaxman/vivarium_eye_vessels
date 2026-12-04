"""The bed of the nerve fibre layer of one network, measured from the files alone (mine, the builder's; not a judge's).

    bedmeasure.py PREFIX OUT.json [--window X0 X1 Y0 Y1]

Works on a delivered network (round 1's bed) and on a new one alike: it reads the bed label 0 (not drawn), the role
"capillary between the nerve fibre bed and the superficial bed" where the description names it, and the layer file.

- A *capillary* is found again from the pieces: at every node the two pieces of the bed that go on most nearly straight
  (less than 30 degrees of turn) are one vessel; a run of such pieces is a *course*. A course whose pieces lie on average
  less than 45 degrees from the fibre axis of specification 2.1 is a capillary, another one a join.
- length between ends, length over chord and angle to the fibre axis of the capillaries whose two ends lie in what is
  saved (none cut by the edge) and whose middle lies in the region; joins per mm of capillary; links per mm of
  capillary; capillaries without a link.
- depth: share of the bed's length below the border of the nerve fibre layer and the ganglion cell layer of the layer
  file, and above its inner limiting membrane; the largest step of depth over two pieces in a row (about 20 um of
  course).
The region is the field proper, or the window given."""
import json
import sys

import numpy as np

import interchange as ix
import nfl as NF
from beds import PARAMS

prefix, out = sys.argv[1], sys.argv[2]
nodes, seg, meta = ix.load(prefix)
(cx, cy), side, margin = meta["field"]["centre"], meta["field"]["side"], meta["field"].get("margin", 0.0)
half = side / 2
win = [float(v) for v in sys.argv[sys.argv.index("--window") + 1:sys.argv.index("--window") + 5]] if "--window" in sys.argv else [cx - half, cx + half, cy - half, cy + half]
model = NF.Model(meta["traits"], PARAMS["nfl"])
x, y, z = nodes["x"].to_numpy(), nodes["y"].to_numpy(), nodes["depth"].to_numpy()
a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
role, bed, kind, rad = seg["role"].to_numpy(), seg["bed"].to_numpy(), seg["kind"].to_numpy(), seg["radius"].to_numpy()
names = meta.get("roles", [])
link_role = [i for i, n in enumerate(names) if "nerve fibre bed and the superficial" in n]
n_nodes = len(x)
bed0 = np.flatnonzero((bed == 0) & (role != 0))
is_link = np.isin(role, link_role)
dx, dy, dz = x[b] - x[a], y[b] - y[a], z[b] - z[a]
flat = np.hypot(dx, dy)
mx, my, mz = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b]), 0.5 * (z[a] + z[b])
in_win = (mx >= win[0]) & (mx <= win[1]) & (my >= win[2]) & (my <= win[3])
area = (win[1] - win[0]) * (win[3] - win[2])
degree = np.bincount(np.r_[a, b], minlength=n_nodes)


def stats(v) -> dict:
    v = np.asarray(v, float)
    if len(v) == 0:
        return dict(n=0)
    q = np.quantile(v, [0.05, 0.25, 0.5, 0.75, 0.95])
    return dict(n=int(len(v)), mean=float(v.mean()), sd=float(v.std()), p5=float(q[0]), p25=float(q[1]), median=float(q[2]), p75=float(q[3]), p95=float(q[4]), most=float(v.max()))


res: dict = dict(prefix=prefix, seed=meta["seed"], field=meta["field"], region=win, region_mm2=area)
# ---- courses: runs of pieces that go on straight
m = len(bed0)
pa, pb = a[bed0], b[bed0]
ux, uy = dx[bed0] / np.maximum(flat[bed0], 1e-12), dy[bed0] / np.maximum(flat[bed0], 1e-12)
# per node: the pieces of the bed at it, with the direction in which each leaves the node
end_node = np.r_[pa, pb]
end_piece = np.r_[np.arange(m), np.arange(m)]
end_ux = np.r_[ux, -ux]
end_uy = np.r_[uy, -uy]
order = np.argsort(end_node, kind="stable")
end_node, end_piece, end_ux, end_uy = end_node[order], end_piece[order], end_ux[order], end_uy[order]
starts = np.flatnonzero(np.r_[True, end_node[1:] != end_node[:-1]])
stops = np.r_[starts[1:], len(end_node)]
parent = np.arange(m)


def find(i: int) -> int:
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


paired_at = np.zeros((m, 2), bool)  # whether the piece goes on at its end a (0) or b (1)
for s0, s1 in zip(starts, stops):
    k = s1 - s0
    if k < 2:
        continue
    best, pair = -0.866, None  # the two that leave in the most opposite directions: cos of the angle between them below -cos 30
    for i in range(s0, s1):
        for j in range(i + 1, s1):
            c = end_ux[i] * end_ux[j] + end_uy[i] * end_uy[j]
            if c < best:
                best, pair = c, (i, j)
    if pair is not None:
        i, j = pair
        ri, rj = find(int(end_piece[i])), find(int(end_piece[j]))
        if ri != rj:
            parent[ri] = rj
        for e in (i, j):
            p = int(end_piece[e])
            paired_at[p, 0 if pa[p] == end_node[e] else 1] = True
course = np.array([find(i) for i in range(m)])
_, course = np.unique(course, return_inverse=True)
n_course = int(course.max()) + 1 if m else 0
ex, ey = model.fibre(mx[bed0], my[bed0])
angle = np.degrees(np.arccos(np.clip(np.abs(ux * ex + uy * ey), 0.0, 1.0)))
length = flat[bed0]
c_len = np.bincount(course, length, minlength=n_course)
c_angle = np.bincount(course, length * angle, minlength=n_course) / np.maximum(c_len, 1e-12)
c_mx = np.bincount(course, length * mx[bed0], minlength=n_course) / np.maximum(c_len, 1e-12)
c_my = np.bincount(course, length * my[bed0], minlength=n_course) / np.maximum(c_len, 1e-12)
# the two ends of a course: the ends of its pieces at which it does not go on
free_piece, free_side = np.nonzero(~paired_at)
free_node = np.where(free_side == 0, pa[free_piece], pb[free_piece])
free_course = course[free_piece]
n_free = np.bincount(free_course, minlength=n_course)
first = np.full(n_course, -1)
last = np.full(n_course, -1)
for node, c in zip(free_node, free_course):
    if first[c] < 0:
        first[c] = node
    else:
        last[c] = node
simple = (n_free == 2) & (first >= 0) & (last >= 0)
chord = np.where(simple, np.hypot(x[first] - x[np.maximum(last, 0)], y[first] - y[np.maximum(last, 0)]), np.nan)
cut = np.zeros(n_course, bool)  # an end at the edge of what is saved: a node with one piece in the whole network
cut[free_course[degree[free_node] == 1]] = True
is_cap = c_angle < 45.0
c_in = (c_mx >= win[0]) & (c_mx <= win[1]) & (c_my >= win[2]) & (c_my <= win[3])
whole = simple & ~cut & c_in
cap, join = whole & is_cap, whole & ~is_cap
piece_in = in_win[bed0]
cap_len_in = float(length[piece_in & is_cap[course]].sum())
join_len_in = float(length[piece_in & ~is_cap[course]].sum())
res["length"] = dict(bed_mm_per_mm2=float(length[piece_in].sum() / area), capillaries_mm_per_mm2=cap_len_in / area, joins_mm_per_mm2=join_len_in / area,
                     links_mm_per_mm2=float(flat[is_link & in_win].sum() / area), share_of_the_bed_in_joins=join_len_in / max(cap_len_in + join_len_in, 1e-12))
res["capillaries (courses along the fibres, both ends in what is saved, middle in the region)"] = dict(
    count=int(cap.sum()), length_between_ends_um=stats(1e3 * c_len[cap]), length_over_chord=stats(c_len[cap] / np.maximum(chord[cap], 1e-9)),
    angle_to_the_fibre_axis_deg_mean_of_a_capillary=stats(c_angle[cap]),
    share_of_their_length_within_10_deg_of_the_fibre_axis=float(length[(angle < 10) & cap[course]].sum() / max(length[cap[course]].sum(), 1e-12)))
res["joins (courses across the fibres)"] = dict(count=int(join.sum()), length_um=stats(1e3 * c_len[join]), angle_to_the_fibre_axis_deg=stats(c_angle[join]),
                                               per_mm_of_capillary=float(join.sum() / max(cap_len_in, 1e-12)))
res["angle_to_the_fibre_axis_of_all_pieces_of_the_bed_in_the_region"] = dict(
    mean_deg_by_length=float((length * angle)[piece_in].sum() / max(length[piece_in].sum(), 1e-12)),
    share_of_length_within_10_deg=float(length[piece_in & (angle < 10)].sum() / max(length[piece_in].sum(), 1e-12)),
    share_of_length_within_10_deg_of_the_perpendicular=float(length[piece_in & (angle > 80)].sum() / max(length[piece_in].sum(), 1e-12)))
# ---- links: vessels of the role that touch a node of the bed
node_course = np.full(n_nodes, -1)
node_course[pa] = course
node_course[pb] = course
# (a node where a join meets a capillary belongs to both; the capillary wins)
cap_piece = is_cap[course]
node_course[pa[cap_piece]] = course[cap_piece]
node_course[pb[cap_piece]] = course[cap_piece]
on_bed = np.zeros(n_nodes, bool)
on_bed[pa] = True
on_bed[pb] = True
if link_role:
    lk = np.flatnonzero(is_link)
    foot = np.where(on_bed[a[lk]], a[lk], np.where(on_bed[b[lk]], b[lk], -1))
    feet = foot[foot >= 0]
    feet_in = feet[(x[feet] >= win[0]) & (x[feet] <= win[1]) & (y[feet] >= win[2]) & (y[feet] <= win[3])]
    links_of = np.bincount(node_course[feet], minlength=n_course)
    res["links"] = dict(count_in_the_region=int(len(feet_in)), per_mm_of_capillary=float(len(feet_in) / max(cap_len_in, 1e-12)), per_mm2=float(len(feet_in) / area),
                        length_um=stats(1e3 * np.hypot(flat[lk], dz[lk])[in_win[lk]]),
                        capillaries_without_a_link=dict(count=int((cap & (links_of == 0)).sum()), of=int(cap.sum()), share=float((cap & (links_of == 0)).sum() / max(cap.sum(), 1)),
                                                        share_of_capillary_length=float(c_len[cap & (links_of == 0)].sum() / max(c_len[cap].sum(), 1e-12))),
                        links_on_a_capillary=stats(links_of[cap]), mm_of_capillary_per_link=float(c_len[cap].sum() / max(links_of[cap].sum(), 1)))
else:
    # round 1's bed has no links: where does it meet the other beds? nodes of the bed with a piece of another label
    other = np.flatnonzero((bed != 0) | (role == 0))
    touched = np.zeros(n_nodes, bool)
    touched[a[other]] = True
    touched[b[other]] = True
    meet = np.flatnonzero(on_bed & touched)
    meet_in = meet[(x[meet] >= win[0]) & (x[meet] <= win[1]) & (y[meet] >= win[2]) & (y[meet] <= win[3])]
    res["links"] = dict(none="this network has no vessels of the link role", nodes_where_the_bed_meets_another_vessel_in_the_region=int(len(meet_in)),
                        per_mm_of_bed=float(len(meet_in) / max(length[piece_in].sum(), 1e-12)))
# ---- depth
lay = np.load(prefix + "_layers.npz")
lx, ly = lay["x"], lay["y"]


def surface(name: str, px, py):
    ixx = np.clip(np.round((px - lx[0]) / (lx[1] - lx[0])).astype(int), 0, len(lx) - 1)
    iyy = np.clip(np.round((py - ly[0]) / (ly[1] - ly[0])).astype(int), 0, len(ly) - 1)
    return lay[name][iyy, ixx]


border = surface("z_nfl_gcl", mx[bed0], my[bed0])
ilm = surface("z_ilm", mx[bed0], my[bed0]) if "z_ilm" in lay.files else np.zeros(m)
tot = max(length[piece_in].sum(), 1e-12)
res["depth"] = dict(share_of_length_below_the_border_to_the_ganglion_cell_layer=float(length[piece_in & (mz[bed0] > border)].sum() / tot),
                    share_of_length_above_the_inner_limiting_membrane=float(length[piece_in & (mz[bed0] < ilm)].sum() / tot),
                    share_of_length_with_the_lumen_wall_below_the_border=float(length[piece_in & (mz[bed0] + rad[bed0] > border)].sum() / tot),
                    depth_um=stats(1e3 * mz[bed0][piece_in]),
                    depth_as_a_share_of_the_layer=stats((mz[bed0] / np.maximum(border, 1e-9))[piece_in]))
# the step of depth over two pieces in a row of one course (about 20 um)
step1 = np.abs(dz[bed0])
two = []
for s0, s1 in zip(starts, stops):
    if s1 - s0 < 2:
        continue
    for i in range(s0, s1):
        for j in range(i + 1, s1):
            p, q = int(end_piece[i]), int(end_piece[j])
            if course[p] == course[q] and (piece_in[p] or piece_in[q]):
                far_p = pb[p] if pa[p] == end_node[i] else pa[p]
                far_q = pb[q] if pa[q] == end_node[j] else pa[q]
                two.append((abs(z[far_p] - z[far_q]), length[p] + length[q]))
two = np.array(two) if two else np.zeros((0, 2))
res["depth"]["step_within_one_piece_um"] = stats(1e3 * step1[piece_in])
res["depth"]["step_over_two_pieces_in_a_row_um"] = stats(1e3 * two[:, 0])
res["depth"]["length_of_two_pieces_in_a_row_um"] = stats(1e3 * two[:, 1])
res["lumen_um (diameter, pieces of the bed in the region)"] = stats(2e3 * rad[bed0][piece_in])
json.dump(res, open(out, "w"), indent=1)
c = res["capillaries (courses along the fibres, both ends in what is saved, middle in the region)"]
j = res["joins (courses across the fibres)"]
print(prefix.split("/")[-1], "bed", round(res["length"]["bed_mm_per_mm2"], 2), "of it joins", round(res["length"]["share_of_the_bed_in_joins"], 3), "links", round(res["length"]["links_mm_per_mm2"], 2))
if c["count"]:
    print("  capillaries", c["count"], "length um mean/median/p95", round(c["length_between_ends_um"]["mean"]), round(c["length_between_ends_um"]["median"]), round(c["length_between_ends_um"]["p95"]),
          "| over chord mean/p95", round(c["length_over_chord"]["mean"], 4), round(c["length_over_chord"]["p95"], 4), "| angle to fibre mean", round(c["angle_to_the_fibre_axis_deg_mean_of_a_capillary"]["mean"], 2))
if j["count"]:
    print("  joins", j["count"], "per mm of capillary", round(j["per_mm_of_capillary"], 2), "length um mean", round(j["length_um"]["mean"], 1), "angle", round(j["angle_to_the_fibre_axis_deg"]["mean"], 1))
print("  links", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["links"].items() if not isinstance(v, dict)}, res["links"].get("capillaries_without_a_link"))
print("  depth: below border", round(res["depth"]["share_of_length_below_the_border_to_the_ganglion_cell_layer"], 4), "wall below", round(res["depth"]["share_of_length_with_the_lumen_wall_below_the_border"], 4),
      "above ILM", round(res["depth"]["share_of_length_above_the_inner_limiting_membrane"], 4), "| largest step over two pieces um", round(res["depth"]["step_over_two_pieces_in_a_row_um"].get("most", 0), 2),
      "p95", round(res["depth"]["step_over_two_pieces_in_a_row_um"].get("p95", 0), 2))

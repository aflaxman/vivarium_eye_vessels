from pathlib import Path
P = Path("proto")

def sub(path, old, new, count=1):
    text = (P / path).read_text()
    assert text.count(old) == count, (path, old[:60], text.count(old))
    (P / path).write_text(text.replace(old, new))

# ---------------- beds.py: parameters
sub("beds.py", "    points=dict(svp=430.0, icp=215.0, dcp=195.0),", "    points=dict(svp=300.0, icp=250.0, dcp=200.0),")
sub("beds.py", "    extra_links=dict(svp=0.05, icp=0.02, dcp=0.02),  # share of the unused mesh edges that are kept",
    "    extra_links=dict(svp=0.5, icp=0.5, dcp=0.5),  # share of the unused mesh edges that lead on towards a venule and are kept as cross-connections\n"
    "    forward=0.5,  # ... an edge leads on when it makes at least this share of the progress of a vessel on a way\n"
    "    crossing_cost=8.0,  # a capillary that passes under a drawn vessel counts as this many times its length")
sub("beds.py", "    icp_fade=(0.62, 2.2),  # density = exp(-(e / 0.62) ** 2.2) of the elliptical radius e",
    "    icp_fade=(0.685, 2.2),  # length per area = exp(-(e / 0.685) ** 2.2) of the elliptical radius e (Lavia 2020: a quarter at e 0.79, a tenth at e 1)")
sub("beds.py", "    svp_fall=((2.5, 1.0), (4.0, 0.80), (8.0, 0.52), (11.0, 0.40)),  # (mm, factor): Lavia 2020, Torres-Villaros 2026\n    dcp_fall=((2.5, 1.0), (4.0, 0.95), (8.0, 0.84), (11.0, 0.70)),",
    "    # (mm from the fovea, factor on the length per area): Lavia 2020 and Torres-Villaros 2026, temporal meridian, mean of the two samples\n"
    "    svp_fall=((2.5, 1.0), (4.0, 0.77), (8.0, 0.50), (10.0, 0.36), (13.0, 0.30)),\n    dcp_fall=((2.5, 1.0), (4.5, 0.88), (8.0, 0.79), (10.0, 0.66), (13.0, 0.60)),")
sub("beds.py", "    return np.exp(-((e / p[\"icp_fade\"][0]) ** p[\"icp_fade\"][1]))",
    "    return np.exp(-2.0 * (e / p[\"icp_fade\"][0]) ** p[\"icp_fade\"][1])  # points per area: the square of the factor on length")
# ---------------- beds.py: forest
sub("beds.py", "    overlay: bool = True,\n    drop_unused: bool = False,\n) -> dict[str, np.ndarray]:",
    "    overlay: bool = True,\n    drop_unused: bool = False,\n    penalty=None,\n    forward: float = 0.5,\n) -> dict[str, np.ndarray]:")
sub("beds.py", "    from an arteriole to a venule. A point left with one vessel gets the best of its other\n    edges, and a share ``extra`` of the remaining short edges is kept.",
    "    from an arteriole to a venule. A point left with one vessel gets the best of its other\n    edges. Of the remaining short edges those that lead on from the side of the arterioles to\n"
    "    the side of the venules (by at least ``forward`` of the progress of a vessel on a way) are\n    cross-connections, and a share ``extra`` of them is kept: they close the trees into a mesh\n"
    "    of loops in which blood moves everywhere. ``penalty(a, b)`` is a factor on the cost of\n    an edge (a capillary that has to pass under a drawn vessel); such an edge is used by a\n    way only where there is no other, and never as a cross-connection.")
sub("beds.py", "    mark_a = T.edge_mark(marks[a], marks[b], 0.33)\n    weight_a = length * np.exp(noise_sd[0] * ndtri(np.clip(mark_a, 1e-6, 1 - 1e-6)))\n    weight_v = length * np.exp(noise_sd[1] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6)))",
    "    factor = np.ones(len(a)) if penalty is None else np.where(is_forced, 1.0, penalty(a, b))\n"
    "    mark_a = T.edge_mark(marks[a], marks[b], 0.33)\n    weight_a = factor * length * np.exp(noise_sd[0] * ndtri(np.clip(mark_a, 1e-6, 1 - 1e-6)))\n"
    "    weight_v = factor * length * np.exp(noise_sd[1] * ndtri(np.clip(mark, 1e-6, 1 - 1e-6)))")
sub("beds.py", "    usable = ~used & reached[a] & reached[b]", "    usable = ~used & reached[a] & reached[b] & (factor <= 1.0)")
sub("beds.py", "    short = length < 1.9 * np.minimum(spacing[a], spacing[b])\n    more = usable & (lone_link | (short & (mark2 < extra) & ~special[a] & ~special[b]) | is_forced)\n    count = int(more.sum())\n"
    "    return dict(\n        a=np.r_[la, a[more]], b=np.r_[lb, b[more]], through=np.r_[through, np.ones(count, np.int64)],\n"
    "        side=np.r_[side, np.zeros(count, np.int64)], before=np.r_[before, np.full(count, -1)], after=np.r_[after, np.full(count, -1)],",
    "    short = length < 1.9 * np.minimum(spacing[a], spacing[b])\n"
    "    # progress along an edge: how much nearer to a venule and further from an arteriole its far end is\n"
    "    with np.errstate(invalid=\"ignore\"):\n"
    "        level = np.where(np.isfinite(cost_a) & overlay, cost_a, 0.0) - np.where(np.isfinite(cost_v), cost_v, 0.0)\n"
    "    gain = level[b] - level[a]\n"
    "    onward = np.abs(gain) >= forward * (2.0 if overlay else 1.0) * length\n"
    "    more = usable & (lone_link | (short & onward & (mark2 < extra) & ~special[a] & ~special[b]) | is_forced)\n"
    "    count = int(more.sum())\n"
    "    # a cross-connection runs from the side of the arterioles to the side of the venules, and on smoothly at both ends\n"
    "    turn = more & (gain < 0) & ~is_forced\n"
    "    ea, eb = np.where(turn, b, a)[more], np.where(turn, a, b)[more]\n"
    "    plain = ~(lone_link | is_forced)[more]\n"
    "    e_before = np.where(plain & a_member[ea], par_a[ea], -1)\n"
    "    e_after = np.where(plain & v_member[eb], par_v[eb], -1)\n"
    "    return dict(\n        a=np.r_[la, ea], b=np.r_[lb, eb], through=np.r_[through, np.ones(count, np.int64)],\n"
    "        side=np.r_[side, np.zeros(count, np.int64)], before=np.r_[before, e_before], after=np.r_[after, e_after],")
# ---------------- field.py
sub("field.py", "    def make_bed(name, label, density_fn, depth_fn, keep_out, special, closed_chain, edge_ban, handicap=None, overlay=True):",
    "    def make_bed(name, label, density_fn, depth_fn, keep_out, special, closed_chain, edge_ban, handicap=None, overlay=True, edge_cost=None):")
sub("field.py", "        res = forest(xy, marks_all, spacing, drain, source, limits, lambda a, b: edge_ban(xy, a, b, drain | source, chain),\n                     p[\"path_noise\"][name], p[\"extra_links\"][name], forced, further, overlay)",
    "        res = forest(xy, marks_all, spacing, drain, source, limits, lambda a, b: edge_ban(xy, a, b, drain | source, chain),\n                     p[\"path_noise\"][name], p[\"extra_links\"][name], forced, further, overlay,\n"
    "                     penalty=None if edge_cost is None else (lambda a, b: edge_cost(xy, a, b, drain | source)), forward=p[\"forward\"])")
sub("field.py", "    def svp_ban(xy, a, b, special, chain):\n        banned = np.zeros(len(a), bool)\n        free = ~special[a] & ~special[b]\n        for frac in (0.25, 0.5, 0.75):",
    "    def svp_ban(xy, a, b, special, chain):\n        banned = np.zeros(len(a), bool)\n        if fovea_near:\n            banned |= _inside(0.5 * (xy[a] + xy[b]), ring, -0.006)\n            banned |= chain[a] & chain[b]  # the ring itself is made of its own links\n        return banned\n\n"
    "    def svp_cost(xy, a, b, special):\n        \"\"\"A capillary whose course lies in the free zone of an artery or under a larger vein passes\n        under that vessel: it is made only where the tissue beyond has no other way.\"\"\"\n"
    "        banned = np.zeros(len(a), bool)\n        free = ~special[a] & ~special[b]\n        for frac in (0.25, 0.5, 0.75):")
sub("field.py", "                banned |= hit & free\n        if fovea_near:\n            banned |= _inside(0.5 * (xy[a] + xy[b]), ring, -0.006)\n            banned |= chain[a] & chain[b]  # the ring itself is made of its own links\n        return banned\n",
    "                banned |= hit & free\n        return np.where(banned, p[\"crossing_cost\"], 1.0)\n")
sub("field.py", "             fovea_near and len(ring_here) == len(ring), svp_ban, np.array(svp_handicap))",
    "             fovea_near and len(ring_here) == len(ring), svp_ban, np.array(svp_handicap), edge_cost=svp_cost)")
# the superficial sheet passes under a drawn vessel that reaches down to it
sub("field.py", "        w = _smoothstep((1e3 * lay[\"inner\"] - eye[\"t_crit\"]) / 45.0)\n        return (1 - w) * depth_one(lay) + w * sheet",
    "        w = _smoothstep((1e3 * lay[\"inner\"] - eye[\"t_crit\"]) / 45.0)\n        z = (1 - w) * depth_one(lay) + w * sheet\n"
    "        if under_vessels and len(tx):\n            q = np.column_stack([np.atleast_1d(px), np.atleast_1d(py)])\n            d, j = tree_all.query(q, distance_upper_bound=0.16)\n            ok = np.isfinite(d)\n"
    "            jj = np.minimum(j, len(tx) - 1)\n            near_wall = _smoothstep((0.12 - (d - t_radius[jj])) / 0.05) * ok\n"
    "            z = z + near_wall * np.clip(t_depth[jj] + t_radius[jj] + 0.006 - z, 0.0, None)\n        return z")
sub("field.py", "    def depth_svp(px, py):\n        lay = L.layers(px, py, eye)", "    tree_all = cKDTree(np.column_stack([tx, ty])) if len(tx) else None\n\n    def depth_svp(px, py, under_vessels=True):\n        lay = L.layers(px, py, eye)")
sub("field.py", "    below = depth_svp(tx, ty) - (t_depth + t_radius)", "    below = depth_svp(tx, ty, False) - (t_depth + t_radius)")
sub("field.py", "        ids = net.add_nodes(pts[:, 0], pts[:, 1], np.maximum(0.010, level[s] * nfl), 1.0)", "        ids = net.add_nodes(pts[:, 0], pts[:, 1], np.maximum(0.010, level[s] * nfl), 0.35)")
print("patched")

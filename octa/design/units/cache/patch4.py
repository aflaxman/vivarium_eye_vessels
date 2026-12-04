from pathlib import Path
P = Path("proto")
def sub(path, old, new, count=1):
    text = (P / path).read_text()
    assert text.count(old) == count, (path, old[:70], text.count(old))
    (P / path).write_text(text.replace(old, new))

# the sheet no longer dips near every vessel
sub("field.py", "        z = (1 - w) * depth_one(lay) + w * sheet\n"
    "        if under_vessels and len(tx):\n            q = np.column_stack([np.atleast_1d(px), np.atleast_1d(py)])\n            d, j = tree_all.query(q, distance_upper_bound=0.16)\n            ok = np.isfinite(d)\n"
    "            jj = np.minimum(j, len(tx) - 1)\n            near_wall = _smoothstep((0.12 - (d - t_radius[jj])) / 0.05) * ok\n"
    "            z = z + near_wall * np.clip(t_depth[jj] + t_radius[jj] + 0.006 - z, 0.0, None)\n        return z",
    "        return (1 - w) * depth_one(lay) + w * sheet")
sub("field.py", "    def depth_svp(px, py, under_vessels=True):", "    # a capillary can pass under a drawn vessel whose lower wall lies above the middle of the inner plexiform layer\n"
    "    passable = (t_depth + t_radius + 0.006) < t_lay[\"z_gcl_ipl\"] + 0.5 * t_lay[\"ipl\"]\n\n"
    "    def under_vessels(q, z, flag):\n        \"\"\"Depth of the points of the superficial bed from which a capillary passes under a drawn vessel.\"\"\"\n"
    "        if not flag.any():\n            return z\n        d, j = tree_all.query(q[flag], k=4, distance_upper_bound=0.13)\n"
    "        jj = np.minimum(j, len(tx) - 1)\n        need = np.where(np.isfinite(d) & passable[jj], t_depth[jj] + t_radius[jj] + 0.006, 0.0).max(axis=1)\n"
    "        z = z.copy()\n        z[flag] = np.maximum(z[flag], need)\n        return z\n\n    def depth_svp(px, py):")
sub("field.py", "    below = depth_svp(tx, ty, False) - (t_depth + t_radius)", "    below = depth_svp(tx, ty) - (t_depth + t_radius)")
# make_bed: dip argument
sub("field.py", "    def make_bed(name, label, density_fn, depth_fn, keep_out, special, closed_chain, edge_ban, handicap=None, overlay=True, edge_cost=None):",
    "    def make_bed(name, label, density_fn, depth_fn, keep_out, special, closed_chain, edge_ban, handicap=None, overlay=True, edge_cost=None, dip=None):")
sub("field.py", "        reached = res[\"reached\"] | source\n        new = reached & (ids < 0)\n",
    "        reached = res[\"reached\"] | source\n        new = reached & (ids < 0)\n"
    "        passing = np.zeros(len(xy), bool)  # points from which a capillary passes under a drawn vessel\n"
    "        if edge_cost is not None:\n            costly = edge_cost(xy, res[\"a\"], res[\"b\"], drain | source) > 1.0\n"
    "            passing[res[\"a\"][costly]] = True\n            passing[res[\"b\"][costly]] = True\n")
sub("field.py", "        ids[new] = net.add_nodes(xy[new, 0], xy[new, 1], depth_fn(xy[new, 0], xy[new, 1]), 1.0)",
    "        z_new = depth_fn(xy[new, 0], xy[new, 1])\n        if dip is not None:\n            z_new = dip(xy[new], z_new, passing[new])\n        ids[new] = net.add_nodes(xy[new, 0], xy[new, 1], z_new, 1.0)")
# crossing: hit and blocked
sub("field.py", "    def svp_ban(xy, a, b, special, chain):\n        banned = np.zeros(len(a), bool)\n        if fovea_near:",
    "    def crossing(xy, a, b, special):\n        \"\"\"Which edges would run through the free zone of an artery or through a larger vein (hit), and\n        which of those cannot pass under that vessel (blocked).\"\"\"\n"
    "        hit_any, blocked = np.zeros(len(a), bool), np.zeros(len(a), bool)\n        free = ~special[a] & ~special[b]\n        for frac in (0.25, 0.5, 0.75):\n            q = xy[a] * (1 - frac) + xy[b] * frac\n"
    "            if len(art):\n                d, j = art_tree.query(q, distance_upper_bound=0.08)\n                ok = np.isfinite(d)\n                hit = np.zeros(len(a), bool)\n                hit[ok] = d[ok] < art_gap[j[ok]]\n"
    "                hit &= free\n                hit_any |= hit\n                blocked[hit] |= ~passable[art[j[hit]]]\n"
    "            if big_ven_tree is not None:\n                d, j = big_ven_tree.query(q, distance_upper_bound=0.08)\n                ok = np.isfinite(d)\n                hit = np.zeros(len(a), bool)\n"
    "                hit[ok] = d[ok] < 0.9 * t_radius[big_ven[j[ok]]]\n                hit &= free\n                hit_any |= hit\n                blocked[hit] |= ~passable[big_ven[j[hit]]]\n        return hit_any, blocked\n\n"
    "    def svp_ban(xy, a, b, special, chain):\n        banned = crossing(xy, a, b, special)[1]\n        if fovea_near:")
text = (P / "field.py").read_text()
start = text.index("    def svp_cost(xy, a, b, special):")
end = text.index("    make_bed(\"svp\", SUPERFICIAL, svp_density")
new_cost = ("    def svp_cost(xy, a, b, special):\n        \"\"\"A capillary whose course lies in the free zone of an artery or under a larger vein passes\n"
            "        under that vessel: it is made only where the tissue beyond has no other way.\"\"\"\n"
            "        hit, blocked = crossing(xy, a, b, special)\n        return np.where(hit & ~blocked, p[\"crossing_cost\"], 1.0)\n\n")
text = text[:start] + new_cost + text[end:]
old = "             fovea_near and len(ring_here) == len(ring), svp_ban, np.array(svp_handicap), edge_cost=svp_cost)"
assert text.count(old) == 1
text = text.replace(old, "             fovea_near and len(ring_here) == len(ring), svp_ban, np.array(svp_handicap), edge_cost=svp_cost, dip=under_vessels)")
(P / "field.py").write_text(text)
print("patched 4")

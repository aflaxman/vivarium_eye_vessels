from pathlib import Path
p = Path("proto/field.py"); text = p.read_text()
start = text.index("    gap = 1e-3 * p[\"crossing_gap_um\"]\n    crossings = _crossings(plan, seg)")
end = text.index("    net.z = [t_depth.copy()]")
new = '''    gap = 1e-3 * p["crossing_gap_um"]
    crossings = _crossings(plan, seg)
    # which vessel is on top where an artery and a vein cross: fixed by the place of the crossing
    nasal = crossings["x"] > disc[0]
    artery_top = _hash01(crossings["x"], crossings["y"], 3.0) < np.where(nasal, p["artery_on_top"][1], p["artery_on_top"][0])
    crossings["artery_on_top"] = artery_top
    # Around a crossing in which the vein is on top (as far as the two vessels are wide) the vein keeps
    # its depth and the artery goes under it; everywhere else a vein goes under the artery that lies
    # over it or closer beside it than their two radii.
    vein_first_v, vein_first_a = np.zeros(len(tx), bool), np.zeros(len(tx), bool)
    if len(crossings["x"]) and (~artery_top).any() and len(art) and len(ven):
        k = np.flatnonzero(~artery_top)
        spots = np.column_stack([crossings["x"][k], crossings["y"][k]])
        reach = 0.02 + 1.5 * (radius[crossings["artery"][k]] + radius[crossings["vein"][k]])
        for flag, members, tree_ in ((vein_first_v, ven, ven_tree), (vein_first_a, art, art_tree)):
            found = tree_.query_ball_point(spots, reach)
            for hits in found:
                flag[members[hits]] = True

    def push(lower, upper, upper_tree, allowed):
        """Lower the vessels ``lower`` under those of ``upper`` that lie over them."""
        d, j = upper_tree.query(np.column_stack([tx[lower], ty[lower]]), k=3, distance_upper_bound=0.3)
        for col in range(3):
            ok = np.isfinite(d[:, col]) & allowed[lower]
            uj = upper[np.minimum(j[:, col], len(upper) - 1)]
            ok &= allowed[uj]
            need = t_radius[uj] + t_radius[lower] + gap
            clear = d[:, col] - (t_radius[uj] + t_radius[lower])
            amount = _smoothstep(1.0 - clear / 0.03) * ok
            t_depth[lower] = np.maximum(t_depth[lower], np.where(amount > 0, t_depth[uj] + need * amount, 0.0))

    if len(art) and len(ven):
        for _ in range(2):
            push(ven, art, art_tree, ~(vein_first_v | vein_first_a))
            push(art, ven, ven_tree, vein_first_v | vein_first_a)
    # no vessel leaves the inner retina
    t_depth = np.where(on_disc, t_depth, np.minimum(t_depth, np.maximum(t_lay["inner"] - t_radius - 0.002, t_radius + cover)))
'''
text = text[:start] + new + text[end:]
p.write_text(text)
print("ok")

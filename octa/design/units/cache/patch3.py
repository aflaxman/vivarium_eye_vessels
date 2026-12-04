from pathlib import Path
P = Path("proto")
def sub(path, old, new, count=1):
    text = (P / path).read_text()
    assert text.count(old) == count, (path, old[:70], text.count(old))
    (P / path).write_text(text.replace(old, new))

# ---------------------------------------------------------------- beds.py parameters
sub("beds.py", "    icp_from_um=10.0,  # the intermediate bed begins where the inner retina is this much thicker than at the ring\n    dcp_from_um=42.0,  # the deep bed (Bonnin 2024: its zone is about 110 um wider in radius)",
    "    icp_from_um=10.0,  # the intermediate bed begins where the inner retina is this much thicker than at the ring\n    dcp_from_um=75.0,  # the deep bed (Bonnin 2024: its zone is about 110 um wider in radius)\n"
    "    # how a bed fills in outward from its inner edge: (share of its points at the edge, um of inner retina over which it becomes full).\n"
    "    # Tam 2010: 30 to 34 mm of capillary per mm^2 in the first 44 um outside the zone; Rosen 2019: the first 200 um hold 0.78 of the plateau\n"
    "    foveal_rise=dict(svp=(0.25, 50.0), icp=(0.3, 50.0), dcp=(0.4, 40.0)),\n    foveal_reach=(0.9, 1.5),  # mm from the fovea: between these distances the rules of the foveal slope fade out\n"
    "    ring_ease=0.5,  # blood runs along the terminal ring as if it were this much shorter: few vessels leave it")
sub("beds.py", "    svp_level=(0.78, 0.20),", "    svp_level=(0.90, 0.18),")
sub("beds.py", "    landings=(1, 2),  # precapillary arterioles of one pathway into the deep bed\n    flow_per_landing=250e-6,  # mm^3 per second: blood for which a pathway gets a second one",
    "    landings=(1, 2),  # precapillary arterioles of one pathway into the deep bed\n    flow_per_landing=600e-6,  # mm^3 per second: blood for which a pathway gets a second one")
sub("beds.py", "    deep_inlets=(0.45, 0.09),", "    deep_inlets=(0.6, 0.09),")
# forced edges (the ring) are cheaper
sub("beds.py", "    penalty=None,\n    forward: float = 0.5,\n) -> dict[str, np.ndarray]:", "    penalty=None,\n    forward: float = 0.5,\n    forced_ease: float = 1.0,\n) -> dict[str, np.ndarray]:")
sub("beds.py", "    factor = np.ones(len(a)) if penalty is None else np.where(is_forced, 1.0, penalty(a, b))",
    "    factor = np.ones(len(a)) if penalty is None else np.where(is_forced, 1.0, penalty(a, b))\n    factor = np.where(is_forced, forced_ease, factor)")
sub("beds.py", "    usable = ~used & reached[a] & reached[b] & (factor <= 1.0)", "    usable = ~used & reached[a] & reached[b] & ((factor <= 1.0) | is_forced)")

# ---------------------------------------------------------------- layers.py: trait
sub("layers.py", "        free_zone_um=float(40.0 * np.exp(0.20 * z[14])),", "        free_zone_um=float(30.0 * np.exp(0.20 * z[14])),")

# ---------------------------------------------------------------- plan.py
sub("plan.py", "    thin_place = 1e3 * lay[\"inner\"] < traits[\"t_crit\"] + 55.0",
    "    thin_place = (1e3 * lay[\"inner\"] < traits[\"t_crit\"] + 90.0) & (np.hypot(centre[idx, 0], centre[idx, 1]) < 1.5)")

# ---------------------------------------------------------------- field.py
sub("field.py", "        w = _smoothstep((1e3 * lay[\"inner\"] - eye[\"t_crit\"]) / 45.0)\n        z = (1 - w) * depth_one(lay) + w * sheet",
    "        w = np.maximum(_smoothstep((1e3 * lay[\"inner\"] - eye[\"t_crit\"]) / 45.0), far_from_fovea(px, py))\n        z = (1 - w) * depth_one(lay) + w * sheet")
sub("field.py", "        w = _smoothstep((1e3 * lay[\"inner\"] - eye[\"t_crit\"] - p[\"icp_from_um\"]) / 30.0)\n        return (1 - w) * (depth_one(lay) - 0.002) + w * z",
    "        w = np.maximum(_smoothstep((1e3 * lay[\"inner\"] - eye[\"t_crit\"] - p[\"icp_from_um\"]) / 30.0), far_from_fovea(px, py))\n        return (1 - w) * (depth_one(lay) - 0.002) + w * z")
sub("field.py", "    def depth_one(lay):  # the single sheet at the edge of the avascular zone: the middle of the INL",
    "    def far_from_fovea(px, py):  # 0 on the foveal slope, 1 where its rules no longer apply\n        lo_, hi_ = p[\"foveal_reach\"]\n        return _smoothstep((np.hypot(px, py) - lo_) / (hi_ - lo_))\n\n"
    "    def rise(px, py, name, start_um):\n        \"\"\"Share of the points of a bed that exist: it fills in outward from its inner edge.\"\"\"\n"
    "        least, span = p[\"foveal_rise\"][name]\n        tau = 1e3 * L.layers(px, py, eye)[\"inner\"] - eye[\"t_crit\"] - start_um\n"
    "        g = least + (1.0 - least) * _smoothstep(tau / span)\n        return g + (1.0 - g) * far_from_fovea(px, py)\n\n"
    "    def depth_one(lay):  # the single sheet at the edge of the avascular zone: the middle of the INL")
sub("field.py", "    make_bed(\"svp\", SUPERFICIAL, lambda px, py: _piecewise(np.hypot(px, py), p[\"svp_fall\"]), depth_svp, svp_keep_out, svp_special,",
    "    make_bed(\"svp\", SUPERFICIAL, svp_density, depth_svp, svp_keep_out, svp_special,")
sub("field.py", "    icp_ids = make_bed(\"icp\", INTERMEDIATE, lambda px, py: icp_density(px, py, p), depth_icp, keep_out_inner(icp_edge, 0.016), icp_special,",
    "    icp_ids = make_bed(\"icp\", INTERMEDIATE, lambda px, py: icp_density(px, py, p) * rise(px, py, \"icp\", p[\"icp_from_um\"]), depth_icp, keep_out_inner(icp_edge, 0.016), icp_special,")
sub("field.py", "    dcp_ids = make_bed(\"dcp\", DEEP, lambda px, py: _piecewise(np.hypot(px, py), p[\"dcp_fall\"]), depth_dcp, keep_out_inner(dcp_edge, 0.016), dcp_special,",
    "    dcp_ids = make_bed(\"dcp\", DEEP, lambda px, py: _piecewise(np.hypot(px, py), p[\"dcp_fall\"]) ** 2 * rise(px, py, \"dcp\", p[\"dcp_from_um\"]), depth_dcp, keep_out_inner(dcp_edge, 0.016), dcp_special,")
# density of the superficial bed and thinning of the places on a twig
sub("field.py", "    # ---------------------------------------------------------------- superficial bed\n    for u in feeding:",
    "    # ---------------------------------------------------------------- superficial bed\n    def svp_density(px, py):\n        return _piecewise(np.hypot(px, py), p[\"svp_fall\"]) ** 2 * rise(px, py, \"svp\", 0.0)\n\n"
    "    svp_base = p[\"points\"][\"svp\"] * density_eye * eye[\"density_bed\"][SUPERFICIAL]\n    for u in feeding:")
sub("field.py", "    spread(feeding, draining)\n    spread(draining, feeding)\n",
    "    spread(feeding, draining)\n    spread(draining, feeding)\n"
    "    # capillaries leave a twig no closer together than the points of the bed lie there\n"
    "    for u in units:\n        places = u[\"svp_places\"]\n        if len(places) > 1:\n"
    "            step = 0.8 / np.sqrt(max(svp_base * float(svp_density(np.array([u[\"x\"]]), np.array([u[\"y\"]]))[0]), 1.0))\n"
    "            kept = [places[0]]\n            for n_ in places[1:]:\n                if np.hypot(x[n_] - x[kept[-1]], y[n_] - y[kept[-1]]) >= step:\n                    kept.append(n_)\n            u[\"svp_places\"] = kept\n")
sub("field.py", "    spare = big_ven[_hash01(tx[big_ven], ty[big_ven], 15.0) < p[\"spare_drains\"][0]]",
    "    spare = big_ven[_hash01(tx[big_ven], ty[big_ven], 15.0) < p[\"spare_drains\"][0] * np.sqrt(svp_density(tx[big_ven], ty[big_ven]))]")
# where there is no intermediate bed, its part of a pathway belongs to the deep bed
sub("field.py", "    a1_r, v1_r, a2_r, a3_r, v2_r, v3_r = (0.5 * lumen * p[k] for k in (\"a1\", \"v1\", \"a2\", \"a3\", \"v2\", \"v3\"))\n    icp_special, dcp_special = Specials(), Specials()\n    for u in draining:",
    "    a1_r, v1_r, a2_r, a3_r, v2_r, v3_r = (0.5 * lumen * p[k] for k in (\"a1\", \"v1\", \"a2\", \"a3\", \"v2\", \"v3\"))\n    icp_special, dcp_special = Specials(), Specials()\n"
    "    for u in draining:  # beyond the edge of the intermediate bed a venule that would drain it drains the deep bed\n"
    "        if \"I\" in u[\"pattern\"] and not u[\"on_disc\"] and not has_icp(off(u, 1.0)) and np.hypot(u[\"x\"], u[\"y\"]) > p[\"foveal_reach\"][1]:\n"
    "            u[\"pattern\"] = (\"S\" if \"S\" in u[\"pattern\"] else \"\") + \"D\"\n    for u in draining:")
# forced ease and smooth ring
sub("field.py", "                     penalty=None if edge_cost is None else (lambda a, b: edge_cost(xy, a, b, drain | source)), forward=p[\"forward\"])",
    "                     penalty=None if edge_cost is None else (lambda a, b: edge_cost(xy, a, b, drain | source)), forward=p[\"forward\"], forced_ease=p[\"ring_ease\"])")
sub("field.py", "        on_chain = chain[la] & chain[lb]\n",
    "        on_chain = chain[la] & chain[lb]\n"
    "        if forced is not None:  # the chain runs on smoothly through its points\n"
    "            place = np.full(len(xy), -1)\n            place[chain_rows] = np.arange(len(chain_rows))\n            n_chain = len(chain_rows)\n"
    "            ahead = on_chain & ((place[lb] - place[la]) % n_chain == 1)\n            back = on_chain & ((place[la] - place[lb]) % n_chain == 1)\n"
    "            before = np.where(ahead, ids[chain_rows[(place[la] - 1) % n_chain]], np.where(back, ids[chain_rows[(place[la] + 1) % n_chain]], before))\n"
    "            after = np.where(ahead, ids[chain_rows[(place[lb] + 1) % n_chain]], np.where(back, ids[chain_rows[(place[lb] - 1) % n_chain]], after))\n")
print("patched 3")

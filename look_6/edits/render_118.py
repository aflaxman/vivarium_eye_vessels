E = [
('''    for which, part in ((fine, "fine"), (crown, "crown")):
        if part in spec:''', '''    if "line": 
        pass
    if "line" in spec:  # {"reach": mm, "angle": deg, "own": share of the variance that is the strand's own}
        import alonglines
        some = np.flatnonzero(fine | crown); long = np.hypot(x[a] - x[b], y[a] - y[b]); say = spec["line"]
        other, touch = alonglines.links_of(x, y, a[some], b[some], strand[some], bed[some], say.get("angle", 110.0)); z = alonglines.smooth_along(rng.normal(size=len(some)), long[some], other, touch, say["reach"])
        own_ids, own = np.unique(strand[some], return_inverse=True); share = say.get("own", 0.0); z = np.sqrt(1 - share) * z + np.sqrt(share) * rng.normal(size=len(own_ids))[own]; u = np.zeros(len(sg)); u[some] = ndtr(z)
    for which, part in ((fine, "fine"), (crown, "crown")):
        if part in spec:'''),
('''def hazy(e, spec):
''', '''def hazy(e, spec, nd=None, sg=None):
'''),
('''            r = np.hypot(col - half, row - half) * grid.fine_um / 1000.0; a, b = spec["beyond_mm"]; t = np.clip((r - a) / (b - a), 0, 1); g = gaussian_filter(rng.normal(size=out.shape), 0.6)
            return spec["level"] * np.clip((v - spec["from"]) / (1 - spec["from"]), 0, 1) * t * t * (3 - 2 * t) * np.maximum(1.0 + spec["grain"] * g / g.std(), 0.0)
''', '''            g = gaussian_filter(rng.normal(size=out.shape), 0.6)
            if "near_um" in spec:  # as much of it as the slab has flow of its own about the place, 1 where it has as much as in the middle of all places beyond 1 mm
                deep = np.isin(sg.bed.to_numpy(), (2, 3)); a, b = sg.a.to_numpy()[deep], sg.b.to_numpy()[deep]; x, y = nd.x.to_numpy(), nd.y.to_numpy(); w = np.nan_to_num(sg.speed.to_numpy()[deep], nan=1.0) * np.hypot(x[a] - x[b], y[a] - y[b])
                px, py = grid.column((x[a] + x[b]) / 2), grid.row((y[a] + y[b]) / 2); edges = grid.margin_px + FINE_PER_A_SCAN * np.arange(-20, grid.a_scans + 21); d = np.histogram2d(py, px, [edges, edges], weights=w)[0]
                d = gaussian_filter(d, spec["near_um"] / (grid.fine_um * FINE_PER_A_SCAN), mode="nearest")[20:-20, 20:-20]; c0 = (np.arange(grid.a_scans) + 0.5) - grid.a_scans / 2; far = np.hypot(*np.meshgrid(c0, c0)) * grid.fine_um * FINE_PER_A_SCAN > 1000.0; t = np.minimum(d / np.median(d[far]), 1.5)
            else: r = np.hypot(col - half, row - half) * grid.fine_um / 1000.0; a, b = spec["beyond_mm"]; t = np.clip((r - a) / (b - a), 0, 1); t = t * t * (3 - 2 * t)
            return spec["level"] * np.clip((v - spec["from"]) / (1 - spec["from"]), 0, 1) * t * np.maximum(1.0 + spec["grain"] * g / g.std(), 0.0)
'''),
('''compose.grey_at_feet = hazy(e, haze) if haze else FEET
        if weight: sg = sg0.assign(speed=strand_weights(nd, sg0, e, weight)); scene.flow_weight = as_it_stands
''', '''
        if weight: sg = sg0.assign(speed=strand_weights(nd, sg0, e, weight)); scene.flow_weight = as_it_stands
        compose.grey_at_feet = hazy(e, haze, nd, sg) if haze else FEET
'''),
]

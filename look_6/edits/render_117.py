E = [
('''    ids, at = np.unique(name, return_inverse=True); u = rng.uniform(size=len(ids))[at]
''', '''    ids, at = np.unique(name, return_inverse=True); u = rng.uniform(size=len(ids))[at]
    from scipy.special import ndtr
    if "mix" in spec:  # a share of the line's number and the rest the strand's own, as normal numbers, so that every number stays as likely as every other
        own_ids, own = np.unique(strand, return_inverse=True); u = ndtr(np.sqrt(spec["mix"]) * rng.normal(size=len(ids))[at] + np.sqrt(1 - spec["mix"]) * rng.normal(size=len(own_ids))[own])
    if "along" in spec:  # the number of a line fades along it: a smooth field of its own for every line, alike over about ``along`` mm
        q = mid / spec["along"]; k = np.floor(q).astype(int); f = q - k; k = k - k.min(0); wide = k[:, 1].max() + 2; tall = k[:, 0].max() + 2; total = np.zeros(len(sg)); square = np.zeros(len(sg))
        corners = [(i, j) for i in (0, 1) for j in (0, 1)]; codes = np.stack([(at.astype(np.int64) * tall + k[:, 0] + i) * wide + k[:, 1] + j for i, j in corners]); known, which_ = np.unique(codes, return_inverse=True); normal = rng.normal(size=len(known))[which_.reshape(codes.shape)]
        for c, (i, j) in enumerate(corners): share = (f[:, 0] if i else 1 - f[:, 0]) * (f[:, 1] if j else 1 - f[:, 1]); total += share * normal[c]; square += share**2
        u = ndtr(total / np.sqrt(square))
'''),
('''        rng = np.random.default_rng([e, 78]); draws = rng.uniform(size=(len(feet), 5)); lo, hi = spec["um"]; half =''', '''        rng = np.random.default_rng([e, 78])
        if "patches" in spec:  # a grey ground in patches of the tissue, none of it near the dark middle: ``patches`` mm, from ``beyond_mm`` [none within, all beyond]
            from scipy.ndimage import map_coordinates, gaussian_filter
            step = spec["patches"] * 1000.0 / grid.fine_um; n = int(np.ceil(c[-1] / step)) + 5; v = map_coordinates(rng.uniform(size=(n, n)), [row / step + 2, col / step + 2], order=3, mode="nearest"); half = grid.margin_px + FINE_PER_A_SCAN * grid.a_scans / 2
            r = np.hypot(col - half, row - half) * grid.fine_um / 1000.0; a, b = spec["beyond_mm"]; t = np.clip((r - a) / (b - a), 0, 1); g = gaussian_filter(rng.normal(size=out.shape), 0.6)
            return spec["level"] * np.clip((v - spec["from"]) / (1 - spec["from"]), 0, 1) * t * t * (3 - 2 * t) * np.maximum(1.0 + spec["grain"] * g / g.std(), 0.0)
        draws = rng.uniform(size=(len(feet), 5)); lo, hi = spec["um"]; half ='''),
]

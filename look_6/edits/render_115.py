E = [
('''    if "scale" in spec: w = np.where(fine | crown''', '''    if "fade" in spec:  # in patches the weaker vessels are lost: less the threshold that is there, over what is left of 1
        most, mm = spec["fade"]; from_ = mid.min(0) - 3 * mm; n = (np.ceil((mid.max(0) - from_) / mm) + 4).astype(int); lattice = rng.uniform(size=n); q = (mid - from_) / mm
        from scipy.ndimage import map_coordinates
        t = most * np.clip(map_coordinates(lattice, q.T, order=3, mode="nearest"), 0, 1); w = np.where(fine | crown, np.maximum(np.where(np.isnan(w), 1.0, w) - t, 0.0) / (1.0 - t), w)
    if "scale" in spec: w = np.where(fine | crown'''),
('''        rng = np.random.default_rng([e, 78]); draws = rng.uniform(size=(len(feet), 5)); lo, hi = spec["um"]
''', '''        rng = np.random.default_rng([e, 78]); draws = rng.uniform(size=(len(feet), 5)); lo, hi = spec["um"]; half = grid.margin_px + FINE_PER_A_SCAN * grid.a_scans / 2; beyond = spec.get("beyond_mm", 0.0) * 1000.0 / grid.fine_um
'''),
('''            if u[0] >= spec["share"]: continue
''', '''            if u[0] >= spec["share"] or np.hypot(fc - half, fr - half) < beyond: continue
'''),
('''        return spec["level"] * out
    return grey''', '''        if spec.get("grain"):  # as grainy as flow is: a field of mean 1, alike over some 0.6 pixels
            from scipy.ndimage import gaussian_filter
            g = gaussian_filter(rng.normal(size=out.shape), 0.6); out = out * np.maximum(1.0 + spec["grain"] * g / g.std(), 0.0)
        return spec["level"] * out
    return grey'''),
]

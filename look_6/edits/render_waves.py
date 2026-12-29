E = [
('''AS_IT_WAS = acquire._series_of_cell
''', '''def waved(nd, sg, e, spec):
    """The network with the nodes of its deep bed moved by a smooth map: ``spec`` [sd in um, shortest, longest wavelength in mm]."""
    from vivarium_eye_vessels.retina import tissue
    sd, low, high = spec; key = tissue.seed_key(e); deep = sg.bed.to_numpy() == 3; mask = np.zeros(len(nd), bool); mask[sg.a.to_numpy()[deep]] = mask[sg.b.to_numpy()[deep]] = True
    xy = nd[["x", "y"]].to_numpy()[mask]; nd = nd.copy(); x, y = nd.x.to_numpy().copy(), nd.y.to_numpy().copy()
    x[mask] += sd / 1000.0 * tissue.noise(xy, tissue.waves(key, tissue.STREAMS["warp_x"], (low, high), 64, component=41)); y[mask] += sd / 1000.0 * tissue.noise(xy, tissue.waves(key, tissue.STREAMS["warp_y"], (low, high), 64, component=41))
    nd["x"], nd["y"] = x, y; return nd


def hazy(e, spec):
    """The grey at the feet with a strength of its own for every foot: ``spec`` {"level": V, "um": [least, most], "share": of the feet that have any}."""
    from vivarium_eye_vessels.octa import compose
    from vivarium_eye_vessels.octa.scene import FINE_PER_A_SCAN
    def grey(scene_, slab, shifts=None):
        grid, feet = scene_.grid, compose._slab(scene_, slab).feet; out = np.zeros((grid.a_scans, grid.a_scans)); c = grid.margin_px + FINE_PER_A_SCAN * (np.arange(grid.a_scans) + 0.5); col, row = np.meshgrid(c, c)
        if shifts is not None: col, row = col + shifts[..., 0], row - shifts[..., 1]
        rng = np.random.default_rng([e, 78]); draws = rng.uniform(size=(len(feet), 5)); lo, hi = spec["um"]
        for (fc, fr), u in zip(feet, draws):
            if u[0] >= spec["share"]: continue
            s = (lo + (hi - lo) * u[1]) / grid.fine_um; long = 1.0 + 0.8 * u[2]; t = np.pi * u[3]; dx, dy = col - fc, row - fr; p, q = (dx * np.cos(t) + dy * np.sin(t)) / (s * long), (-dx * np.sin(t) + dy * np.cos(t)) / s
            out += (0.4 + 0.6 * u[4]) * np.exp(-0.5 * np.minimum(p**2 + q**2, 60.0))
        return spec["level"] * out
    return grey


AS_IT_WAS = acquire._series_of_cell
'''),
('''    base = presets.PRESETS["plex_3mm_matched"]
    sg0 = sg
''', '''    base = presets.PRESETS["plex_3mm_matched"]
    sg0, nd0 = sg, nd
    from vivarium_eye_vessels.octa import compose
    FEET = compose.grey_at_feet
'''),
('''        if weight: sg = sg0.assign(''', '''        waves, haze = numbers_waves.pop(0); nd = waved(nd0, sg0, e, waves) if waves else nd0; compose.grey_at_feet = hazy(e, haze) if haze else FEET
        if weight: sg = sg0.assign('''),
('''        numbers = dict(numbers); weight = numbers.pop("weight", None);''', '''        numbers = dict(numbers); numbers_waves = [(numbers.pop("waves", None), numbers.pop("haze", None))]; weight = numbers.pop("weight", None);'''),
]

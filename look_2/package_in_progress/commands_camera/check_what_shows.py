"""what_shows.py against the package: of the pieces whose middle lies in the field, how much of the length (in the plane) of every bed reaches the superficial and
the deep slab by the scene and by the labels themselves (labels._vessels, Slab.first / Slab.end), and where the beds lie against the surfaces at which the slabs
are cut: the upper and the lower edge of the lumens less the depth of IPL_INL and of ZEISS_IPL, percentiles weighted by length.  check_what_shows.py NAME [...]"""
from common import *

device = presets.PRESETS["plex_3mm_matched"]
for name in sys.argv[1:]:
    net = load(name)
    scene = scene_of(net, device)
    v = lab._vessels(scene, tuple(int(r) for r in interchange.TREE_ROLES))
    p = scene.pieces
    print(f"{name}: by the labels of the package, share of the length in the field")
    for what, chosen in (("drawn vessels", v.drawn), *((f"bed {b}", ~v.drawn & (p.bed == b)) for b in range(5))):
        here = chosen & v.in_field
        w = v.length_um[here]
        s, d = v.reaches["superficial"][here], v.reaches["deep"][here]
        print(f"  {what:14s} superficial {100 * w[s].sum() / w.sum():5.1f} %, deep {100 * w[d].sum() / w.sum():5.1f} %, neither {100 * w[~s & ~d].sum() / w.sum():5.1f} %")
    # where the beds lie against the surfaces
    middle = (p.start + p.end) / 2 - scene.grid.margin_px
    x = scene.grid.centre_mm[0] - scene.grid.field_mm / 2 + middle[:, 0] * scene.grid.fine_um / 1000
    y = scene.grid.centre_mm[1] + scene.grid.field_mm / 2 - middle[:, 1] * scene.grid.fine_um / 1000
    z, r = p.depth_um.mean(axis=1), p.drawn_um
    away = np.hypot(x, y)
    def quantiles(values, w, at=(2, 5, 25, 50, 75, 95, 98)):
        order = np.argsort(values); c = np.cumsum(w[order]) / w.sum()
        return [round(float(values[order][min(np.searchsorted(c, q / 100), len(c) - 1)]), 1) for q in at]
    here_ok = v.in_field
    for surface in ("IPL_INL", "ZEISS_IPL"):
        s = np.full(len(x), np.nan); s[here_ok] = scene.surfaces.boundary(surface, x[here_ok], y[here_ok])
        print(f"  um below {surface} (2, 5, 25, 50, 75, 95, 98 % of the length)")
        for bed in (1, 2, 3):
            for ring, low, high in (("to 0.45", 0, .45), ("0.45 to 0.8", .45, .8), ("0.8 to 1.2", .8, 1.2), ("beyond", 1.2, 9)):
                m = ~v.drawn & (p.bed == bed) & here_ok & (away >= low) & (away < high)
                if m.any():
                    print(f"    bed {bed}, {ring:11s} upper edge {quantiles(z[m] - r[m] - s[m], v.length_um[m])}; axis {quantiles(z[m] - s[m], v.length_um[m])}; lower edge {quantiles(z[m] + r[m] - s[m], v.length_um[m])}")

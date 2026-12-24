"""Where the superficial slab of plex_3mm_matched has no thickness, because its border lies above the inner surface: how far out from the middle of the fovea, and
which vessels lie over such A-scans.   no_slab_in_the_pit.py NAME [...]"""
from common import *
from vivarium_eye_vessels.octa.surfaces import slab_bounds

device = presets.PRESETS["plex_3mm_matched"]
far, area, over = [], [], []
for name in sys.argv[1:]:
    nodes, segments, meta, grid = load(name)
    layers = surfaces.from_layer_grid(grid)
    side = (np.arange(1200) + 0.5) * 0.0025 - 1.5
    x, y = np.meshgrid(side, side)
    top, end = slab_bounds(layers, device.slabs["superficial"], x, y)
    none = end <= np.maximum(top, 0.0)
    far.append(float(np.hypot(x, y)[none].max()) if none.any() else 0.0)
    area.append(float(np.sqrt(none.sum() * 0.0025**2 / np.pi)))
    place = nodes[["x", "y"]].to_numpy()
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    at = (place[a] + place[b]) / 2
    inside = (np.abs(at) <= 1.5).all(axis=1)
    top, end = slab_bounds(layers, device.slabs["superficial"], at[inside, 0], at[inside, 1])
    long = np.hypot(*(place[a] - place[b]).T)[inside]
    here = end <= np.maximum(top, 0.0)
    bed = segments["bed"].to_numpy()[inside]
    over.append({int(one): round(float(long[here & (bed == one)].sum()), 3) for one in np.unique(bed[here])})
    print(name, "no thickness out to", round(far[-1], 3), "mm, a disc of", round(area[-1], 3), "mm; mm of vessel there by bed", over[-1], flush=True)
print("median, least, greatest: farthest", np.round([np.median(far), min(far), max(far)], 2), "disc", np.round([np.median(area), min(area), max(area)], 2))

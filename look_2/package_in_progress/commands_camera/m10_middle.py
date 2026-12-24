"""The dark middle of the deep slab: the distance from the centre of the avascular zone (the centroid of its outline) and from the fovea to the nearest lumen
that the deep slab of a preset holds, by geometry, nothing rendered. m10_middle.py PRESET[,PRESET] EYE [...]"""
from common import *

for name in sys.argv[1].split(","):
    of_zone, of_fovea = [], []
    for eye in sys.argv[2:]:
        net = load(f"{eye}_f3")
        scene = scene_of(net, presets.PRESETS[name])
        rows, columns = np.nonzero(scene.slabs["deep"].lumen >= 128)
        fine = scene.grid.fine_um / 1000.0
        x = scene.grid.centre_mm[0] - scene.preset.field_mm / 2 + (columns + 0.5) * fine
        y = scene.grid.centre_mm[1] + scene.preset.field_mm / 2 - (rows + 0.5) * fine
        ring = np.asarray(net[2]["avascular_zone"]["outline_mm"], dtype=float)
        ahead = np.roll(ring, -1, axis=0)
        cross = ring[:, 0] * ahead[:, 1] - ahead[:, 0] * ring[:, 1]
        centre = ((ring + ahead) * cross[:, None]).sum(axis=0) / (3.0 * cross.sum())
        of_zone.append(1000 * np.hypot(x - centre[0], y - centre[1]).min())
        of_fovea.append(1000 * np.hypot(x, y).min())
    print(f"{name}, {len(of_zone)} eyes: from the centre of the avascular zone {np.median(of_zone):.0f} um ({min(of_zone):.0f} to {max(of_zone):.0f}); from the fovea {np.median(of_fovea):.0f} ({min(of_fovea):.0f} to {max(of_fovea):.0f}); by eye {dict(zip(sys.argv[2:], np.round(of_zone).astype(int).tolist()))}", flush=True)

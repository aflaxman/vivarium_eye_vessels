"""The static noise of every slab of plex_3mm_matched along depth-less tissue: the levels of its two zones in the middle of the fovea, where the inner layers are
thin or missing, and beside it. A field without vessels on the layers of a grown eye (network files PREFIX), by the numbers of a settings file laid on the preset
that the package has:   noise_in_the_pit.py PREFIX SETTINGS.json"""
import json

from common import *

from vivarium_eye_vessels.octa import compose

nodes, segments, meta, grid = interchange.load(sys.argv[1])
own = presets.PRESETS["plex_3mm_matched"]
values = json.load(open(sys.argv[2]))
def laid(record, prefix):
    more = {k[len(prefix):]: v for k, v in values.items() if k.startswith(prefix) and "." not in k[len(prefix):]}
    return dataclasses.replace(record, **more)
device = dataclasses.replace(
    own,
    **{k: v for k, v in values.items() if "." not in k},
    slabs={name: laid(rule, f"slabs.{name}.") for name, rule in own.slabs.items()},
    noise=tuple(laid(zone, f"noise.{n}.") for n, zone in enumerate(own.noise)),
)
scene = sc.build_scene(nodes, segments, meta, surfaces.from_layer_grid(grid), device)
x, y = np.meshgrid(scene.grid.x_mm(), scene.grid.y_mm())
away = np.hypot(x, y)
inner = scene.zones[0].thickness_um
none = inner <= 0
print(f"{sys.argv[1]}: the inner zone has no thickness at {none.mean():.4f} of the A-scans, out to {away[none].max() if none.any() else 0:.3f} mm from the centre of the fovea")
fields = compose.zone_fields(scene, 1)
for where, mask in (("no inner tissue", none), ("beside it, within 0.06 mm of the edge", ~none & (away < (away[none].max() if none.any() else 0.1) + 0.06))):
    if not mask.any():
        continue
    row = {}
    for slab in scene.slabs:
        noise = compose.static_noise(scene, fields, slab, 1.0, 1.0, 1.0)
        row[slab] = (round(float(noise[mask].mean()), 4), round(float(noise[mask].std()), 4))
    print(f"  {where}: {int(mask.sum())} A-scans; mean and spread of the static noise, V:", row)

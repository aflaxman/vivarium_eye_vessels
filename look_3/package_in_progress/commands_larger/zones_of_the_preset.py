"""The two noise zones of plex_3mm_matched in the layers of eleven eyes (the layers of a field with side trees), with the outer zone begun at the top of the
deep slab (as it is) and at the end of the superficial slab (as it was): where the two zones overlap or leave tissue between them, how much of the outer zone
the deep slab holds, and what the static noise of every slab is. A field of 3 mm at the fovea without a vessel; no eye is grown."""
import dataclasses

import numpy as np


from vivarium_eye_vessels.octa import compose, presets
from vivarium_eye_vessels.octa.scene import build_scene
from vivarium_eye_vessels.octa.surfaces import from_layer_grid, slab_bounds
from vivarium_eye_vessels.retina import layers, plexus
from vivarium_eye_vessels.vnv import octa_measures as om

EYES = (6001, 11, 12, *range(2001, 2009))
now = presets.PRESETS["plex_3mm_matched"]
inner, outer = now.noise
was = dataclasses.replace(now, noise=(inner, dataclasses.replace(outer, top=inner.bottom)))
print("inner zone ends", inner.bottom, "outer begins", outer.top)


def surfaces_of(seed, half, step=0.02):
    model = layers.Layers(seed, plexus.eye_anatomy(seed), plexus.parameters(), layers.SIDE_TREE_LAYERS)
    x = y = np.round(-half + step * np.arange(int(round(2 * half / step)) + 1), 6)
    xx, yy = np.meshgrid(x, y)
    grid = {"x": x, "y": y, "z_ilm": np.zeros(xx.shape, np.float32)}
    grid.update({name: depth.astype(np.float32) for name, depth in model.boundaries(xx, yy).items()})
    return from_layer_grid(grid)


rings = [(0, 0.3), (0.3, 0.6), (0.6, 0.9), (0.9, 1.2), (1.2, 1.6), (1.6, 3.0), (3.0, 4.2)]
between, share, rows = {ring: [] for ring in rings}, {ring: [] for ring in rings}, []
zeros = {}
for seed in EYES:
    made = surfaces_of(seed, 3.1)
    at = np.linspace(-3.0, 3.0, 301)
    x, y = (v.ravel() for v in np.meshgrid(at, at))
    far = np.hypot(x, y)
    end = np.maximum(slab_bounds(made, inner, x, y)[1], 0.0)
    begins, bottom = (np.maximum(b, 0.0) for b in slab_bounds(made, outer, x, y))
    for ring in rings:
        some = (far >= ring[0]) & (far < ring[1])
        between[ring].append(np.quantile((begins - end)[some], [0, 0.05, 0.5, 0.95, 1.0]))
        share[ring].append(np.quantile(((bottom - begins) / (bottom - end))[some], [0.05, 0.5, 0.95]))
    nodes, segments, meta = om.empty_field(3.0)
    levels = {}
    for word, device in (("was", was), ("is", now)):
        scene = build_scene(nodes, segments, meta, surfaces_of(seed, 1.9), device)
        fields = compose.zone_fields(scene, 1)
        for slab in scene.slabs:
            noise = compose.static_noise(scene, fields, slab, 1.0, 1.0, 1.0)
            levels[word, slab] = (noise.mean(), noise.std(), (noise == 0).mean(), np.hypot(*np.meshgrid(scene.grid.x_mm(), scene.grid.y_mm())))
            zeros.setdefault((word, slab), []).append((noise.mean(), noise.std(), (noise == 0).mean()))
print("um from the end of the inner zone to the beginning of the outer one, by mm from the fovea: least, 5 %, median, 95 %, greatest, over the eyes (least of least, medians, greatest)")
for ring in rings:
    q = np.array(between[ring])
    print(f"  {ring}: {q[:, 0].min():.1f} .. {np.median(q[:, 1]):.1f} {np.median(q[:, 2]):.1f} {np.median(q[:, 3]):.1f} .. {q[:, 4].max():.1f}; the deep slab holds of a zone that begins at the end of the superficial slab {np.round(np.median(np.array(share[ring]), axis=0), 2)}")
print("static noise of a field without vessels, V: mean, spread, share of zeros; median of the eyes (least to greatest)")
for (word, slab), values in zeros.items():
    v = np.array(values)
    print(f"  {word:>3} {slab:>11}: mean {np.median(v[:, 0]):.4f} ({v[:, 0].min():.4f} to {v[:, 0].max():.4f}), spread {np.median(v[:, 1]):.4f}, zeros {np.median(v[:, 2]):.3f} ({v[:, 2].min():.3f} to {v[:, 2].max():.3f})")
print("white", now.display.white)

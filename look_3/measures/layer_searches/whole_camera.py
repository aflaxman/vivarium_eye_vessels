"""The camera as the package is to have it, from settings by their places in a preset ({"noise.0.bottom": ["IPL_INL", -5.0], ...}), and both pictures of a network from one scan."""
import dataclasses, json, os, sys, warnings
from pathlib import Path
SRC = os.environ.get("LOOK2_SRC", "/dev/shm/look2/src_g"); sys.path.insert(0, SRC); warnings.filterwarnings("ignore")
import numpy as np
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
assert acquire.__file__.startswith(SRC), acquire.__file__
sys.path.insert(1, str(Path(__file__).resolve().parent))


def camera_of(settings, events=0.0):
    q = presets.preset("plex_3mm_matched"); r = dataclasses.replace; slabs, noise, inner, top = dict(q.slabs), list(q.noise), {}, {}
    if hasattr(slabs["superficial"], "fade"):
        slabs["superficial"] = r(slabs["superficial"], fade=(0.0, 0.0, 1.0))
    for place, v in settings.items():
        v = tuple(v) if isinstance(v, list) else v; at = place.split(".")
        if at[0] == "slabs":
            slabs[at[1]] = r(slabs[at[1]], **{at[2]: v})
        elif at[0] == "noise":
            noise[int(at[1])] = r(noise[int(at[1])], **{at[2]: v})
        elif len(at) == 2:
            inner.setdefault(at[0], {})[at[1]] = v
        else:
            top[place] = v
    inner.setdefault("motion", {})["event_rate"] = events
    return presets.preset("plex_3mm_matched", **top, slabs=slabs, noise=tuple(noise), **{a: r(getattr(q, a), **d) for a, d in inner.items()})


def scene_of(net, cam):
    nd, sg, meta, grid = net; return scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), cam, tuple(float(v) for v in meta["field"]["centre"]))


def pictures(net, cam, seed, slabs=("superficial", "deep")):
    return acquire.acquire(scene_of(net, cam), seed, Acquisition(), slabs=slabs).images

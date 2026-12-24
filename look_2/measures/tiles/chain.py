"""One field of one eye, built by the port of the package and scanned by its own instrument, in
one process: numbers in, a picture out.

A setting is a flat dictionary:
  fine_tree_*, line_*, other parameters of the beds     as the package names them
  layer.NAME                                            a number of the layer model
  steep_low, steep_up, knee_um                          the law of the lumens of the drawn vessels
  dim, dim_low, dim_high                                 the share of the deeper beds and where it begins
  cam.NAME                                              a number of the preset (cam.display.white ...)
  flicker                                               1: the trial's flicker of thin vessels
"""
from __future__ import annotations

import dataclasses
import math
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
T = HERE.parent
sys.path.insert(0, str(HERE))
import build_field  # noqa: E402  (puts the port on the path)
from vivarium_eye_vessels.octa import acquire, compose, presets, randomise, scene, surfaces  # noqa: E402
from vivarium_eye_vessels.retina import capillaries, network, wiring  # noqa: E402

STATES: dict[str, tuple] = {}
REUSE, PLANS = False, {}
GROWN = capillaries._box_of_the_trees
GROWN_TREES = capillaries._grown_fine_trees


def _for_a_search(build):
    """The fine trees of an eye, with nothing said of the longest: a search builds with a halo
    that is smaller than the package allows."""
    made = GROWN_TREES(build)
    return dataclasses.replace(made, longest=min(made.longest, build.params["halo"]))


capillaries._grown_fine_trees = _for_a_search


def _near(build):
    x0, x1, y0, y1 = GROWN(build)
    u0, u1, v0, v1 = build.box
    return (max(x0, u0 - 0.6), min(x1, u1 + 0.6), max(y0, v0 - 0.6), min(y1, v1 + 0.6))


def steep(radius: np.ndarray, low: float, up: float, knee_um: float) -> np.ndarray:
    d = 2000.0 * radius
    out = np.where(d < knee_um, knee_um * (d / knee_um) ** low, knee_um * (np.maximum(d, 1e-6) / knee_um) ** up)
    out = np.maximum(out, np.minimum(d, 9.0))  # no thinner than a capillary
    out = np.minimum(out, np.maximum(d, 90.0))  # the trunks keep their lumens
    return np.where(np.isfinite(radius), out / 2000.0, radius)


def wound(state, nodes, um: float, lengths: tuple[float, float], from_rim: float = 0.30):
    """The node table with every node displaced by two smooth noises of the tissue (``um``, root mean
    square, along x and along y), fading to nothing at the avascular zone and at the nerve head: the
    larger vessels wind. A map of the plane: what does not cross before does not cross after."""
    from vivarium_eye_vessels.retina import layers as layers_, tissue

    key = tissue.seed_key(int(state["seed"]))
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    xy = np.column_stack([x, y])
    ux, uy = (tissue.noise(xy, tissue.waves(key, tissue.STREAMS[name], lengths, component=7)) for name in ("warp_x", "warp_y"))
    model = capillaries.eye_layers(state, None)
    beyond = np.hypot(x, y) - model.zone_radius(np.arctan2(y, x))
    disc = np.asarray(state["anat"]["disc"], dtype=float)
    off = np.hypot(x - disc[0], y - disc[1]) - float(state["anat"]["disc_radius"])
    t = np.clip(np.minimum(beyond, off) / from_rim, 0.0, 1.0)
    much = 1e-3 * um * t * t * (3.0 - 2.0 * t)
    made = nodes.copy()
    made.attrs = dict(nodes.attrs)
    made["x"], made["y"] = x + much * ux, y + much * uy
    return made


def built(eye: str, s: dict, side: float = 3.0, whole: bool = False, centre: tuple[float, float] = (0.0, 0.0)):
    if eye not in STATES:
        state = build_field.state_of(eye)
        STATES[eye] = (state, network.vessel_network(state, int(state["seed"])))
    state, nodes = STATES[eye]
    if s.get("steep_low", 1.0) != 1.0 or s.get("steep_up", 1.0) != 1.0:
        changed = nodes.copy()
        changed.attrs = dict(nodes.attrs)
        changed["radius"] = steep(nodes["radius"].to_numpy(), s.get("steep_low", 1.0), s.get("steep_up", 1.0), s.get("knee_um", 28.0))
        nodes = changed
    if s.get("wind_um", 0.0) > 0.0:
        nodes = wound(state, nodes, float(s["wind_um"]), tuple(s.get("wind_lengths", (0.28, 0.70))))
    from vivarium_eye_vessels.retina import bed_params

    params = {k: v for k, v in s.items() if k in bed_params.PARAMS}
    params.setdefault("fine_trees", 1)
    if "keep_um" not in params:
        params["keep_um"] = (s.get("keep", 18.0), s.get("keep", 18.0))
    layer = {k[6:]: v for k, v in s.items() if k.startswith("layer.")}
    capillaries._box_of_the_trees = GROWN if whole else _near
    layers = capillaries.eye_layers(state, layer or None)
    if s.get("trim", 0):
        import trim

        wiring.TRIAL_TRIM = lambda *a: trim.trimmed(
            *a, apart=float(s.get("trim_apart", 0.12)), turn=float(s.get("trim_turn", 65.0)), twin=float(s.get("trim_twin", 0.13)), within=float(s.get("trim_within", 3.2))
        )
    else:
        wiring.TRIAL_TRIM = None
    wiring.TRIAL_TAPER = (float(s["taper_um"]), float(s.get("taper_um_per_mm", 35.0))) if "taper_um" in s else None
    wiring.TRIAL_EASE = float(s.get("ease_um_per_mm", 0.0))
    wiring.TRIAL_POWER, wiring.TRIAL_STEPS = float(s.get("width_power", 1.0)), float(s.get("width_steps", 0.0))
    wiring.TRIAL_RIM = (float(s["rim_um"]), float(s.get("rim_um_per_mm", 55.0))) if "rim_um" in s else None
    if REUSE:
        # the trees of an eye are grown once for all settings that they do not read
        import copy
        import json

        key = (eye, whole, json.dumps({k: v for k, v in sorted(s.items()) if not k.startswith(("line_", "cam.", "flick", "strands", "dim"))}))
        if key not in PLANS:
            for old in [k for k in PLANS if k[0] == eye]:
                del PLANS[old]
            PLANS[key] = wiring.eye_plan(state, nodes, capillaries.parameters(params), layers)
        plan = copy.copy(PLANS[key])
        plan.params = capillaries.parameters(params)
        return capillaries.network(state, nodes, centre, side, params, plan=plan)
    plan = wiring.eye_plan(state, nodes, capillaries.parameters(params), layers)
    return capillaries.network(state, nodes, centre, side, params, plan=plan)


def dimmed(made, share: float, low: float, high: float):
    """The pieces of the deeper beds with the speed at which the preset sees ``share`` of them."""
    nodes, seg, meta, grid = made
    if share >= 0.999:
        return seg
    below = np.isin(seg["bed"].to_numpy(), (2, 3, 4))
    um = 2000.0 * seg["radius"].to_numpy()
    column = np.maximum(1.0 - 1.8 / np.maximum(um, 2.0), 0.3) ** 2
    speed = seg["speed"].to_numpy().copy()
    xy = nodes[["x", "y"]].to_numpy()
    mid = 0.5 * (xy[seg["a"].to_numpy()] + xy[seg["b"].to_numpy()])
    line = np.asarray(meta["avascular_zone"]["outline_mm"], dtype=float)
    d, _ = cKDTree(line).query(mid)
    of = share * (np.clip((d - low) / max(high - low, 1e-6), 0.0, 1.0) if high > 0 else 1.0)
    speed[below] = (-np.log(1.0 - np.broadcast_to(of, speed.shape)[below]) * 1.3 / 7.0) * column[below]
    return seg.assign(speed=speed, flow=speed * math.pi * seg["radius"].to_numpy() ** 2)


def uneven_strands(made, seg, spread: float):
    """Every capillary between two junctions with a signal of its own: exp(-spread e) of what it had, e an
    exponential number of its strand; by the speed at which the preset sees that share."""
    if spread <= 0:
        return seg
    from vivarium_eye_vessels.retina import tissue

    thin = np.isin(seg["role"].to_numpy(), (7, 9, 10, 11))
    um = 2000.0 * seg["radius"].to_numpy()
    column = np.maximum(1.0 - 1.8 / np.maximum(um, 2.0), 0.3) ** 2
    speed = seg["speed"].to_numpy().copy()
    has = np.where(np.isfinite(speed), 1.0 - np.exp(-7.0 / 1.3 * np.where(np.isfinite(speed), speed, 0.0) / column), 0.999)
    u = tissue.hash01(np.uint64(12345), 777, seg["strand"].to_numpy().astype(np.int64), any_stream=True)
    own = np.exp(-spread * -np.log(np.clip(1.0 - u, 1e-6, 1.0)))
    of = np.clip(has * own, 0.02, 0.999)
    speed[thin] = (-np.log(1.0 - of) * 1.3 / 7.0 * column)[thin]
    return seg.assign(speed=speed, flow=speed * math.pi * seg["radius"].to_numpy() ** 2)


def faded(made, fade: float):
    """The pieces with the speed at which the preset sees what a fading below the inner plexiform
    layer leaves of them: all in the inner half of that layer, 1 - ``fade`` from 0.85 of it on."""
    nodes, seg, meta, grid = made
    s = surfaces.from_layer_grid(grid)
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    mid = 0.5 * (xyz[seg["a"].to_numpy()] + xyz[seg["b"].to_numpy()])
    top, bottom = (s.boundary(name, mid[:, 0], mid[:, 1]) for name in ("GCL_IPL", "IPL_INL"))
    t = (1000.0 * mid[:, 2] - top) / np.maximum(bottom - top, 1.0)
    of = 1.0 - fade * np.clip((t - 0.5) / 0.35, 0.0, 1.0)
    um = 2000.0 * seg["radius"].to_numpy()
    column = np.maximum(1.0 - 1.8 / np.maximum(um, 2.0), 0.3) ** 2
    speed = seg["speed"].to_numpy().copy()
    less = of < 0.999
    speed[less] = (-np.log(1.0 - of[less]) * 1.3 / 7.0) * column[less]
    return seg.assign(speed=speed, flow=speed * math.pi * seg["radius"].to_numpy() ** 2)


def camera(s: dict) -> presets.Preset:
    base = presets.preset("plex_3mm")
    given = {k[4:]: v for k, v in s.items() if k.startswith("cam.") and k not in ("cam.cap", "cam.streak", "cam.streak_px", "cam.streak_across", "cam.wide_share", "cam.wide_um")}
    fields, noise, display = {}, list(base.noise), base.display
    for name, value in given.items():
        value = tuple(value) if isinstance(value, list) else value
        if name.startswith("display."):
            display = dataclasses.replace(display, **{name[8:]: value})
        elif name.startswith("noise."):
            _, number, entry = name.split(".")
            noise[int(number)] = dataclasses.replace(noise[int(number)], **{entry: value})
        else:
            fields[name] = value
    return presets.preset("plex_3mm", noise=tuple(noise), display=display, **fields)


PROJECT, MERGED, PROCESSED = acquire.project, acquire.merged, acquire.processed
ZONE_FIELDS = compose.zone_fields


def with_streaks(share: float, long_px: float, across_px: float = 0.35) -> None:
    """The static noise with a part of it drawn out along the rows: ``share`` of its variance is
    correlated over ``long_px`` along a row and hardly from row to row."""
    from scipy import ndimage
    from scipy.special import ndtr, ndtri

    def fields(scene_, seed):
        out = []
        for k, one in enumerate(ZONE_FIELDS(scene_, seed)):
            draw = np.random.default_rng([seed, 8888, k]).standard_normal(one.shape)
            along = ndimage.gaussian_filter(draw, (across_px, long_px), mode="wrap")
            along /= along.std()
            z = math.sqrt(1.0 - share) * ndtri(one) + math.sqrt(share) * along
            out.append(np.clip(ndtr(z), 1e-12, 1.0 - 1e-12))
        return tuple(out)

    compose.zone_fields = fields if share > 0 else ZONE_FIELDS


def with_cap(cap: float, wide_share: float = 0.0, wide_um: float = 60.0) -> None:
    """The local background of a display taken of a picture in which nothing is brighter than
    ``cap`` (in V): a wide vessel does not take its own brightness away. 0: as the package has it.
    ``wide_share`` of the mean over ``wide_um`` is taken away as well."""
    from scipy import ndimage

    def processed(picture_v, display, processing, pitch_um):
        amount, sigma_um = display.local_background
        picture = np.asarray(picture_v, dtype=np.float64)
        around = ndimage.gaussian_filter(np.minimum(picture, cap), sigma_um / pitch_um, mode="nearest")
        if wide_share > 0:
            around = around + wide_share / amount * ndimage.gaussian_filter(np.minimum(picture, cap), wide_um / pitch_um, mode="nearest")
        return np.maximum(picture - amount * processing * around, 0.0)

    acquire.processed = processed if cap > 0 else PROCESSED


FLICKER = {"law": "cells", "looks_0": 1.0, "power": 1.7, "sigma_px": 0.72, "left": 0.2, "soft": 0.6, "fast_blur": 0.061, "slow_share": 0.0, "slow_px": 3.0, "gain": 0.0, "gain_px": 3.0, "gain_0": 1.0}


def with_flicker(on: bool, given: dict | None = None) -> None:
    acquire.project, acquire.merged = PROJECT, MERGED
    if not on:
        return
    from scipy import ndimage
    from scipy.special import ndtri

    f = {**FLICKER, **(given or {})}

    def lit(sampled, seed, volume):
        signal = sampled.signal
        draw = np.random.default_rng([seed, 7777, volume]).standard_normal(signal.shape[1:])
        field = ndimage.gaussian_filter(draw, f["sigma_px"], mode="wrap")
        field /= field.std()
        if f["slow_share"] > 0:  # a part of the variance runs over a longer stretch
            slow = ndimage.gaussian_filter(np.random.default_rng([seed, 7778, volume]).standard_normal(draw.shape), f["slow_px"], mode="wrap")
            field = np.sqrt(1.0 - f["slow_share"]) * field + np.sqrt(f["slow_share"]) * slow / slow.std()
        column = ndimage.uniform_filter1d(sampled.lumen * sampled.looks, 5, axis=0, mode="constant") * 5.0
        column = ndimage.maximum_filter(column, size=(1, 3, 3))
        with np.errstate(under="ignore"):
            empty = np.exp(-((column / f["looks_0"]) ** f["power"]))
        level = ndtri(1.0 - np.clip(empty, 1e-6, 0.95))
        hole = np.clip((field[None] - level) / f["soft"] + 0.5, 0.0, 1.0)
        if f["gain"] > 0:  # thin vessels brighten and dim along their course
            slow = ndimage.gaussian_filter(np.random.default_rng([seed, 7779, volume]).standard_normal(draw.shape), f["gain_px"], mode="wrap")
            slow /= slow.std()
            with np.errstate(under="ignore"):
                thin = np.exp(-((column / f["gain_0"]) ** 2))
            signal = signal * np.exp(f["gain"] * thin * (slow[None] - 0.5 * f["gain"]))
            signal = np.minimum(signal, 1.0)
        return sampled._replace(signal=(signal * (1.0 - (1.0 - f["left"]) * hole)).astype(np.float32))

    def project(scene_, sampled, seed, volume, *rest, **given):
        return PROJECT(scene_, lit(sampled, seed, volume), seed, volume, *rest, **given)

    def merged(volumes, smooth_px):
        share = f["fast_blur"]
        return ndimage.convolve1d(MERGED(volumes, smooth_px), [share, 1.0 - 2.0 * share, share], axis=1, mode="nearest")

    acquire.project, acquire.merged = project, merged


PLAN = acquire.motion.plan


def with_drift(step_um: float, back: float = 0.02, even: float = 0.0, along: float = 1.0) -> None:
    """The eye drifts between the lines of a scan: every line lies aside of the one before by a step (``step_um`` um, root mean square,
    across the lines and ``along`` times as much along them), the steps evened over ``even`` lines, pulled back by ``back`` a line."""
    from scipy import ndimage

    def plan(preset, seed, volume, *rest, **given):
        made = PLAN(preset, seed, volume, *rest, **given)
        lines = made.offset_um.shape[0]
        rng = np.random.default_rng([seed, 9999, volume])
        off = np.zeros((lines, 2))
        for axis in (0, 1):
            g = rng.standard_normal(lines)
            if even > 0:
                g = ndimage.gaussian_filter1d(g, even, mode="wrap"); g /= g.std()
            here = np.zeros(lines)
            for k in range(1, lines):
                here[k] = (1.0 - back) * here[k - 1] + step_um * g[k]
            off[:, axis] = here - here.mean()
        off[:, volume] *= along  # volume 0 scans fast along x
        fields = {name: getattr(made, name) for name in made.__dataclass_fields__} if hasattr(made, "__dataclass_fields__") else made._asdict()
        fields["offset_um"] = made.offset_um + off
        return type(made)(**fields)

    acquire.motion.plan = plan if step_um > 0 else PLAN


def scanned(made, s: dict, seed: int, slab: str = "superficial") -> np.ndarray:
    nodes, seg, meta, grid = made
    if "fade" in s:
        seg = faded(made, float(s["fade"]))
    else:
        seg = dimmed(made, float(s.get("dim", 1.0)), float(s.get("dim_low", 0.0)), float(s.get("dim_high", 0.0)))
    seg = uneven_strands(made, seg, float(s.get("strands", 0.0)))
    preset = camera(s)
    with_flicker(bool(s.get("flicker", 0)), {k[6:]: v for k, v in s.items() if k.startswith("flick.")})
    with_drift(float(s.get("drift.step_um", 0.0)), float(s.get("drift.back", 0.02)), float(s.get("drift.even", 0.0)), float(s.get("drift.along", 1.0)))
    with_cap(float(s.get("cam.cap", 0.0)), float(s.get("cam.wide_share", 0.0)), float(s.get("cam.wide_um", 60.0)))
    with_streaks(float(s.get("cam.streak", 0.0)), float(s.get("cam.streak_px", 9.0)), float(s.get("cam.streak_across", 0.35)))
    one = scene.build_scene(nodes, seg, meta, surfaces.from_layer_grid(grid), preset, tuple(float(v) for v in meta["field"]["centre"]))
    shot = acquire.acquire(one, seed, randomise.draw(preset, seed, amount=0.0), slabs=[slab])
    return np.asarray(shot.images[slab])


VIA = 512  # pixels of the panel of an article through which an export goes; 0: straight to 300


def as_print(image: np.ndarray) -> np.ndarray:
    big = Image.fromarray(image).convert("L").resize((1024, 1024), Image.BICUBIC)
    if VIA:
        big = big.resize((VIA, VIA), Image.BICUBIC)
    return np.asarray(big.resize((300, 300), Image.LANCZOS))


def variants(eye: str, s: dict, changes: dict[str, dict], out: str, seed: int = 11) -> None:
    """One network under several cameras: OUT_<name>.png for every change."""
    made = built(eye, s)
    for name, change in changes.items():
        Image.fromarray(as_print(scanned(made, {**s, **change}, seed))).save(f"{out}_{name}.png")


if __name__ == "__main__":
    import json
    import resource

    eye, given, out = sys.argv[1], json.loads(Path(sys.argv[2]).read_text()), sys.argv[3]
    t = time.time()
    made = built(eye, given)
    t1 = time.time()
    image = scanned(made, given, int(sys.argv[4]) if len(sys.argv) > 4 else 11)
    Image.fromarray(as_print(image)).save(out)
    print(f"built {t1 - t:.1f} s, scanned {time.time() - t1:.1f} s, {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB")

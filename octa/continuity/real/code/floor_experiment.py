"""Experiment: does a floor like the real one, put under the chain's own pictures, make them as broken
and open as real pictures are? (Candidate mechanism a: speckle, noise and display alone.)

The chain's slabs before the display (`work/renders/<device>/<net>__s1__linear.npz`) get a floor
field and go through the chain's own display again. Nothing of the network and nothing of the
chain's signal is changed.

    floor field g = level x white x G, G a gamma variable of mean 1 and shape k, independent per pixel
    how = "max":  slab' = max(slab, g)      (the form the chain has, with a higher level)
    how = "add":  slab' = slab + g

    python floor_experiment.py fit DEVICE     the level and the shape that give the real floor level and the
                                              real grain of the floor (medians of the real ring), per slab,
                                              searched on two networks -> out/floor_fit__DEVICE.json
    python floor_experiment.py apply DEVICE   all networks with the fitted floor, measured as every picture
                                              -> out/measured__floored__DEVICE.jsonl
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chain
import cont_measures as cm
import pictures as pc
import run_measure as rm

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "out"
RENDERS = HERE / "work" / "renders"
rd = pc.rd
REAL = {"triton_3mm": "triton_3mm", "plex_3mm": "plex_3mm", "angiovue_3mm": "rose1"}
FIT_NETS = ("lobules_6001_3", "sprouts_6001_3")
LEVELS = (0.03, 0.05, 0.08, 0.11, 0.14, 0.17, 0.20, 0.24, 0.28, 0.33)
SHAPES = (1.0, 2.0, 4.0, 8.0, 16.0)


def targets(device: str) -> dict:
    rows = [json.loads(line) for line in (OUT / f"measured__real__{REAL[device]}.jsonl").read_text().splitlines()]
    out = {}
    for slab in ("superficial", "deep"):
        pick = [r for r in rows if r["slab"] == slab and r.get("tile") is None]
        out[slab] = {k: float(np.median([r[k] for r in pick])) for k in ("floor_level", "floor_grain", "black_share")}
    return out


def floored(linear: dict, white: float, device: str, settings: dict, seed: int) -> dict:
    """Pictures of the slabs with the floor of `settings` = {slab: (level, shape, how)}."""
    preset = chain.PRESETS[device]
    out = {}
    for n, slab in enumerate(sorted(linear)):
        level, shape, how = settings.get(slab, settings["superficial"])
        rng = np.random.default_rng([seed, n, 77])
        g = level * white * rng.gamma(shape, 1.0 / shape, linear[slab].shape)
        out[slab] = np.maximum(linear[slab], g) if how == "max" else linear[slab] + g
    pictures, _ = chain.display(out, preset)
    return pictures


def load_linear(device: str, net: str) -> tuple[dict, float]:
    z = np.load(RENDERS / device / f"{net}__s1__linear.npz")
    return {k: z[k].astype(np.float64) for k in z.files if k != "white"}, float(z["white"])


def fit(device: str) -> None:
    um = rd.UM[device]
    goal = targets(device)
    table = []
    data = {net: load_linear(device, net) for net in FIT_NETS}
    for how in ("max", "add"):
        for level in LEVELS:
            for shape in SHAPES:
                found = {"superficial": [], "deep": []}
                for net, (linear, white) in data.items():
                    pictures = floored(linear, white, device, {"superficial": (level, shape, how), "deep": (level, shape, how)}, 1)
                    reg = pc.regions(pictures["superficial"], um, device)
                    for slab in ("superficial", "deep"):
                        f = cm.floor(pictures[slab].astype(float), reg["ring"], cm.white(pictures[slab].astype(float)), um)
                        found[slab].append((f["floor_level"], f["floor_grain"], f["black_share"]))
                row = {"how": how, "level": level, "shape": shape}
                for slab in ("superficial", "deep"):
                    lv, gr, bl = np.mean(found[slab], axis=0)
                    row[slab] = {"floor_level": float(lv), "floor_grain": float(gr), "black_share": float(bl), "miss": float(abs(lv - goal[slab]["floor_level"]) / 0.02 + abs(gr - goal[slab]["floor_grain"]) / 0.005)}
                table.append(row)
    best = {}
    for slab in ("superficial", "deep"):
        for how in ("max", "add"):
            pick = min((r for r in table if r["how"] == how), key=lambda r: r[slab]["miss"])
            best[f"{slab}/{how}"] = {"level": pick["level"], "shape": pick["shape"], **pick[slab]}
    (OUT / f"floor_fit__{device}.json").write_text(json.dumps({"device": device, "real_medians": goal, "fitted_on": list(FIT_NETS), "best": best, "table": table}, indent=1) + "\n")
    print(device, "real:", goal)
    for k, v in best.items():
        print("  ", k, v)


def apply(device: str) -> None:
    um = rd.UM[device]
    fit_result = json.loads((OUT / f"floor_fit__{device}.json").read_text())["best"]
    path = OUT / f"measured__floored__{device}.jsonl"
    done = rm.done_keys(path)
    nets = sorted(p.name.split("__")[0] for p in (RENDERS / device).glob("*__s1__linear.npz"))
    start = time.time()
    with path.open("a") as handle:
        for how in ("max", "add"):
            settings = {slab: (fit_result[f"{slab}/{how}"]["level"], fit_result[f"{slab}/{how}"]["shape"], how) for slab in ("superficial", "deep")}
            for n, net in enumerate(nets):
                key = f"{net}/{how}"
                if key in done:
                    continue
                linear, white = load_linear(device, net)
                pictures = floored({k: linear[k] for k in ("superficial", "deep")}, white, device, settings, 1)
                results, reg = rm.measure_scan({k: v.astype(np.float32) for k, v in pictures.items()}, um, device)
                base = {"source": "rendered+floor", "set": net.split("_")[0], "device": device, "net": net, "seed": "s1", "floor": how, "settings": {k: list(v) for k, v in settings.items()}}
                for slab, m in results.items():
                    rm.write(handle, slab=slab, key=key, tile=None, **base, **m)
                if device == "angiovue_3mm":
                    for tile, cut in rm.region_tiles(pictures["superficial"].astype(float), reg["zone_row"], reg["zone_col"]).items():
                        rm.write(handle, slab="superficial", key=f"{key}/{tile}", tile="fovea" if tile == "fovea" else "beside", **base, **rm.measure_whole(cut, um))
                if n % 6 == 0:
                    print(f"floored {device} {how}: {n + 1} of {len(nets)}, {time.time() - start:.0f} s", flush=True)
    print(f"floored {device}: done, {time.time() - start:.0f} s")


# (name, how, level, shape, CV of an extra speckle that multiplies the slab pixel by pixel before the display)
GRID = (
    ("speckle_0.2", "max", 0.0, 1.0, 0.2),
    ("speckle_0.35", "max", 0.0, 1.0, 0.35),
    ("max_0.14", "max", 0.14, 1.0, 0.0),
    ("add_0.14", "add", 0.14, 1.0, 0.0),
)
GRID_EYES = ("6001", "6002", "6003", "6004")  # lobules and sprouts of four eyes: eight networks (for time)


def grid(device: str) -> None:
    """A second form of the experiment, made after the first: the fit above lands on the smallest floor
    it may choose, because the chain's own floor level is already at the real one, and that floor
    changes almost nothing. Here a few floors and speckles of stated size are put on every network,
    whatever they do to the floor level, and each picture is measured as every picture is:
    -> out/measured__floorgrid__DEVICE.jsonl (key <network>/<name of the setting>). The grain of the
    floor and the beading that each setting gives are read from the same file."""
    um = rd.UM[device]
    path = OUT / f"measured__floorgrid__{device}.jsonl"
    done = rm.done_keys(path)
    if (HERE / "work" / f"SKIP_grid_{device}").exists():  # a way to leave a queued run out
        return
    nets = sorted(p.name.split("__")[0] for p in (RENDERS / device).glob("*__s1__linear.npz") if not p.name.startswith("units") and p.name.split("_")[1] in GRID_EYES)
    preset = chain.PRESETS[device]
    start = time.time()
    with path.open("a") as handle:
        for name, how, level, shape, extra_cv in GRID:
            for n, net in enumerate(nets):
                key = f"{net}/{name}"
                if key in done:
                    continue
                linear, white = load_linear(device, net)
                slabs = {}
                for i, slab in enumerate(("superficial", "deep")):
                    rng = np.random.default_rng([3, i, 91])
                    x = linear[slab]
                    if extra_cv > 0:
                        sd = np.sqrt(np.log(1.0 + extra_cv * extra_cv))
                        x = x * np.exp(sd * rng.standard_normal(x.shape) - 0.5 * sd * sd)
                    if level > 0:
                        g = level * white * rng.gamma(shape, 1.0 / shape, x.shape)
                        x = np.maximum(x, g) if how == "max" else x + g
                    slabs[slab] = x
                pictures, _ = chain.display(slabs, preset)
                results, reg = rm.measure_scan({k: v.astype(np.float32) for k, v in pictures.items()}, um, device)
                base = {"source": "rendered+floor", "set": net.split("_")[0], "device": device, "net": net, "seed": "s1", "setting": name}
                for slab, m in results.items():
                    img = pictures[slab].astype(float)
                    w = cm.white(img)
                    c = cm.crests(img, um, reg["ring"], w)
                    m.update(cm.beading(cm.strands(c["crest"], c["brightness"]), c["brightness"], w))
                    rm.write(handle, slab=slab, key=key, tile=None, **base, **m)
            print(f"floor grid {device} {name}: done, {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    {"fit": fit, "apply": apply, "grid": grid}[sys.argv[1]](sys.argv[2])

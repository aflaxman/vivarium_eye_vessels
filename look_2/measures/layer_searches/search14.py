"""Runs of a search over rules and camera by the package's code: python search14.py DESIGN.json FOLDER FIRST LAST WORKER WORKERS.  A run is one net of one eye with several cameras."""
import dataclasses, gc, importlib, json, pickle, sys, time, traceback, warnings
from pathlib import Path
import os
SRC = os.environ.get("LOOK2_SRC", "/dev/shm/look2/src")
sys.path.insert(0, SRC)
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import bed_params, capillaries, network
sys.path.insert(1, str(Path(__file__).resolve().parent))
from numbers14 import as_print, numbers14
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
EYES = {}


def eye(e):
    if e not in EYES:
        p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"
        p = p if p.exists() else C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"
        s = pickle.loads(p.read_bytes()); s = s["state"] if isinstance(s, dict) and "state" in s else s[0] if isinstance(s, tuple) else s
        EYES[e] = (s, network.vessel_network(s, int(s["seed"])))
    return EYES[e]


def plain(of, c):
    how, centre, width, least, most = of
    v = centre + width * c if how == "lin" else centre * float(np.exp(width * c))
    return float(np.clip(v, least, most))


def drawn(design, k, camera):
    names = list(design["vary"]); z = np.clip(np.random.default_rng([14, k]).normal(size=len(names)), -1.8, 1.8); w = np.clip(np.random.default_rng([14, k, 7 + camera]).normal(size=len(names)), -1.8, 1.8)
    return {n: plain(design["vary"][n], w[i] if n.startswith("c:") else z[i]) for i, n in enumerate(names)}


def split(design, x):
    """The settings of a run as parameters of the beds, switches of the modules and places of the camera."""
    p, m, c = dict(design.get("params", {})), dict(design.get("mend", {})), dict(design.get("camera", {}))
    for n, v in x.items():
        kind, name = n.split(":", 1); into = {"p": p, "m": m, "c": c}[kind]; at = None
        if name.rsplit(".", 1)[-1].isdigit():
            name, at = name.rsplit(".", 1)
        if at is None:
            into[name] = v
        else:
            if name not in into:
                q = presets.preset("plex_3mm_matched")
                into[name] = list(bed_params.PARAMS[name]) if kind == "p" else list(getattr(getattr(q, name.split(".", 1)[0]), name.split(".", 1)[1])) if "." in name else list(getattr(q, name))
            into[name] = list(into[name]); into[name][int(at)] = v
    return {k: tuple(v) if isinstance(v, list) else v for k, v in p.items()}, m, c


def camera(changes):
    changes = dict(changes); border = changes.pop("border", None)
    q = presets.preset("plex_3mm_matched"); top, inner = {}, {"motion": {"event_rate": 0.0}}
    for k, v in changes.items():
        v = tuple(v) if isinstance(v, list) else v
        if k.startswith("noise.0."):
            inner.setdefault("noise", {})[k[8:]] = v
        elif "." in k:
            a, b = k.split(".", 1); inner.setdefault(a, {})[b] = v
        else:
            top[k] = v
    if border is not None:  # the static noise of the upper zone ends where the slab does
        inner.setdefault("noise", {})["bottom"] = ("IPL_INL", -border)
    for a, d in inner.items():
        top[a] = (dataclasses.replace(q.noise[0], **d), *q.noise[1:]) if a == "noise" else dataclasses.replace(getattr(q, a), **d)
    if border is not None:  # both slabs cut at the border of the inner plexiform and the inner nuclear layer, so many um above it
        slabs = dict(q.slabs); slabs["superficial"] = dataclasses.replace(slabs["superficial"], bottom=("IPL_INL", -border), fade=(0.0, 0.0, 1.0)); top["slabs"] = slabs
    return presets.preset("plex_3mm_matched", **top)


BASE = {}


def switched(m):
    for k in {**BASE, **m}:
        a, b = k.split("."); mod = importlib.import_module(f"vivarium_eye_vessels.retina.{a}"); BASE.setdefault(k, getattr(mod, b)); setattr(mod, b, m.get(k, BASE[k]))


def pictured(made, cam, seed):
    nd, seg, meta, grid = made
    one = scene.build_scene(nd, seg, meta, surfaces.from_layer_grid(grid), cam, tuple(float(v) for v in meta["field"]["centre"]))
    return acquire.acquire(one, seed, Acquisition(), slabs=("superficial",)).images["superficial"]


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); folder = Path(sys.argv[2]); folder.mkdir(exist_ok=True)
    first, last, worker, workers = (int(v) for v in sys.argv[3:7]); cameras = design.get("cameras", 3)
    for k in range(first, last):
        if k % workers != worker or (folder / f"{k}_0.json").exists():
            continue
        e, began = design["eyes"][(k // workers + worker) % len(design["eyes"])], time.time()
        try:
            for j in range(cameras):
                x = drawn(design, k, j); p, m, c = split(design, x)
                if j == 0:
                    switched(m); state, nodes = eye(e); made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); built = time.time() - began
                pic = as_print(pictured(made, camera(c), 1000 + 10 * k + j)); Image.fromarray(pic).save(folder / f"{k}_{j}.png")
                (folder / f"{k}_{j}.json").write_text(json.dumps({"eye": e, "k": k, "x": x, "numbers": numbers14(pic, f"{worker}"), "seconds": round(time.time() - began, 1), "built": round(built, 1)}))
        except Exception:  # noqa: BLE001
            (folder / f"{k}.failed.txt").write_text(traceback.format_exc()[-1500:])
        gc.collect()

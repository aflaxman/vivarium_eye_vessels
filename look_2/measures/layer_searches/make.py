"""Fields and pictures by the package itself, with switches: python make.py VARIANTS.json EYE,EYE OUT [SEED,SEED]
A variant: {"mend": {"lines.MEND_FEET": 1}, "params": {beds}, "layers": {...}, "camera": {place: value}}.  Pictures: OUT/<variant>_<eye>_<seed>.png (the export of the superficial slab, nominal, with the drift, no events)."""
import dataclasses, importlib, json, os, pickle, sys, time, warnings
from pathlib import Path
SRC = os.environ.get("LOOK2_SRC", "/dev/shm/look2/src")
sys.path.insert(0, SRC)
warnings.filterwarnings("ignore")
import numpy as np
from PIL import Image
from vivarium_eye_vessels.octa import acquire, presets, scene, surfaces
from vivarium_eye_vessels.octa.randomise import Acquisition
from vivarium_eye_vessels.retina import capillaries, network, wiring
C = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look")
EYES = {}


def eye(e):
    if e not in EYES:
        p = C / "look3_my" / "eyes" / f"eye_{e}.pkl"
        if not p.exists():
            p = C / "slice_b_kit" / "reference" / f"eye_{e}.pkl"
        state = pickle.loads(p.read_bytes())
        state = state["state"] if isinstance(state, dict) and "state" in state else state[0] if isinstance(state, tuple) else state
        EYES[e] = (state, network.vessel_network(state, int(state["seed"])))
    return EYES[e]


def camera(changes):
    p = presets.preset("plex_3mm_matched"); top, inner = {}, {}
    for k, v in changes.items():
        v = tuple(v) if isinstance(v, list) else v
        if "." in k:
            a, b = k.split(".", 1); inner.setdefault(a, {})[b] = v
        else:
            top[k] = v
    inner.setdefault("motion", {})["event_rate"] = 0.0
    for a, d in inner.items():
        top[a] = dataclasses.replace(getattr(p, a), **d)
    return presets.preset("plex_3mm_matched", **top)


variants, eyes, out = json.loads(Path(sys.argv[1]).read_text()), sys.argv[2].split(","), Path(sys.argv[3])
seeds = sys.argv[4].split(",") if len(sys.argv) > 4 else ["77"]
out.mkdir(parents=True, exist_ok=True); nets = Path("/dev/shm/look2/nets"); nets.mkdir(exist_ok=True)
BASE = {}
for name, v in variants.items():
    for k, x in {**BASE, **v.get("mend", {})}.items():
        m, a = k.split("."); mod = importlib.import_module(f"vivarium_eye_vessels.retina.{m}")
        BASE.setdefault(k, getattr(mod, a)); setattr(mod, a, v.get("mend", {}).get(k, BASE[k]))
    for e in eyes:
        t = time.time(); state, nodes = eye(e); keep = nets / f"{out.name}_{name}_{e}.pkl"
        if keep.exists():
            made = pickle.loads(keep.read_bytes())
        else:
            made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **{k: tuple(x) if isinstance(x, list) else x for k, x in v.get("params", {}).items()}})
            keep.write_bytes(pickle.dumps(made, protocol=5))
        nd, seg, meta, grid = made; t1 = time.time()
        one = scene.build_scene(nd, seg, meta, surfaces.from_layer_grid(grid), camera(v.get("camera", {})), tuple(float(c) for c in meta["field"]["centre"]))
        for q in seeds:
            Image.fromarray(acquire.acquire(one, int(q), Acquisition(), slabs=("superficial",)).images["superficial"]).save(out / f"{name}_{e}_{q}.png")
        long = np.hypot(*(nd[["x", "y"]].to_numpy()[seg["b"]] - nd[["x", "y"]].to_numpy()[seg["a"]]).T); role = seg["role"].to_numpy(); lum = 2000 * seg["radius"].to_numpy()
        dr = role <= 1
        print(f"{name:18s} {e:5s} {len(seg):7d} pieces | drawn mm: >45 {long[dr & (lum > 45)].sum():5.1f} 35-45 {long[dr & (lum > 35) & (lum <= 45)].sum():5.1f} 25-35 {long[dr & (lum > 25) & (lum <= 35)].sum():5.1f} <25 {long[dr & (lum <= 25)].sum():5.1f} | trees {long[(role == 2) | (role == 3)].sum():6.1f} | bed 1 {long[(seg['bed'] == 1) & (role >= 7)].sum():6.1f} | {t1 - t:.0f} + {time.time() - t1:.0f} s", flush=True)

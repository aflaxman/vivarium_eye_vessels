"""Random settings of the camera on saved whole fields: python cs_runs.py DESIGN.json NETS_FOLDER PREFIX OUT FIRST LAST WORKER WORKERS   -> OUT/rK_EYE.png and _deep.png, rK_EYE.x.txt"""
import json, os, sys, pickle, gc
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_u"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L]
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import camera_of, pictures
from numbers14 import as_print
from fit14_parts import plain
from vivarium_eye_vessels.octa import acquire as _acquire


def camera_places(x):
    """The places of the camera from the settings of a run."""
    d = {}
    if "white" in x: d["display.white"] = x["white"]
    if "local" in x: d["display.local_background"] = [x["local"], x["local_um"]]
    if "wide" in x: d["display.background_wide"] = [x["wide"], x["wide_um"]]
    if "n0_g" in x: d["noise.0.scale_per_um"] = x["n0_g"]; d["noise.0.scale"] = x["n0_28"] / (1 + 28 * x["n0_g"]); d["noise.0.offset"] = x["n0_off"]
    if "n1_g" in x: d["noise.1.scale_per_um"] = x["n1_g"]; d["noise.1.scale"] = x["n1_30"] / (1 + 30 * x["n1_g"]); d["noise.1.offset"] = x["n1_off"]; d["noise.1.corr_fast_px"] = x["n1_fast"]; d["noise.1.corr_slow_px"] = x["n1_slow"]; d["slabs.deep.gain"] = x["deep_gain"]
    if "residue" in x: d["removal_residue"] = x["residue"]
    if "top" in x: d["slabs.deep.top"] = ["ZEISS_IPL", -x["top"]]; d["noise.1.top"] = ["ZEISS_IPL", -x["top"]]
    return {k: float(v) if not isinstance(v, list) else [q if isinstance(q, str) else float(q) for q in v] for k, v in d.items()}


def base_camera():
    b = json.loads((Path(L).parent / "package_v2/instrument_3/trial/settings_2.json").read_text()); b.update(json.loads(Path(os.environ.get("CAMERA", "/dev/shm/look2/final1_camera.json")).read_text())); return b


def drawn(design, k):
    names = list(design["vary"]); z = np.zeros(len(names)) if k < len(design["eyes"]) else np.clip(np.random.default_rng([31, k]).normal(size=len(names)), -1.7, 1.7); return {n: plain(design["vary"][n], v) for n, v in zip(names, z)}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); nets, prefix, out, first, last, worker, workers = Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]); out.mkdir(exist_ok=True); kept = {}
    todo = sorted((k for k in range(first, last + 1) if k % workers == worker), key=lambda k: (k % len(design["eyes"]), k))
    for k in todo:
        e = design["eyes"][k % len(design["eyes"])]; f = out / f"r{k}_{e}.png"
        if f.with_name(f.stem + "_deep.png").exists(): continue
        if e not in kept: kept.clear(); gc.collect(); kept[e] = pickle.load(open(nets / f"{prefix}_{e}.pkl", "rb"))
        x = drawn(design, k); _acquire.LOSS = x.get("loss", float(os.environ.get("LOSS", "0"))); pics = pictures(kept[e], camera_of({**base_camera(), **camera_places(x)}), 7000 + int(e)); f.with_suffix(".x.txt").write_text(json.dumps(x))
        Image.fromarray(as_print(pics["superficial"])).save(f); Image.fromarray(as_print(pics["deep"])).save(f.with_name(f.stem + "_deep.png")); print(k, e, flush=True)

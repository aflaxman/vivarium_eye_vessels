"""Random settings of the deep picture's camera on saved whole fields: python vs_runs.py DESIGN.json NETS PREFIX OUT FIRST LAST WORKER WORKERS -> OUT/rK_EYE_deep.png and OUT/rK_EYE.json (settings and numbers)"""
import json, os, sys, pickle, gc, time, warnings; warnings.filterwarnings("ignore")
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_x"; L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, "/dev/shm/look2"]
from pathlib import Path
import numpy as np
from PIL import Image
from whole_camera import camera_of, pictures
from numbers14 import as_print
from fit14_parts import plain
from vivarium_eye_vessels.octa import acquire as _a
from deep_search import numbers
from cs_fit2 import rings
from deep_more import more
from veil_score import veil, dark, get
BASE = json.loads((Path(L).parent / "package_v2/instrument_3/trial/settings_2.json").read_text()); BASE.update(json.loads(Path(os.environ.get("CAMERA", "/dev/shm/look2/final2_camera.json")).read_text()))


def places(x):
    g, d = x["n1_g"], {}; d["noise.1.scale_per_um"] = g; d["noise.1.scale"] = x["n1_30"] / (1 + 30 * g); d["noise.1.offset"] = x["n1_off"]; d["slabs.deep.gain"] = x["gain"]
    if "fast" in x: d["noise.1.corr_fast_px"] = x["fast"]; d["noise.1.corr_slow_px"] = x["slow"]
    if "top" in x: d["slabs.deep.top"] = ["ZEISS_IPL", -x["top"]]; d["noise.1.top"] = ["ZEISS_IPL", -x["top"]]
    if "residue" in x: d["removal_residue"] = x["residue"]
    return d


def shot(net, x, seed, slabs=("deep",)):
    _a.LOSS = x["loss"]; _a.VEIL = (x["veil"], x["veil_px"], x["veil_c"], x.get("veil_pow", 1.0)); _a.VEIL_2 = (x.get("copy", 0.0), x.get("copy_px", 0.0), x.get("copy_c", 0.0), x.get("copy_pow", 1.0)); _a.LOSS_PX = x.get("loss_px", 0.0); _a.VEIL_CV = x.get("veil_cv", 0.0); _a.PIT = (x.get("pit", 0.0), x.get("pit_um", 20.0)); return {k: as_print(v) for k, v in pictures(net, camera_of({**BASE, **places(x)}), seed, slabs).items()}


def all_numbers(up, p):
    return {**{g: np.asarray(v, float).tolist() for g, v in numbers(np.asarray(Image.open(p)), p).items()}, **more(str(up), str(p)), "rings": rings(p, "deep").tolist(), "veil": [float(v) for v in veil(get(up), get(p))], "middle": [float(v) for v in dark(get(p))]}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); nets, prefix, out, first, last, worker, workers = Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), *(int(v) for v in sys.argv[5:9]); out.mkdir(exist_ok=True); eyes, vary = design["eyes"], design["vary"]; names = list(vary); kept = {}
    for k in sorted((k for k in range(first, last + 1) if k % len(eyes) % workers == worker), key=lambda k: (k // len(eyes) // 6, k % len(eyes), k)):
        e = eyes[k % len(eyes)]; p = out / f"r{k}_{e}_deep.png"; q = out / f"r{k}_{e}.json"
        if q.exists(): continue
        if e not in kept: kept.clear(); gc.collect(); kept[e] = pickle.load(open(nets / f"{prefix}_{e}.pkl", "rb"))
        t = time.time(); z = np.zeros(len(names)) if k < len(eyes) else np.clip(np.random.default_rng([41, k]).normal(size=len(names)), -1.8, 1.8); x = {n: plain(vary[n], v) for n, v in zip(names, z)}; up = out / f"up_{e}.png"
        try:
            if not up.exists(): Image.fromarray(shot(kept[e], x, 7000 + int(e), ("superficial",))["superficial"]).save(up)
            Image.fromarray(shot(kept[e], x, 7000 + int(e))["deep"]).save(p); q.write_text(json.dumps({"k": k, "eye": e, "x": x, "numbers": all_numbers(up, p)})); print(k, e, round(time.time() - t), "s", flush=True)
        except Exception as err:  # noqa: BLE001
            print(k, e, "failed", repr(err)[:300], flush=True)

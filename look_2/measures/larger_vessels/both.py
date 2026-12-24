"""Whole fields with the trial rules: upper numbers of a design (or named settings about it), deep numbers h6 and the grain dn4; both pictures of one scan: python both.py DESIGN.json EYE,EYE FOLDER NAME [SETTINGS.json]"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_p")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
import json, pickle, time, gc
from pathlib import Path
from PIL import Image
import deep_search_h as dh
from whole_camera import acquire, camera_of, scene_of, Acquisition
from search15 import split15, as_print
from check14 import any_eye
from vivarium_eye_vessels.retina import capillaries
from vivarium_eye_vessels.retina.capillaries import _deep_bed
L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"
capillaries._STEPS = tuple(_deep_bed if s.__name__ in ("quick_deep_bed", "quicker") else s for s in capillaries._STEPS)


def places_of(c):
    """The camera of search14 (upper) as places in the preset: overlap_b etc. are its own names."""
    import dataclasses, search14
    return search14.camera(c)


def deep_numbers():
    h6 = json.load(open(f"{L}/dv13.json"))["h6"]; p, c = dh.split(h6); g = json.load(open("/dev/shm/look2/dn4_r0.12.json")) if os.path.exists("/dev/shm/look2/dn4_r0.12.json") else {}; return p, {**c, **g}


if __name__ == "__main__":
    design = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[3]); (out / "nets").mkdir(parents=True, exist_ok=True); name = sys.argv[4]; x = {n: v[1] for n, v in design["vary"].items()}; x.update(json.loads(Path(sys.argv[5]).read_text()) if len(sys.argv) > 5 else {}); up, uc = split15(design, x); dp, dc = deep_numbers(); print({k: v for k, v in dp.items() if k in up}); print(dc)
    for e in sys.argv[2].split(","):
        f = out / "nets" / f"{name}_{e}.pkl"; began = time.time()
        if not f.exists():
            state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.6, 3.6)}}; made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **up, **dp}); pickle.dump(made, open(f, "wb"))
        print(name, e, round(time.time() - began), "s", flush=True); gc.collect()

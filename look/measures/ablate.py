"""What makes the walls of the larger vessels rough: the camera with one thing switched off at a time, and the net without its capillaries."""
import json, pickle, sys, warnings
from pathlib import Path
warnings.filterwarnings("ignore")
HERE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "probe")]
import numpy as np
import chain
from PIL import Image
from trunks import trunks
s = json.load(open(sys.argv[1])); eyes = sys.argv[2].split(",")
V = {"as it is": {}, "no speckle": {"cam.speckle_cv": 0.0}, "speckle .3": {"cam.speckle_cv": 0.3}, "no noise": {"cam.noise.0.offset": 0.0, "cam.noise.0.scale": 1e-6}, "no gaps": {"flicker": 0}, "no drift": {"drift.step_um": 0.0},
     "background .5": {"cam.display.local_background": [0.5, 10.3]}, "cap 1.1": {"cam.cap": 1.1}, "beam 15": {"cam.beam_fwhm_um": 15.0}, "smooth .9": {"cam.smooth_px": 0.9}, "no capillaries": {"-net": "lines"}, "drawn alone": {"-net": "all"}}
nets = {e: pickle.loads((HERE / "w9" / f"e{e}_net.pkl").read_bytes()) for e in eyes}
print(f"{'':16s} width changes at 25-60, 60-150, 150-400 um | axis the same   (prints 1.29 1.72 1.60 | 0.77 1.59 4.8)")
for n, c in V.items():
    rows = []
    for e in eyes:
        t = {**s, **{k: v for k, v in c.items() if not k.startswith("-")}}; made = nets[e]
        if "-net" in c:
            nodes, seg, meta, grid = made; role = seg["role"].to_numpy()
            keep = role <= 6 if c["-net"] == "lines" else role <= 1
            made = (nodes, seg[keep].reset_index(drop=True), meta, grid)
        chain.VIA = int(round(t.get("via", 512))); q = "/dev/shm/look/ab.png"
        Image.fromarray(chain.as_print(chain.scanned(made, t, 77))).save(q); a, w, _ = trunks(q); rows.append([*w, *a])
    print(f"{n:16s} " + " ".join(f"{v:5.2f}" for v in np.nanmean(rows, axis=0)[:3]) + " | " + " ".join(f"{v:5.2f}" for v in np.nanmean(rows, axis=0)[3:]), flush=True)

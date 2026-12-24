"""The border between the two slabs at the border of the layers themselves: python border_2.py OUT.json FOLDER EYE,EYE [NETS]"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_f")
from check14 import *
from rim_cells import cells
from vivarium_eye_vessels.octa import surfaces as sf
from numbers14 import targets_14
M, SD, GROUPS = targets_14(); rms = lambda z: float(np.sqrt(np.mean(np.clip(z, -8, 8) ** 2)))
if __name__ == "__main__":
    out, folder = Path(sys.argv[1]), Path(sys.argv[2]); folder.mkdir(exist_ok=True); got = json.loads(out.read_text()) if out.exists() else {}; which = sys.argv[4] if len(sys.argv) > 4 else "as_pushed"
    for e in sys.argv[3].split(","):
        made = pickle.load(open(NETS / f"{which}_{e}.pkl", "rb")); nd, sg, meta, grid = made; s = sf.from_layer_grid(grid); z = 1000 * nd["depth"].to_numpy(float); a = sg["a"].to_numpy(); x, y = nd["x"].to_numpy(float), nd["y"].to_numpy(float); ra = np.hypot(x[a], y[a]); t = np.linspace(0, 2 * np.pi, 60, endpoint=False)
        for r in (0.35, 0.45, 0.6, 0.8, 1.0, 1.3, 1.6):
            q = [np.percentile(z[a[k]], [5, 50, 95]).round().astype(int).tolist() if (k := ((sg["bed"] == b) & (sg["role"] == 7) & (np.abs(ra - r) < 0.05)).to_numpy()).sum() > 5 else None for b in (1, 2, 3)]; print(f"   {e} r {r:.2f}: IPL_INL {np.mean(s.boundary('IPL_INL', r * np.cos(t), r * np.sin(t))):.0f} INL_OPL {np.mean(s.boundary('INL_OPL', r * np.cos(t), r * np.sin(t))):.0f} ZEISS_IPL {np.mean(s.boundary('ZEISS_IPL', r * np.cos(t), r * np.sin(t))):.0f}; beds 1, 2, 3 (5, 50, 95 %)", q)
        for name, bottom, fade in (("pushed", None, None), ("ipl0", ("IPL_INL", 0.0), (0.0, 0.0, 1.0)), ("ipl10", ("IPL_INL", -10.0), (0.0, 0.0, 1.0)), ("ipl20", ("IPL_INL", -20.0), (0.0, 0.0, 1.0))):
            q = presets.preset("plex_3mm_matched", motion=dataclasses.replace(presets.PRESETS["plex_3mm_matched"].motion, event_rate=0.0))
            if bottom:
                slabs = dict(q.slabs); slabs["superficial"] = dataclasses.replace(slabs["superficial"], bottom=bottom, fade=fade); q = dataclasses.replace(q, slabs=slabs)
            pic = as_print(pictured(made, q, 7000 + int(e))); Image.fromarray(pic).save(folder / f"{name}_{e}.png"); v = numbers14(pic, "b"); got[f"{name}_{e}"] = {"name": name, "eye": e, "numbers": v, "cells": [float(c) for c in cells(pic)]}; out.write_text(json.dumps(got)); w = got[f"{name}_{e}"]["cells"]; zz = {g: rms((np.array(v[g], float) - M[g]) / SD[g]) for g in GROUPS}
            print(f"{name:7s} {e:5s}" + " | ".join(f"{w[5 * i]:5.1f} {w[5 * i + 1]:6.0f} {w[5 * i + 4]:.2f}" for i in range(3)) + f" || mean {np.mean(list(zz.values())):.2f} " + " ".join(f"{g[:8]} {zz[g]:.1f}" for g in GROUPS), flush=True)

"""Deep pictures of whole fields made by my copy of the package: python shot_f.py OUT_FOLDER NAME=NET.pkl ... (camera of deep_centre_4.json)"""
import json, pickle, sys
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from deep_search import *
from deep_fit import rms, targets
L = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"); out = Path(sys.argv[1]); out.mkdir(exist_ok=True); m, sd, groups = targets()
base = json.loads((L / "deep_centre_4.json").read_text()); _, cam, dip = split(base)
for a in sys.argv[2:]:
    name, path = a.split("="); net = pickle.load(open(path, "rb")); nd, sg, meta, grid = net; meta = json.loads(json.dumps(meta, default=lambda o: o.item() if hasattr(o, "item") else o.tolist() if hasattr(o, "tolist") else str(o)))
    for tag, n in (("plain", (nd, sg, meta, grid)), ("patched", patched(dipped((nd, sg, meta, grid), 7, dip), 7, 0.16, 0.9))):
        d.nets[name] = n; p = out / f"{name}_{tag}.png"; pic = picture(name, cam, 77); Image.fromarray(pic).save(p); v = numbers(pic, p); v["length"] = [length_of(n)]; z = {g: rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups}
        print(f"{name:8s}{tag:8s} mean {np.mean(list(z.values())):.2f} " + " ".join(f"{g[:7]} {z[g]:.1f}" for g in groups), flush=True)

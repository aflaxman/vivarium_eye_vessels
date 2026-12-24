"""Pictures of a few settings on a few eyes: python deep_view.py VARIANTS.json EYE[,EYE...] OUT_FOLDER   (VARIANTS: name -> changes to deep_centre_4.json)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search import *
from deep_fit import rms, targets
from deep_ring import ring
if __name__ == "__main__":
    base = json.loads(Path(__file__).with_name("deep_centre_4.json").read_text()); out = Path(sys.argv[3]); out.mkdir(exist_ok=True); m, sd, groups = targets()
    for name, change in json.loads(Path(sys.argv[1]).read_text()).items():
        for e in (int(q) for q in sys.argv[2].split(",")):
            p = out / f"{name}_{e}.png"; pic, said = one(e, {**base, **change}, 60 + e, p); v = numbers(pic, p); v["ring"] = ring(pic); z = {g: rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups}
            print(f"{name:14s} {e} mean {np.mean(list(z.values())):.2f} " + " ".join(f"{g[:7]} {z[g]:.1f}" for g in groups), said.get("mm per mm2"), flush=True)

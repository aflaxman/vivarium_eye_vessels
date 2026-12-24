"""Named settings of the deep layer on some eyes by the package's own code: python deep_view_f.py SETTINGS.json EYE,EYE FOLDER [WORKER WORKERS]   (SETTINGS: name -> changes to the centre of deep_design5.json)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from deep_search_f import *
from deep_fit import rms, targets
if __name__ == "__main__":
    base = {n: v[1] for n, v in json.loads(Path(__file__).with_name("deep_design5.json").read_text())["vary"].items()}; out = Path(sys.argv[3]); out.mkdir(exist_ok=True); m, sd, groups = targets(); worker, workers = (int(v) for v in sys.argv[4:6]) if len(sys.argv) > 4 else (0, 1)
    for i, e in enumerate(int(q) for q in sys.argv[2].split(",")):
        if i % workers != worker:
            continue
        for name, change in json.loads(Path(sys.argv[1]).read_text()).items():
            if (out / f"{name}_{e}.json").exists():
                continue
            p, c = split({**base, **change}); d.nets[e], said = built(e, p); Path("/dev/shm/look2/nets_d").mkdir(exist_ok=True); pickle.dump(d.nets[e], open(f"/dev/shm/look2/nets_d/{name}_{e}.pkl", "wb")); path = out / f"{name}_{e}.png"; pic = picture(e, c, 60 + e); Image.fromarray(pic).save(path); L = length_of(d.nets[e]); v = {**numbers(pic, path), "length": [L]}; (out / f"{name}_{e}.json").write_text(json.dumps({"name": name, "eye": e, "numbers": v})); z = {g: rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups}
            print(f"{name:10s} {e} mean {np.mean(list(z.values())):.2f} " + " ".join(f"{g[:7]} {z[g]:.1f}" for g in groups), L, flush=True)

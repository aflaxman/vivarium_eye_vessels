"""Named settings of the deep layer on some eyes, by the mended code and the new camera: python deep_view_h.py SETTINGS.json EYE,EYE FOLDER   (SETTINGS: name -> all of its settings)"""
import sys
from deep_search_h import *
from deep_fit import rms, targets
if __name__ == "__main__":
    out = Path(sys.argv[3]); out.mkdir(exist_ok=True); nets = Path("/dev/shm/look2/nets_d"); m, sd, groups = targets()
    for e in sys.argv[2].split(","):
        for name, x in json.loads(Path(sys.argv[1]).read_text()).items():
            if (out / f"{name}_{e}.json").exists():
                continue
            began = time.time(); above(e); had = time.time() - began; p, c = split(x); began = time.time(); net, said = built(e, p); laid = time.time() - began; pickle.dump(net, open(nets / f"{name}_{e}.pkl", "wb")); path = out / f"{name}_{e}.png"; pic = as_print(pictures(net, camera_of(c), 60 + int(e), ("deep",))["deep"]); Image.fromarray(pic).save(path); v = {**numbers(pic, path), "length": [length_of(net)]}; (out / f"{name}_{e}.json").write_text(json.dumps({"name": name, "eye": e, "numbers": {g: np.asarray(v[g], float).tolist() for g in v}})); z = {g: rms((np.array(v[g]) - m[g]) / sd[g]) for g in groups}
            print(f"{name:10s} {e} mean {np.mean(list(z.values())):.2f} " + " ".join(f"{g[:7]} {z[g]:.1f}" for g in groups), v["length"][0], f"above {had:.0f} s, laid {laid:.0f} s", flush=True)

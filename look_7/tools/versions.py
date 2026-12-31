"""versions.py BASE.json VERSIONS.json OUT EYES NETS : versions of a camera ({name: {place: value}} laid over the base; "x gain": f multiplies the gain of the deep slab) drawn by the stand of cameras -> OUT/NAME/pk_EYE_0_deep.png (and pk_EYE_0.png with BOTH=1) and OUT/NAME.json. env JOBS, TREE, BOTH."""
import json, os, sys, time
S = "SCRATCH"; sys.path[:0] = [S + "/tools_real"]
from PIL import Image
from stand import Stand
if __name__ == "__main__":
    base = json.load(open(sys.argv[1])); V = json.load(open(sys.argv[2])); out = sys.argv[3]; eyes = list(map(int, sys.argv[4].split(","))); both = bool(os.environ.get("BOTH")); t0 = time.time(); full = {}
    for n, ch in V.items(): c = json.loads(json.dumps(base)); ch = dict(ch); f = ch.pop("x gain", 1.0); c.update(ch); c["slabs.deep.gain"] *= f; full[n] = c
    todo = {n: c for n, c in full.items() if not all(os.path.exists(f"{out}/{n}/pk_{e}_0_deep.png") for e in eyes)}; stand = Stand(eyes, sys.argv[5]); names = list(todo)
    for i in range(0, len(names), 6):
        for n, pics in stand.draw({k: todo[k] for k in names[i:i + 6]}, ("superficial", "deep") if both else ("deep",)).items():
            os.makedirs(f"{out}/{n}", exist_ok=True); json.dump(todo[n], open(f"{out}/{n}.json", "w"))
            for (e, b), a in pics.items(): Image.fromarray(a).save(f"{out}/{n}/pk_{e}_0{'_deep' if b == 'deep' else ''}.png")
        print(names[i:i + 6], f"{time.time() - t0:.0f} s", flush=True)
    stand.close()

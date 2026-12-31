"""hunt_data.py ROOT NAME=FOLDER ... : the labelled pictures for tools/workflows/find-the-tell.js: ROOT/real/NN_{deep,upper}.png (the 68 saved scans of 68 eyes in an order by lot: first half 01-34, second 35-68) and ROOT/made/NN_{deep,upper}.png (the scans pk_EYE_SCAN of the folders: the first half of the eyes in the first half of the numbers, by lot inside a half). ROOT/key.json says which is which and is not for the agents (kept beside ROOT). /opt/vml -I."""
import glob, json, os, sys
import numpy as np
from PIL import Image
S = "SCRATCH"; LEAVE = ("good062", "good074", "good077", "good053", "good068"); root = sys.argv[1]; rng = np.random.default_rng(int(os.environ.get("SEED", 7)))
key = {"real": {}, "made": {}}
for k in ("real", "made"): os.makedirs(f"{root}/{k}", exist_ok=True)
save = lambda src, dst: Image.fromarray(np.asarray(Image.open(src).convert("L"))).save(dst)  # nothing but the greys
fs = [f for f in sorted(glob.glob(S + "/real/aroma_open/good*_deep.png")) if not any(q in f for q in LEAVE)]
for i, j in enumerate(rng.permutation(len(fs)), 1): f = fs[j]; save(f, f"{root}/real/{i:02d}_deep.png"); save(f.replace("_deep", "_superficial"), f"{root}/real/{i:02d}_upper.png"); key["real"][i] = os.path.basename(f)[:7]
made = [(int(os.path.basename(f).split("_")[1]), f) for a in sys.argv[2:] for f in sorted(glob.glob(a.partition("=")[2] + "/pk_*_deep.png"))]; eyes = sorted({e for e, _ in made}); first = set(eyes[: len(eyes) // 2]); n = 0
for half in (True, False):
    part = [f for e, f in made if (e in first) == half]
    for j in rng.permutation(len(part)): n += 1; f = part[j]; save(f, f"{root}/made/{n:02d}_deep.png"); save(f.replace("_deep", ""), f"{root}/made/{n:02d}_upper.png"); key["made"][n] = f
    print("half ends at", n, "eyes", sorted({e for e, _ in made if (e in first) == half}))
json.dump(key, open(root.rstrip("/") + "_key.json", "w"), indent=1); print(len(key["real"]), len(key["made"]))

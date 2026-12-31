"""design_kit.py SEED OUT_PREFIX KITS RESP_DIR : the pictures of a design (respond_layout.py: r_RUN_SCAN_deep.png, design.json) for the readers of whole-alone.js: KITS kits of eight readers, each reader four pictures of the design (four eyes,
four runs), four saved scans and three known real ones of its own. Every picture of the design is seen once. "cam blur" +: patch_sharp.py is applied (.5, 600 um, 8 um, power 2). Keys S/kits_keys/<kit>/key.json (kind V, file r_RUN_SCAN_deep.png)."""
import glob, json, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
import two_kits as K
from all_stats import blurred
S = K.S; AGAIN = ("good062", "good074", "good077", "good053", "good068")


def main():
    seed, prefix, kits, resp = int(sys.argv[1]), sys.argv[2], sys.argv[3].split(","), sys.argv[4]; rng = np.random.default_rng(seed); d = json.load(open(resp + "/design.json")); k = d["names"].index("cam blur"); os.makedirs(resp + "/shown", exist_ok=True); pics = []
    for r in range(len(d["signs"])):
        for q in (0, 1):
            f = f"{resp}/r_{r}_{q}_deep.png"
            if not os.path.exists(f): print("missing", f); continue
            g = f"{resp}/shown/r_{r}_{q}_deep.png"; Image.fromarray(blurred(f)).save(g) if d["signs"][r][k] * (1 - 2 * q) > 0 else Image.open(f).save(g); pics.append((r, q, d["eye"][r], g))
    readers = [(kit, i) for kit in kits for i in range(1, 9)]; need = 4 * len(readers); assert len(pics) >= need, (len(pics), need)
    X = np.array([np.array(d["signs"][r]) * np.where([n.startswith("cam ") for n in d["names"]], 1 - 2 * q, 1) for r, q, e, g in pics]); best = None
    for trial in range(4000):  # every reader four eyes and four runs; of many such draws the one whose readers have each factor most evenly at both levels
        o = rng.permutation(len(pics)); take = [[] for _ in readers]; left = []
        for i in o:
            r, q, e, g = pics[i]
            for t in take:
                if len(t) < 4 and all(pics[j][2] != e and pics[j][0] != r for j in t): t.append(i); break
            else: left.append(i)
        if any(len(t) < 4 for t in take): continue
        s = sum((X[t].sum(0) ** 2).sum() for t in take)
        if best is None or s < best[0]: best = (s, take)
        if trial > 400: break
    print("unevenness inside readers", best[0] / len(readers) / X.shape[1], "(4 = by chance)"); take = best[1]
    real = {os.path.basename(p)[:7]: p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_deep.png"))}; names = [n for n in sorted(real) if n not in AGAIN]
    for c, kit in enumerate(kits):
        order = rng.permutation(names).tolist(); known, shown_real = order[:24], order[24:56]; key, jobs, out = [], [], f"{prefix}/{kit}"
        for reader in range(1, 9):
            os.makedirs(f"{out}/reader_{reader}"); shown = [("real", n, real[n]) for n in shown_real[(reader - 1) * 4:reader * 4]] + [("V", f"{pics[i][0]}_{pics[i][1]}", pics[i][3]) for i in take[c * 8 + reader - 1]]
            for number, j in enumerate(rng.permutation(8).tolist(), 1):
                kind, name, path = shown[j]; how = {"turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": 0}; key.append({"reader": reader, "picture": number, "is": "real" if kind == "real" else "simulated", "kind": kind, "name": name, "file": os.path.basename(path), **how}); jobs.append(("whole", path, how, f"{out}/reader_{reader}/picture_{number}.png"))
            for i, n in enumerate(known[(reader - 1) * 3:reader * 3], 1): jobs.append(("whole", real[n], {"turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": 0}, f"{out}/reader_{reader}/known_{i}.png"))
        with Pool(3, initializer=os.setsid) as pool: pool.map(K.make, jobs, chunksize=4)
        os.makedirs(f"{S}/kits_keys/{kit}"); json.dump(key, open(f"{S}/kits_keys/{kit}/key.json", "w"), indent=1); print(kit, len(key), sum(x["kind"] == "V" for x in key))


if __name__ == "__main__": main()

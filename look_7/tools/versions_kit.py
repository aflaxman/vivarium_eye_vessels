"""versions_kit.py SEED OUT NAME=PATTERN ... : a kit for eight readers of WHOLE pictures of the deep layer: every reader has three saved scans, three pictures of every version (no eye twice), and three more scans that are
known to be real, all of other persons (of the five pairs of scans of one eye one is left out). PATTERN has * for the eye and # for the scan (0, 1); EYES are twelve (env EYES). With four versions a kit has 24 pictures of
each; with three or fewer every reader has twelve pictures (env EACH, REAL). TAKEN=good011,... : scans from which a version was made, kept out. The key goes to S/kits_keys/<name of OUT>/key.json."""
import glob, json, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
import two_kits as K
S, READERS, KNOWN = K.S, 8, 3; EACH, REAL, LAYER = int(os.environ.get("EACH", 3)), int(os.environ.get("REAL", 3)), os.environ.get("LAYER", "deep")
AGAIN = ("good062", "good074", "good077", "good053", "good068")  # the second scan of an eye that is there twice


def main():
    seed, out = int(sys.argv[1]), sys.argv[2]; V = dict(a.split("=", 1) for a in sys.argv[3:]); rng = np.random.default_rng(seed); eyes = os.environ["EYES"].split(","); taken = [t for t in os.environ.get("TAKEN", "").split(",") if t]
    real = {os.path.basename(p)[:7]: p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_{LAYER}.png"))}; names = [n for n in rng.permutation(sorted(real)).tolist() if n not in AGAIN and n not in taken]; need = READERS * (KNOWN + REAL); assert len(names) >= need, (len(names), need)
    known, shown_real = names[:READERS * KNOWN], names[READERS * KNOWN:need]; key, jobs, versions = [], [], list(V); groups = len(eyes) // EACH; assert len(versions) <= groups
    for reader in range(1, READERS + 1):
        os.makedirs(f"{out}/reader_{reader}"); block, turn = divmod(reader - 1, groups)
        if turn == 0: order = rng.permutation(eyes).tolist()
        shown = [("real", n, real[n]) for n in shown_real[(reader - 1) * REAL:reader * REAL]]
        for i, v in enumerate(versions):
            g = (i + turn) % groups; shown += [(v, e, V[v].replace("*", e).replace("#", str(block % 2))) for e in order[g * EACH:(g + 1) * EACH]]
        for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
            kind, name, path = shown[k]; how = {"turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": 0}; key.append({"reader": reader, "picture": number, "is": "real" if kind == "real" else "simulated", "kind": kind, "name": name, "file": os.path.basename(path), **how}); jobs.append(("whole", path, how, f"{out}/reader_{reader}/picture_{number}.png"))
        for i, n in enumerate(known[(reader - 1) * KNOWN:reader * KNOWN], 1): jobs.append(("whole", real[n], {"turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": 0}, f"{out}/reader_{reader}/known_{i}.png"))
    with Pool(int(os.environ.get("JOBS", 2)), initializer=os.setsid) as pool: pool.map(K.make, jobs, chunksize=4)
    keys = f"{S}/kits_keys/{os.path.basename(out.rstrip('/'))}"; os.makedirs(keys); json.dump(key, open(keys + "/key.json", "w"), indent=1); print(keys, len(key), {w: sum(x["kind"] == w for x in key) for w in ["real"] + versions})


if __name__ == "__main__": main()

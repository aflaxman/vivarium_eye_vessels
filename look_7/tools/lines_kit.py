"""lines_kit.py SEED OUT PATTERN EYES SCANS : a kit for eight readers of the drawn lines alone (two_kits.py draws them): twelve drawings each, six of saved deep scans
of eyes that no other reader gets and six simulated of six different eyes, with three more that are known to be of real scans. PATTERN has * for the eye and # for the scan (0 to SCANS-1);
LEAVE=key.json[,..] leaves out nothing but names the seeds of earlier kits. The key goes to S/kits_keys/<name of OUT>/key.json."""
import glob, json, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
import two_kits as K
S, READERS, EACH, KNOWN = K.S, 8, 6, 3; KIND, LAYER = os.environ.get("KIND", "lines"), os.environ.get("LAYER", "deep")  # KIND: lines, or whole (the picture itself, without its border)


def main():
    seed, out, pattern, eyes, scans = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4].split(","), int(sys.argv[5]); rng = np.random.default_rng(seed)
    real = {os.path.basename(p)[:7]: p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_{LAYER}.png"))}; real.pop("good062"); names = rng.permutation(sorted(real)).tolist(); known, names = names[READERS * EACH:], names[:READERS * EACH]; assert len(known) == READERS * KNOWN  # every reader has three known ones of its own
    key, jobs, used = [], [], {}
    for reader in range(1, READERS + 1):
        os.makedirs(f"{out}/reader_{reader}"); first = (reader - 1) * EACH; some = [eyes[(first + k) % len(eyes)] for k in range(EACH)]; assert len(set(some)) == EACH
        shown = [("real", n) for n in names[first:first + EACH]] + [("simulated", f"NEW_{e}") for e in some]
        for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
            what, name = shown[k]; e = name.split("_")[-1]; u = used.get(name, 0); used[name] = u + 1
            key.append({"reader": reader, "picture": number, "is": what, "name": name, "scan": u % scans, "turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": 0})
            jobs.append((KIND, real[name] if what == "real" else pattern.replace("*", e).replace("#", str(u % scans)), key[-1], f"{out}/reader_{reader}/picture_{number}.png"))
        for i, n in enumerate(known[(reader - 1) * KNOWN:reader * KNOWN], 1): jobs.append((KIND, real[n], {"turn": int(rng.integers(4)), "mirror": bool(rng.integers(2)), "corner": 0}, f"{out}/reader_{reader}/known_{i}.png"))
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool: pool.map(K.make, jobs, chunksize=4)
    keys = f"{S}/kits_keys/{os.path.basename(out.rstrip('/'))}"; os.makedirs(keys); json.dump(key, open(keys + "/key.json", "w"), indent=1); print(keys, len(key), {w: sum(x["is"] == w for x in key) for w in ("real", "simulated")})


if __name__ == "__main__": main()

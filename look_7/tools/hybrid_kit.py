"""hybrid_kit.py SEED OUT PATTERN EYES SCANS : a kit for eight readers, twelve whole pictures of the deep layer each, that tells WHICH PART of a simulated picture gives it away.
Kinds: real (as it is), simulated (as it is), and six that are put together of two pictures:
 middle_m   my outer field, the middle of a real scan (its dark area and 0.3 mm about it)      middle_r  the outer field of a real scan, my middle      middle_rr  two real scans
 light_m    my picture with the local mean and spread (sigma 120 um) of a real scan            light_r   a real scan with those of mine                light_rr  two real scans
PATTERN has * for the eye and # for the scan. Known real ones: three of its own for every reader. Closed: the pictures hold parts of saved scans and stay on this machine."""
import glob, json, os, sys
sys.path[:0] = ["SCRATCH/tools_real"]
import numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy import ndimage as nd
import shape as Z
import two_kits as K
S, READERS, KNOWN = K.S, 8, 3; KINDS = ("middle_m", "middle_r", "middle_rr", "light_m", "light_r", "light_rr"); SIGMA, AROUND = 12.0, 30.0


def grey(p): return K.without_border(K.grey(p)).astype(float)


def dark_of(p):
    a = nd.zoom(np.asarray(Image.open(p).convert("L"), float), 2, order=3, mode="nearest"); k, _ = Z.ridges(nd.gaussian_filter(a, 0.6)); return Z.middle_of(k)[::2, ::2]


def turned(a, how): a = np.rot90(a, how % 4); return np.fliplr(a) if how >= 4 else a


def moved(a, by, fill=None):
    """The picture shifted by whole pixels; what comes in from outside repeats the edge."""
    return nd.shift(a.astype(float), by, order=0, mode="nearest")


def fit(da, db):
    """How b is turned and moved so that its dark middle lies on that of a: (share of overlap, turn, shift)."""
    ca = np.array(nd.center_of_mass(da)); best = None
    for how in range(8):
        d = turned(db, how); by = np.round(ca - np.array(nd.center_of_mass(d))).astype(int); m = moved(d, by) > 0.5; q = (m & da).sum() / max((m | da).sum(), 1)
        if best is None or q > best[0]: best = (float(q), how, by.tolist())
    return best


def light(a):
    m = nd.gaussian_filter(a, SIGMA, mode="nearest"); return m, np.sqrt(np.maximum(nd.gaussian_filter((a - m) ** 2, SIGMA, mode="nearest"), 1.0))


def made(kind, pa, pb, how, by):
    """a gives the outer field (middle_*) or the fine structure (light_*), b the middle or the light."""
    a, b = grey(pa), moved(turned(grey(pb), how), by)
    if kind.startswith("light"):
        ma, sa = light(a); mb, sb = light(b); x = (a - ma) * np.clip(sb / sa, 0.33, 3.0) + mb
    else:
        d = moved(turned(dark_of(pb), how), by) > 0.5; d |= dark_of(pa); away = nd.distance_transform_edt(~d); w = np.clip((AROUND + 1.5 - away) / 3.0, 0, 1); x = w * b + (1 - w) * a
    return np.clip(np.round(x), 0, 255).astype(np.uint8)


def job(j):
    kind, pa, pb, how, by, out, turn, mirror = j; x = made(kind, pa, pb, how, by) if pb else K.without_border(K.grey(pa)); x = x.copy(); x[:K.COVER, :K.COVER] = 0
    x = np.asarray(Image.fromarray(x).resize((900, 900), Image.BICUBIC)); x = np.rot90(x, turn); x = np.fliplr(x) if mirror else x; Image.fromarray(np.ascontiguousarray(x)).save(out)


def main():
    seed, out, pattern, eyes, scans = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4].split(","), int(sys.argv[5]); rng = np.random.default_rng(seed)
    real = {os.path.basename(p)[:7]: p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_deep.png"))}; real.pop("good062"); mine = {f"NEW_{e}_{s}": pattern.replace("*", e).replace("#", str(s)) for e in eyes for s in range(scans)}
    with Pool(int(os.environ.get("JOBS", 3)), initializer=os.setsid) as pool:
        both = {**real, **mine}; darks = dict(zip(both, pool.map(dark_of, list(both.values())))); names = rng.permutation(sorted(real)).tolist(); known = names[:READERS * KNOWN]; key, jobs, count = [], [], {n: 0 for n in both}
        for reader in range(1, READERS + 1):
            os.makedirs(f"{out}/reader_{reader}"); own = known[(reader - 1) * KNOWN:reader * KNOWN]; free_r = [n for n in rng.permutation(sorted(real)).tolist() if n not in own]; free_m = rng.permutation(sorted(mine)).tolist(); taken_eyes = set()
            kinds = ["real", "real", "simulated"] + list(KINDS) + [KINDS[(reader - 1) % 2 * 3 + i] for i in range(3)]; shown = []
            def take(pool_, n):
                pool_.remove(n); count[n] += 1
                if n.startswith("NEW"): taken_eyes.add(n.split("_")[1])
            for kind in kinds:
                fr = sorted(free_r, key=lambda n: count[n])[:26]; fm = [n for n in sorted(free_m, key=lambda n: count[n]) if n.split("_")[1] not in taken_eyes]
                if kind in ("real", "simulated"):
                    n = (fr if kind == "real" else fm)[0]; take(free_r if kind == "real" else free_m, n); shown.append((kind, n, None, 0, [0, 0], 1.0)); continue
                A, B = (fm[:8], fr[:14]) if kind.endswith("_m") else (fr[:14], fm[:8]) if kind.endswith("_r") else (fr[:12], fr[:12]); best = None
                for a in A:
                    for b in B:
                        if a == b: continue
                        q = fit(darks[a], darks[b])
                        if best is None or q[0] > best[0][0]: best = (q, a, b)
                q, a, b = best; take(free_m if a.startswith("NEW") else free_r, a); take(free_m if b.startswith("NEW") else free_r, b); shown.append((kind, a, b, q[1], q[2], q[0]))
            for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
                kind, a, b, how, by, q = shown[k]; turn, mirror = int(rng.integers(4)), bool(rng.integers(2)); key.append({"reader": reader, "picture": number, "is": "real" if kind == "real" else "simulated", "kind": kind, "name": a, "second": b, "overlap": round(q, 3), "turn": turn, "mirror": mirror})
                jobs.append((kind, both[a], both[b] if b else None, how, by, f"{out}/reader_{reader}/picture_{number}.png", turn, mirror))
            for i, n in enumerate(own, 1): jobs.append(("real", real[n], None, 0, [0, 0], f"{out}/reader_{reader}/known_{i}.png", int(rng.integers(4)), bool(rng.integers(2))))
        pool.map(job, jobs, chunksize=4)
    keys = f"{S}/kits_keys/{os.path.basename(out.rstrip('/'))}"; os.makedirs(keys); json.dump(key, open(keys + "/key.json", "w"), indent=1); kinds = sorted({x["kind"] for x in key}); print(keys, len(key), {w: sum(x["kind"] == w for x in key) for w in kinds}); print("least overlap", {w: min(x["overlap"] for x in key if x["kind"] == w) for w in kinds})


if __name__ == "__main__": main()

"""part_kit.py SEED OUT PLACE PATTERN : a kit for eight readers of PARTS of pictures of the deep layer: where does a version give itself away? PLACE is outer (squares of 1 mm at three of the corners, no dark middle), middle
(1.5 mm about the fovea) or quarter (1.5 mm at a corner, with a quarter of the dark middle). Every reader has EACH (8) parts of the version (PATTERN with * for the eye, # for the scan; EYES; no eye twice), REAL (8) of saved
scans and KNOWN (4) more that are known to be real, a scan can be there twice, never for one reader. The key goes to S/kits_keys/<name of OUT>/key.json. TAKEN: scans kept out. SCANS (0,1). MAG: how many times enlarged (8 and 6)."""
import glob, json, os, sys
import numpy as np
from PIL import Image
S, READERS = "SCRATCH", 8
EACH, REAL, KNOWN = (int(os.environ.get(k, d)) for k, d in (("EACH", 8), ("REAL", 8), ("KNOWN", 4)))
AGAIN = ("good062", "good074", "good077", "good053", "good068")
SIDE = {"outer": 100, "middle": 150, "quarter": 150}
TIMES = {"outer": 8, "middle": 6, "quarter": 6}
AT = {"outer": [(0, 200), (200, 0), (200, 200)], "middle": [(75, 75)], "quarter": [(0, 150), (150, 0), (150, 150)]}  # the letter of a saved scan stands at (0, 0)


def main():
    seed, out, place, pattern = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]; rng = np.random.default_rng(seed); eyes = os.environ["EYES"].split(","); scans = os.environ.get("SCANS", "0,1").split(","); taken = [t for t in os.environ.get("TAKEN", "").split(",") if t]
    side, times, at = SIDE[place], int(os.environ.get("MAG", TIMES[place])), AT[place]
    real = {os.path.basename(p)[:7]: p for p in sorted(glob.glob(f"{S}/real/aroma_open/good*_deep.png"))}; names = [n for n in rng.permutation(sorted(real)).tolist() if n not in AGAIN and n not in taken]
    need = READERS * (REAL + KNOWN); places_real = [(n, a) for n in names for a in [int(rng.integers(len(at)))]]
    if len(places_real) < need:  # more parts than scans: a second part of a scan, never for the same reader
        more = [(n, (a + 1) % len(at)) for n, a in places_real]; assert len(at) > 1 or need <= 2 * len(names); places_real = places_real + more
    used, key = {}, []

    def save(path, corner, to, turn, mirror):
        p = np.asarray(Image.open(path).convert("L")); assert p.shape == (300, 300), p.shape
        y, x = at[corner]; p = p[y:y + side, x:x + side]; p = np.rot90(p, turn); p = np.fliplr(p) if mirror else p
        Image.fromarray(np.ascontiguousarray(p)).resize((side * times,) * 2, Image.BICUBIC).save(to)

    def how(): return int(rng.integers(4)), bool(rng.integers(2))

    pool = list(places_real)
    for reader in range(1, READERS + 1):
        folder = f"{out}/reader_{reader}"; os.makedirs(folder); mine_eyes = rng.permutation(eyes).tolist()
        mine_eyes = sorted(mine_eyes, key=lambda e: used.get(e, 0))[:EACH]; shown, seen = [], set()
        for e in mine_eyes:
            used[e] = used.get(e, 0) + 1; options = [(s, c) for s in scans for c in range(len(at))]; k = min(options, key=lambda o: (used.get((e, o), 0), rng.random())); used[e, k] = used.get((e, k), 0) + 1
            shown.append(("V", e, pattern.replace("*", e).replace("#", k[0]), k[1]))
        took = []
        for n, a in pool:
            if n in seen: continue
            seen.add(n); took.append((n, a))
            if len(took) == REAL + KNOWN: break
        assert len(took) == REAL + KNOWN, (reader, len(took))
        for t in took: pool.remove(t)
        shown += [("real", n, real[n], a) for n, a in took[:REAL]]
        for i, k in enumerate(rng.permutation(len(shown)).tolist(), 1):
            kind, name, path, corner = shown[k]; turn, mirror = how(); save(path, corner, f"{folder}/picture_{i}.png", turn, mirror)
            key.append({"reader": reader, "picture": i, "is": "real" if kind == "real" else "simulated", "kind": kind, "name": name, "file": os.path.basename(path), "at": list(at[corner]), "turn": turn, "mirror": mirror})
        for i, (n, a) in enumerate(took[REAL:], 1): turn, mirror = how(); save(real[n], a, f"{folder}/known_{i}.png", turn, mirror)
    keys = f"{S}/kits_keys/{os.path.basename(out.rstrip('/'))}"; os.makedirs(keys); json.dump(key, open(keys + "/key.json", "w"), indent=1); print(keys, len(key), {w: sum(x["kind"] == w for x in key) for w in ("real", "V")}, "saved scans", len({x["name"] for x in key if x["kind"] == "real"}))


if __name__ == "__main__": main()

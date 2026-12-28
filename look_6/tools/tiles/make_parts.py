"""make_parts.py SPEC.json OUT KEYFOLDER : pieces of 0.9 mm of whole pictures (300 pixels, 3 mm) for a blind test that asks
WHERE a simulated picture gives itself away: a corner (the outer field), the middle of a side (the ring with its gathering
places) and a quadrant beside the middle (the edge of the dark middle). Every reader gets of every place as many real as
simulated pieces, of the real ones one from every published picture, turned and mirrored at random, six times enlarged.
SPEC: seed, readers, real {name: picture}, simulated {name: picture}."""
import json, os, sys
import numpy as np
from PIL import Image

N, SIDE, TIMES = 300, 90, 6
M = (N - SIDE) // 2
CORNERS = [(0, 0), (0, N - SIDE), (N - SIDE, 0), (N - SIDE, N - SIDE)]
PLACES = {"corner": CORNERS, "side": [(0, M), (M, 0), (M, N - SIDE), (N - SIDE, M)],
          "edge": [(N // 2 - SIDE - 1, N // 2 - SIDE - 1), (N // 2 - SIDE - 1, N // 2 + 1), (N // 2 + 1, N // 2 - SIDE - 1), (N // 2 + 1, N // 2 + 1)]}
spec, out, keys = json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]
rng = np.random.default_rng(spec["seed"])
grey = {kind: {n: np.asarray(Image.open(p).convert("L")) for n, p in spec[kind].items()} for kind in ("real", "simulated")}
assert all(g.shape == (N, N) for k in grey.values() for g in k.values())
free = {}
for kind in grey:
    for place, at in PLACES.items():
        free[kind, place] = {n: [q for q in at if q != (0, 0)] for n in grey[kind]}  # the letter of a published picture is there
used = {}
os.makedirs(keys, exist_ok=True); key = []
for r in range(1, spec["readers"] + 1):
    shown = []
    sims = list(rng.permutation(sorted(grey["simulated"])))
    for place in PLACES:
        for n in sorted(grey["real"]):
            q = min(free["real", place][n], key=lambda q: (used.get(("real", place, n, q), 0), rng.random())); used["real", place, n, q] = used.get(("real", place, n, q), 0) + 1
            shown.append(("real", place, n, q))
        for _ in grey["real"]:
            n = sims.pop(0)
            q = min(free["simulated", place][n], key=lambda q: (used.get(("simulated", place, n, q), 0), rng.random())); used["simulated", place, n, q] = used.get(("simulated", place, n, q), 0) + 1
            shown.append(("simulated", place, n, q))
    folder = f"{out}/reader_{r}"; os.makedirs(folder)
    for i, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
        kind, place, n, (y, x) = shown[k]; p = grey[kind][n][y:y + SIDE, x:x + SIDE]; turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
        p = np.rot90(p, turn); p = np.fliplr(p) if mirror else p
        Image.fromarray(np.ascontiguousarray(p)).resize((SIDE * TIMES,) * 2, Image.BICUBIC).save(f"{folder}/piece_{i}.jpg", quality=90)
        key.append({"reader": r, "picture": i, "is": kind, "place": place, "name": n, "at": [y, x], "turn": turn, "mirror": mirror})
json.dump(key, open(f"{keys}/key.json", "w"), indent=0); print(len(key), "pieces,", len(shown), "a reader")

"""make_rank_saved.py SPEC.json OUT_FOLDER KEY_FOLDER : the kit of a comparison with whole saved scans as references. SPEC: "seed", "readers", "references" (how many a reader gets), "real" {name: picture} (many; no two readers get the same as long as they last), "eyes" {eye: {version: picture}}, "of_eyes" (how many eyes a reader gets).
As make_rank_raw.py otherwise: every reader has real_1.png ... and for every eye eye_K_A.png ..., one for a version, in a random order, all versions of an eye turned and mirrored alike; the files as they are, enlarged three times, a black square of 0.3 mm over one corner. The key goes to KEY_FOLDER/key.json."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
COVER = 30
def grey(p):
    im = np.asarray(Image.open(p).convert("L")); assert im.shape == (300, 300), (p, im.shape); return im
def shown(picture, turn, mirror):
    picture = picture.copy(); picture[:COVER, :COVER] = 0; picture = np.rot90(picture, turn); picture = np.fliplr(picture) if mirror else picture
    return Image.fromarray(np.ascontiguousarray(picture)).resize((900, 900), Image.BICUBIC)
spec = json.loads(Path(sys.argv[1]).read_text()); out, keys = Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True); keys.mkdir(parents=True)
rng = np.random.default_rng(int(spec["seed"])); real = {n: grey(p) for n, p in spec["real"].items()}; eyes = {e: {v: grey(p) for v, p in of.items()} for e, of in spec["eyes"].items()}
R, n = int(spec["readers"]), int(spec["references"]); order = rng.permutation(sorted(real)).tolist(); assert len(order) >= R * n; key, given = [], {e: 0 for e in eyes}
for reader in range(1, R + 1):
    f = out / f"reader_{reader}"; f.mkdir()
    for k, name in enumerate(order[(reader - 1) * n:reader * n], 1): shown(real[name], int(rng.integers(4)), bool(rng.integers(2))).save(f / f"real_{k}.png")
    some = sorted(eyes, key=lambda e: (given[e], rng.random()))[:int(spec["of_eyes"])]
    for k, e in enumerate(rng.permutation(some).tolist(), 1):
        given[e] += 1; turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
        for letter, v in zip("ABCDEFGH", rng.permutation(sorted(eyes[e])).tolist()):
            shown(eyes[e][v], turn, mirror).save(f / f"eye_{k}_{letter}.png"); key.append({"reader": reader, "eye_number": k, "letter": letter, "eye": e, "version": v})
(keys / "key.json").write_text(json.dumps(key, indent=1)); V = sorted(next(iter(eyes.values()))); print(len(key), "pictures;", len(eyes), "eyes in", len(V), "versions for", R, "readers; eyes given", given, "; A is", {v: sum(q["letter"] == "A" and q["version"] == v for q in key) for v in V})

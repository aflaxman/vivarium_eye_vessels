"""make_rank_raw.py SPEC.json OUT_FOLDER KEY_FOLDER : the kit of a comparison. SPEC: "seed", "readers", "real" {name: picture}, "eyes" {eye: {version: picture}}.
Every reader gets the references real_1.jpg ... and for every eye eye_K_A.jpg, eye_K_B.jpg ..., one for a version, in a random order of versions, all versions of an eye turned and mirrored alike. The greys stay as they are. All pictures are enlarged three times and have a black square of 0.36 mm over the corner that is the upper left one before the turning. The key goes to KEY_FOLDER/key.json, away from the kit."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
COVER, TIMES = 36, 3


def grey(p):
    im = np.asarray(Image.open(p).convert("L"))
    assert im.shape == (300, 300), (p, im.shape)
    return im


def shown(picture, turn, mirror):
    picture = picture.copy(); picture[:COVER, :COVER] = 0
    picture = np.rot90(picture, turn); picture = np.fliplr(picture) if mirror else picture
    return Image.fromarray(np.ascontiguousarray(picture)).resize((900, 900), Image.BICUBIC)


spec = json.loads(Path(sys.argv[1]).read_text()); out, keys = Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True); keys.mkdir(parents=True)
rng = np.random.default_rng(int(spec["seed"]))
real = {n: grey(p) for n, p in spec["real"].items()}
eyes = {e: {v: grey(p) for v, p in of.items()} for e, of in spec["eyes"].items()}
key = []
for reader in range(1, int(spec["readers"]) + 1):
    f = out / f"reader_{reader}"; f.mkdir()
    for k, n in enumerate(rng.permutation(sorted(real)).tolist(), 1):
        shown(real[n], int(rng.integers(4)), bool(rng.integers(2))).save(f / f"real_{k}.jpg", quality=88)
    for k, e in enumerate(rng.permutation(sorted(eyes)).tolist(), 1):
        turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
        for letter, v in zip("ABCDEFGH", rng.permutation(sorted(eyes[e])).tolist()):
            shown(eyes[e][v], turn, mirror).save(f / f"eye_{k}_{letter}.jpg", quality=88)
            key.append({"reader": reader, "eye_number": k, "letter": letter, "eye": e, "version": v})
(keys / "key.json").write_text(json.dumps(key, indent=1))
print(len(key), "pictures of", len(eyes), "eyes in", len(next(iter(eyes.values()))), "versions for", spec["readers"], "readers;", sum(q["letter"] == "A" and q["version"] == sorted(next(iter(eyes.values())))[0] for q in key), "times A is", sorted(next(iter(eyes.values())))[0])

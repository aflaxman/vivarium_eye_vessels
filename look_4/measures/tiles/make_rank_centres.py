"""As make_rank.py, but squares of 1.5 mm about the dark middle, enlarged five times: python make_rank_centres.py SPEC.json OUT_FOLDER"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path[:0] = ["/dev/shm/look2"]
from greys2 import at_the_tissue  # noqa: E402
from make_wholes import grey  # noqa: E402
from grain_mid import middle  # noqa: E402

def centre(picture: np.ndarray) -> np.ndarray:
    m = middle(np.asarray(picture, float) / 255.0)[0]
    y, x = nd.center_of_mass(m)
    n = picture.shape[0]; h = n // 4
    a, b = int(np.clip(round(y) - h, 0, n - 2 * h)), int(np.clip(round(x) - h, 0, n - 2 * h))
    return picture[a : a + 2 * h, b : b + 2 * h]

def shown(p: np.ndarray, turn: int, mirror: bool) -> Image.Image:
    p = np.rot90(p, turn); p = np.fliplr(p) if mirror else p
    return Image.fromarray(np.ascontiguousarray(p)).resize((5 * p.shape[1], 5 * p.shape[0]), Image.BICUBIC)

spec = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); (out / "key").mkdir(parents=True); rng = np.random.default_rng(int(spec["seed"])); ref = grey(spec["greys"])
real = {n: centre(at_the_tissue(grey(p), ref)) for n, p in spec["real"].items()}
eyes = {e: {v: centre(at_the_tissue(grey(p), ref)) for v, p in of.items()} for e, of in spec["eyes"].items()}
key = []
for reader in range(1, int(spec["readers"]) + 1):
    f = out / f"reader_{reader}"; f.mkdir()
    for k, n in enumerate(rng.permutation(sorted(real)).tolist(), start=1): shown(real[n], int(rng.integers(4)), bool(rng.integers(2))).save(f / f"real_{k}.jpg", quality=82)
    for k, e in enumerate(rng.permutation(sorted(eyes)).tolist(), start=1):
        turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
        for letter, v in zip("ABCDEFGH", rng.permutation(sorted(eyes[e])).tolist()): shown(eyes[e][v], turn, mirror).save(f / f"eye_{k}_{letter}.jpg", quality=82); key.append({"reader": reader, "eye_number": k, "letter": letter, "eye": e, "version": v})
(out / "key" / "key.json").write_text(json.dumps(key, indent=1)); print(len(key), "squares;", next(iter(real.values())).shape)

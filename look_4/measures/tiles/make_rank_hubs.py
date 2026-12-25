"""As make_rank.py, but for every picture a sheet of the six places where lines gather most (stars_now.py), squares of 0.6 mm enlarged five times: python make_rank_hubs.py SPEC.json OUT_FOLDER [SHEET.jpg]"""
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
from stars_now import CORNER, score, tensor, xx, yy  # noqa: E402
HALF, UP, GAP, COUNT = 30, 5, 8, 6

def places(raw: np.ndarray, apart: float = 45.0) -> list[tuple[int, int, float]]:
    d = np.asarray(raw, float); m, um = middle(d / 255.0); o = nd.distance_transform_edt(~m) * um; w = d[(o > 300) & ~CORNER].mean(); l, t = tensor(d / w); s = score(l * (o > 0), t, 20, 160)
    ok = (o > 250) & (np.minimum.reduce([yy, xx, 299 - yy, 299 - xx]) >= HALF + 1) & ~nd.binary_dilation(CORNER, iterations=HALF + 1); s = np.where(ok, s, -1.0); out = []
    while len(out) < COUNT:
        a, b = np.unravel_index(s.argmax(), s.shape)
        if s[a, b] <= 0: break
        g = nd.gaussian_filter(d, 2.0)[a - 4 : a + 5, b - 4 : b + 5]; q = np.unravel_index(g.argmax(), g.shape); y, x = np.clip((a - 4 + q[0], b - 4 + q[1]), HALF, 299 - HALF); out.append((int(y), int(x), float(s[a, b]))); s = np.where(np.hypot(yy - a, xx - b) < apart, -1.0, s)
    return out

def squares(path: str, ref: np.ndarray) -> list[np.ndarray]:
    raw = grey(path); p = at_the_tissue(raw, ref); at = places(raw)
    assert len(at) == COUNT, (path, len(at)); return [p[y - HALF : y + HALF, x - HALF : x + HALF] for y, x, _ in at]

def sheet(cut: list[np.ndarray], rng: np.random.Generator) -> Image.Image:
    side = 2 * HALF * UP; big = Image.new("L", (3 * side + 2 * GAP, 2 * side + GAP), 90)
    for i, k in enumerate(rng.permutation(len(cut)).tolist()):
        q = np.rot90(cut[k], int(rng.integers(4))); q = np.fliplr(q) if rng.integers(2) else q
        big.paste(Image.fromarray(np.ascontiguousarray(q)).resize((side, side), Image.BICUBIC), ((i % 3) * (side + GAP), (i // 3) * (side + GAP)))
    return big

if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); (out / "key").mkdir(parents=True); rng = np.random.default_rng(int(spec["seed"])); ref = grey(spec["greys"])
    real = {n: squares(p, ref) for n, p in spec["real"].items()}
    eyes = {e: {v: squares(p, ref) for v, p in of.items()} for e, of in spec["eyes"].items()}
    key = []
    for reader in range(1, int(spec["readers"]) + 1):
        f = out / f"reader_{reader}"; f.mkdir()
        for k, n in enumerate(rng.permutation(sorted(real)).tolist(), start=1): sheet(real[n], rng).save(f / f"real_{k}.jpg", quality=85)
        for k, e in enumerate(rng.permutation(sorted(eyes)).tolist(), start=1):
            for letter, v in zip("ABCDEFGH", rng.permutation(sorted(eyes[e])).tolist()): sheet(eyes[e][v], rng).save(f / f"eye_{k}_{letter}.jpg", quality=85); key.append({"reader": reader, "eye_number": k, "letter": letter, "eye": e, "version": v})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1)); print(len(key), "sheets of", COUNT)

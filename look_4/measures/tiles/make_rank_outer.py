"""As make_rank_hubs.py, but for every picture a sheet of three squares of 1 mm of its outer field, at the corners that no black square covers, enlarged four times: python make_rank_outer.py SPEC.json OUT_FOLDER"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from greys2 import at_the_tissue  # noqa: E402
from make_wholes import grey  # noqa: E402
CORNERS, SIDE, UP, GAP = ((4, 196), (196, 4), (196, 196)), 100, 4, 8

def squares(path: str, ref: np.ndarray) -> list[np.ndarray]:
    p = at_the_tissue(grey(path), ref); return [p[y : y + SIDE, x : x + SIDE] for y, x in CORNERS]

def sheet(cut: list[np.ndarray], rng: np.random.Generator) -> Image.Image:
    side = SIDE * UP; big = Image.new("L", (3 * side + 2 * GAP, side), 90)
    for i, k in enumerate(rng.permutation(3).tolist()):
        q = np.fliplr(cut[k]) if rng.integers(2) else cut[k]; q = np.flipud(q) if rng.integers(2) else q
        big.paste(Image.fromarray(np.ascontiguousarray(q)).resize((side, side), Image.BICUBIC), (i * (side + GAP), 0))
    return big

if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); (out / "key").mkdir(parents=True); rng = np.random.default_rng(int(spec["seed"])); ref = grey(spec["greys"])
    real = {n: squares(p, ref) for n, p in spec["real"].items()}; eyes = {e: {v: squares(p, ref) for v, p in of.items()} for e, of in spec["eyes"].items()}; key = []
    for reader in range(1, int(spec["readers"]) + 1):
        f = out / f"reader_{reader}"; f.mkdir()
        for k, n in enumerate(rng.permutation(sorted(real)).tolist(), start=1): sheet(real[n], rng).save(f / f"real_{k}.jpg", quality=88)
        for k, e in enumerate(rng.permutation(sorted(eyes)).tolist(), start=1):
            for letter, v in zip("ABCDEFGH", rng.permutation(sorted(eyes[e])).tolist()): sheet(eyes[e][v], rng).save(f / f"eye_{k}_{letter}.jpg", quality=88); key.append({"reader": reader, "eye_number": k, "letter": letter, "eye": e, "version": v})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1)); print(len(key), "sheets of 3")

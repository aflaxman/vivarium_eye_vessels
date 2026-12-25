"""Pictures for a ranking: some real pictures as references, and several versions of the same simulated eyes.

    python make_rank.py SPEC.json OUT_FOLDER

SPEC has "seed", "readers", "greys", "real" {name: picture} and "eyes" {eye: {version: picture}}.
Every reader gets the references real_1.png ... and for every eye the files eye_K_A.png, eye_K_B.png ...,
one for a version, in a random order of versions, all versions of an eye turned and mirrored alike. All
pictures have one distribution of greys outside the dark centre, are enlarged three times and have a
black square of 0.36 mm over the corner that is the upper left one before the turning. The key goes to
key/key.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from greys2 import at_the_tissue  # noqa: E402
from make_wholes import COVER, TIMES, grey  # noqa: E402


def shown(picture: np.ndarray, turn: int, mirror: bool) -> Image.Image:
    picture = picture.copy()
    picture[:COVER, :COVER] = 0
    picture = np.rot90(picture, turn)
    picture = np.fliplr(picture) if mirror else picture
    size = TIMES * picture.shape[0]
    return Image.fromarray(np.ascontiguousarray(picture)).resize((size, size), Image.BICUBIC)


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    (out / "key").mkdir(parents=True)
    rng = np.random.default_rng(int(spec["seed"]))
    reference = grey(spec["greys"])
    real = {n: at_the_tissue(grey(p), reference) for n, p in spec["real"].items()}
    eyes = {e: {v: at_the_tissue(grey(p), reference) for v, p in of.items()} for e, of in spec["eyes"].items()}
    key = []
    for reader in range(1, int(spec["readers"]) + 1):
        folder = out / f"reader_{reader}"
        folder.mkdir()
        for k, n in enumerate(rng.permutation(sorted(real)).tolist(), start=1):
            shown(real[n], int(rng.integers(4)), bool(rng.integers(2))).save(folder / f"real_{k}.jpg", quality=82)
        for k, e in enumerate(rng.permutation(sorted(eyes)).tolist(), start=1):
            turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
            for letter, v in zip("ABCDEFGH", rng.permutation(sorted(eyes[e])).tolist()):
                shown(eyes[e][v], turn, mirror).save(folder / f"eye_{k}_{letter}.jpg", quality=82)
                key.append({"reader": reader, "eye_number": k, "letter": letter, "eye": e, "version": v})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(len(key), "pictures of", len(eyes), "eyes in", len(next(iter(eyes.values()))), "versions for", spec["readers"], "readers")


if __name__ == "__main__":
    main()

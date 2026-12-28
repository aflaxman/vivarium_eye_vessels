"""Whole pictures of real and simulated eyes for a blind test, one file a picture.

    python make_wholes.py SPEC.json OUT_FOLDER

SPEC has "seed", "readers", "greys", "real" {name: picture}, "simulated" {name: picture} and
"simulated_a_reader". Every reader gets all real pictures and so many of the simulated ones, no
simulated eye in one version twice, in a random order, each turned by a multiple of 90 degrees and
mirrored at random, at one distribution of greys outside the dark centre, enlarged three times. A
black square of 0.36 mm covers the upper left corner of every picture before it is turned (one
article has a letter there). The key goes to key/key.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from greys2 import at_the_tissue  # noqa: E402

TIMES, COVER = 3, 36


def grey(path: str) -> np.ndarray:
    with Image.open(path) as image:
        array = np.asarray(image.convert("L"))
    if array.shape != (300, 300):
        raise SystemExit(f"not 300 x 300: {path}")
    return array


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    (out / "key").mkdir(parents=True)
    rng = np.random.default_rng(int(spec["seed"]))
    reference = grey(spec["greys"])
    pictures = {("real", n): at_the_tissue(grey(p), reference) for n, p in spec["real"].items()}
    pictures.update({("simulated", n): at_the_tissue(grey(p), reference) for n, p in spec["simulated"].items()})
    key = []
    names = sorted(spec["simulated"])
    given = {n: 0 for n in names}
    for reader in range(1, int(spec["readers"]) + 1):
        order = sorted(names, key=lambda n: (given[n], rng.random()))
        some = order[: int(spec["simulated_a_reader"])]
        for n in some:
            given[n] += 1
        shown = [("real", n) for n in sorted(spec["real"])] + [("simulated", n) for n in some]
        folder = out / f"reader_{reader}"
        folder.mkdir()
        for number, k in enumerate(rng.permutation(len(shown)).tolist(), start=1):
            picture = pictures[shown[k]].copy()
            picture[:COVER, :COVER] = 0
            turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
            picture = np.rot90(picture, turn)
            picture = np.fliplr(picture) if mirror else picture
            side = 300 * TIMES
            Image.fromarray(np.ascontiguousarray(picture)).resize((side, side), Image.BICUBIC).save(folder / f"picture_{number}.jpg", quality=88)
            key.append({"reader": reader, "picture": number, "is": shown[k][0], "name": shown[k][1], "turn": turn, "mirror": mirror})
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(len(key), "pictures for", spec["readers"], "readers;", given)


if __name__ == "__main__":
    main()

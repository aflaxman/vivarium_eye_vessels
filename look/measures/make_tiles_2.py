"""Tiles of real and simulated pictures for a blind test: real or simulated?

    python make_tiles.py SPEC.json OUT_FOLDER

SPEC has

  "seed"      a whole number: the draw of tiles, turns and places
  "readers"   how many readers; every reader gets sheets of its own
  "real"      {name: picture}: pictures of real eyes, 300 pixels a side of 3 mm; a value may be a
              list [picture, side in mm] for a picture that shows less than 3 mm, already at 10 um a
              pixel, and "barred" names corners that hold a letter
  "eyes"      {eye: {variant: picture}}: the variants of simulated eyes
  "real_tiles", "simulated_tiles"   tiles a reader
  "greys"     the picture whose distribution of greys every other picture is brought to
  "margin"    pixels that every tile keeps from the border of a picture (0)
  "barred"    {name of a real picture: [[left, upper, right, lower], ...]} in pixels

A tile is 100 pixels (1 mm) a side. The tiles of a picture lie on a grid of three by three; the
middle one, with the dark centre, is left out. No reader sees one place of a simulated eye twice,
whichever variant shows it, so that no course of a vessel gives a tile away. Every tile is turned
by a multiple of 90 degrees and may be mirrored, real and simulated alike. It writes for every
reader k the sheets reader_k/sheet_1.png ... (12 tiles each, four times enlarged, numbers under
them) and, in key/, what every tile is.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SIDE, TIMES, COLUMNS, ROWS = 100, 4, 4, 3
CORNERS = [(c, r) for r in (0, 100, 200) for c in (0, 100, 200) if (c, r) != (100, 100)]


def grey(path: str) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("L"))


def at_the_greys(picture: np.ndarray, of: np.ndarray) -> np.ndarray:
    counts = np.bincount(picture.ravel(), minlength=256).astype(float)
    share = (np.cumsum(counts) - 0.5 * counts) / counts.sum()
    ordered = np.sort(of.ravel()).astype(float)
    level = np.interp(share * (len(ordered) - 1), np.arange(len(ordered)), ordered)
    return np.clip(np.rint(level), 0, 255).astype(np.uint8)[picture]


def meets(box: tuple[int, int], barred: list[list[int]]) -> bool:
    x, y = box
    return any(x < b[2] and x + SIDE > b[0] and y < b[3] and y + SIDE > b[1] for b in barred)


def main() -> None:
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    (out / "key").mkdir(parents=True)
    rng = np.random.default_rng(int(spec["seed"]))
    reference = grey(spec["greys"])
    margin = int(spec.get("margin", 0))
    all_corners = [
        (c, r) for r in (margin, 100, 200 - margin) for c in (margin, 100, 200 - margin)
        if (c, r) != (100, 100)
    ]
    barred = spec.get("barred", {})
    real = {}
    for name, path in spec["real"].items():
        real[name] = at_the_greys(grey(path), reference)
    eyes = {
        eye: {v: at_the_greys(grey(p), reference) for v, p in variants.items()}
        for eye, variants in spec["eyes"].items()
    }
    names = sorted({v for variants in eyes.values() for v in variants})
    real_places = []
    for name, picture in real.items():
        high, wide = picture.shape
        corners = all_corners if wide == 300 else [
            (c, r) for r in (margin, high - SIDE - margin) for c in (margin, wide - SIDE - margin)
        ]
        real_places += [(name, c) for c in corners if not meets(c, barred.get(name, []))]
    places = [(eye, c) for eye in eyes for c in all_corners]
    given = {v: 0 for v in names}
    key = []
    for reader in range(1, int(spec["readers"]) + 1):
        order = [places[i] for i in rng.permutation(len(places))][: int(spec["simulated_tiles"])]
        tiles = []
        for eye, corner in order:
            able = [v for v in names if v in eyes[eye]]
            least = min(given[v] for v in able)
            choice = [v for v in able if given[v] == least]
            variant = choice[rng.integers(len(choice))]
            given[variant] += 1
            tiles.append(("simulated", variant, eye, corner, eyes[eye][variant]))
        some = [real_places[i] for i in rng.permutation(len(real_places))][: int(spec["real_tiles"])]
        tiles += [("real", name, name, corner, real[name]) for name, corner in some]
        tiles = [tiles[i] for i in rng.permutation(len(tiles))]
        folder = out / f"reader_{reader}"
        folder.mkdir()
        a_sheet = COLUMNS * ROWS
        for sheet in range((len(tiles) + a_sheet - 1) // a_sheet):
            part = tiles[sheet * a_sheet : (sheet + 1) * a_sheet]
            show = SIDE * TIMES
            image = Image.new("L", (COLUMNS * (show + 10) - 10, ROWS * (show + 30)), 70)
            pen = ImageDraw.Draw(image)
            for k, (what, variant, eye, corner, picture) in enumerate(part):
                number = sheet * a_sheet + k + 1
                x, y = corner
                cut = picture[y : y + SIDE, x : x + SIDE]
                turn, mirror = int(rng.integers(4)), bool(rng.integers(2))
                cut = np.rot90(cut, turn)
                cut = np.fliplr(cut) if mirror else cut
                tile = Image.fromarray(np.ascontiguousarray(cut)).resize((show, show), Image.BICUBIC)
                left, top = (k % COLUMNS) * (show + 10), (k // COLUMNS) * (show + 30)
                image.paste(tile, (left, top))
                pen.text((left + 6, top + show + 8), f"tile {number}", fill=235)
                key.append(
                    {
                        "reader": reader, "tile": number, "is": what, "variant": variant, "eye": eye,
                        "corner": list(corner), "turn": turn, "mirror": mirror,
                    }
                )
            image.save(folder / f"sheet_{sheet + 1}.png")
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(len(key), "tiles for", spec["readers"], "readers;", given)


if __name__ == "__main__":
    main()

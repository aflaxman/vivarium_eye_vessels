"""Sheets with squares of the outer field (1 mm) and of the centre (1.5 mm) of real and simulated pictures.

    python make_parts.py SPEC.json OUT_FOLDER

SPEC has "seed", "readers", "greys", "real" {name: picture}, "simulated" {name: picture}, "outer" (squares of
each kind a reader) and "centre" (the same). Sheet 1 has the outer squares, from the three corners that no black
square covers, sheet 2 the centres; numbers run through both. All pictures have one distribution of greys
outside the dark centre; squares are turned and mirrored at random. The key goes to key/key.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from greys2 import at_the_tissue  # noqa: E402
from make_wholes import grey  # noqa: E402

CORNERS = {"upper right": (4, 196), "lower left": (196, 4), "lower right": (196, 196)}


def sheet(squares: list[np.ndarray], first: int, times: int, columns: int) -> Image.Image:
    side = squares[0].shape[0] * times
    rows = -(-len(squares) // columns)
    page = Image.new("L", (columns * (side + 14) + 14, rows * (side + 44) + 14), 255)
    draw = ImageDraw.Draw(page)
    font = ImageFont.load_default(24)
    for i, s in enumerate(squares):
        x, y = 14 + (i % columns) * (side + 14), 14 + (i // columns) * (side + 44)
        draw.text((x + 2, y), str(first + i), fill=0, font=font)
        page.paste(Image.fromarray(np.ascontiguousarray(s)).resize((side, side), Image.BICUBIC), (x, y + 30))
    return page


def main() -> None:
    spec, out = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2])
    (out / "key").mkdir(parents=True)
    rng = np.random.default_rng(int(spec["seed"]))
    reference = grey(spec["greys"])
    of = {k: {n: at_the_tissue(grey(p), reference) for n, p in spec[k].items()} for k in ("real", "simulated")}
    turned = lambda s: (np.fliplr if rng.integers(2) else (lambda v: v))(np.rot90(s, int(rng.integers(4))))
    key = []
    for reader in range(1, int(spec["readers"]) + 1):
        folder, number = out / f"reader_{reader}", 1
        folder.mkdir()
        for part, count, times, columns in (("outer", int(spec["outer"]), 4, 4), ("centre", int(spec["centre"]), 3, 4)):
            chosen = []
            for kind, pictures in of.items():
                names = rng.permutation(sorted(pictures)).tolist()
                if part == "centre":
                    chosen += [(kind, n, "centre") for n in (names * 2)[:count]] if len(names) >= count else [(kind, n, "centre") for n in names]
                else:
                    left = {n: rng.permutation(sorted(CORNERS)).tolist() for n in names}
                    chosen += [(kind, n, left[n].pop()) for n in (names * 3)[:count]]
            squares = []
            for i in rng.permutation(len(chosen)):
                kind, n, where = chosen[i]
                y, x = CORNERS.get(where, (75, 75))
                side = 150 if where == "centre" else 100
                squares.append(turned(of[kind][n][y : y + side, x : x + side]))
                key.append({"reader": reader, "tile": number + len(squares) - 1, "kind": kind, "picture": n, "part": part, "where": where})
            sheet(squares, number, times, columns).save(folder / f"sheet_{1 if part == 'outer' else 2}.jpg", quality=90)
            number += len(squares)
    (out / "key" / "key.json").write_text(json.dumps(key, indent=1), encoding="utf-8")
    print(len(key), "squares,", number - 1, "a reader")


if __name__ == "__main__":
    main()

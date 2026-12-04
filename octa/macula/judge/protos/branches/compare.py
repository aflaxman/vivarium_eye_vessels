"""Sheet: slabs of a network through the crude instrument beside real open slabs at the same scale."""
from __future__ import annotations

import glob
import sys

import numpy as np
from PIL import Image, ImageDraw

import interchange as ix

DATA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data"


def real_open() -> list[tuple[str, Image.Image, Image.Image]]:
    """(label, superficial, deep) of three real 3 x 3 mm scans from open sets."""
    out = []
    for folder in ("20-29/2/ojo derecho", "30-39/1/ojo derecho"):
        base = f"{DATA}/octagon/unpacked/OCTAGON2.0/health_labeled/{folder}/"
        out.append((f"OCTAGON {folder.split('/')[0]} y (Topcon Triton), CC BY-NC 4.0",
                    Image.open(base + "angio3superf.tif").convert("L"), Image.open(base + "angio3prof.tif").convert("L")))
    for case in sorted(glob.glob(f"{DATA}/aroma/unpacked/AROMA_test/*/")):
        sup = glob.glob(case + "*3mmx3mm*_SuperficialAngioEnface__*.png")
        deep = glob.glob(case + "*3mmx3mm*_DeepAngioEnfaceProjectionRemoved__*.png")
        if sup and deep:
            out.append(("AROMA (Zeiss PLEX Elite 9000), CC BY 4.0", Image.open(sup[0]).convert("L"), Image.open(deep[0]).convert("L")))
            break
    return out


def sheet(prefix: str, path: str, size: int = 400) -> None:
    """Top row superficial, bottom row deep. The real "deep" slabs of these two instruments hold
    the intermediate and the deep bed together, so the model is shown twice: its deep bed alone
    and its intermediate and deep bed together (the slab 'deep_complex' of the kit)."""
    nodes, segments, meta = ix.load(prefix)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    sup = Image.fromarray(ix.render(nodes, segments, "superficial", centre, side, 304, seed=1))
    tiles = [("model (seed %d): superficial | deep bed alone" % meta["seed"], sup,
              Image.fromarray(ix.render(nodes, segments, "deep", centre, side, 304, seed=2))),
             ("model: superficial | intermediate + deep", sup,
              Image.fromarray(ix.render(nodes, segments, "deep_complex", centre, side, 304, seed=3)))] + real_open()
    pad, head = 8, 26
    canvas = Image.new("L", (len(tiles) * (size + pad) + pad, 2 * (size + head) + pad), 255)
    draw = ImageDraw.Draw(canvas)
    for k, (label, top, bottom) in enumerate(tiles):
        x = pad + k * (size + pad)
        draw.text((x, 6), label, fill=0)
        canvas.paste(top.resize((size, size), Image.LANCZOS), (x, head))
        draw.text((x, head + size + 6), "deep" if k else "deep (see heading)", fill=0)
        canvas.paste(bottom.resize((size, size), Image.LANCZOS), (x, 2 * head + size))
    canvas.save(path)


if __name__ == "__main__":
    sheet(sys.argv[1], sys.argv[2])

"""Slabs of a network through the fixed crude instrument beside real slabs at the same scale.

    python -I compare.py NETWORK_PREFIX[,NETWORK_PREFIX] OUT.png open DATA_ROOT
    python -I compare.py NETWORK_PREFIX[,NETWORK_PREFIX] OUT.png rose RESTRICTED_ROOT

Run with -I: the real images are downloaded data. With ``rose`` the sheet shows images of
the ROSE dataset and may only be written under the restricted folder (see its README); the
script refuses any other place.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent.parent / "kit")]

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import interchange as ix  # noqa: E402

TILE, GAP, TEXT, TOP = 608, 14, 50, 84


def fonts() -> tuple[ImageFont.ImageFont, ImageFont.ImageFont, ImageFont.ImageFont]:
    try:
        base = "/usr/share/fonts/truetype/dejavu/DejaVuSans"
        return ImageFont.truetype(base + ".ttf", 19), ImageFont.truetype(base + ".ttf", 15), ImageFont.truetype(base + "-Bold.ttf", 23)
    except OSError:
        default = ImageFont.load_default()
        return default, default, default


def model_tiles(prefix: str) -> list[tuple[str, str, Image.Image]]:
    nodes, segments, meta = ix.load(prefix)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    pixels = int(round(304 * side / 3.0))
    out = []
    for slab, title in (
        ("superficial", "superficial slab"),
        ("deep_complex", "deep complex (intermediate + deep)"),
        ("intermediate", "intermediate bed alone"),
        ("deep", "deep bed alone"),
    ):
        image = ix.render(nodes, segments, slab, centre, side, pixels, seed=meta["seed"])
        tile = Image.fromarray(image).resize((TILE, TILE), Image.NEAREST)
        density = meta["bed_traits"]["density"]
        out.append((f"model, seed {meta['seed']}: {title}",
                    f"crude instrument (ix.render); capillary density of this eye {density:.2f} of the mean", tile))
    return out


def real_tile(path: Path) -> Image.Image:
    image = Image.open(path).convert("L")
    return image.resize((TILE, TILE), Image.LANCZOS if image.size[0] != 304 else Image.NEAREST)


def open_rows(root: Path) -> list[list[tuple[str, str, Image.Image]]]:
    rows = []
    octagon = root / "octagon/unpacked/OCTAGON2.0/health_labeled"
    row = []
    for label, folder in (("A, 20 to 29 years", "20-29/1/ojo derecho"), ("B, 30 to 39 years", "30-39/1/ojo derecho")):
        for name, slab in (("angio3superf.tif", "superficial"), ("angio3prof.tif", "deep")):
            row.append((f"real, healthy eye {label}: {slab} slab", "OCTAGON (CC BY-NC 4.0), Topcon Triton, 3 x 3 mm", real_tile(octagon / folder / name)))
    rows.append(row)
    aroma = root / "aroma/unpacked/AROMA_test"
    row = []
    for label, folder in (("C", "<name of a scan removed>"), ("D", "<name of a scan removed>")):
        files = sorted((aroma / folder).iterdir())
        for pattern, slab in ((r"sn\d+_SuperficialAngioEnface__", "superficial"), (r"sn\d+_DeepAngioEnfaceProjectionRemoved__", "deep, projections removed")):
            path = next(p for p in files if re.search(pattern, p.name))
            row.append((f"real, healthy eye {label}: {slab}", "AROMA (CC BY 4.0), Zeiss PLEX Elite 9000, 3 x 3 mm", real_tile(path)))
    rows.append(row)
    return rows


def rose_rows(root: Path) -> list[list[tuple[str, str, Image.Image]]]:
    rows = []
    base = root / "rose/unpacked/ROSE/ROSE-1"
    for pair in (("01", "05"), ("08", "03")):
        row = []
        for subject in pair:
            for folder, slab in (("SVC", "superficial complex"), ("DVC", "deep complex")):
                path = next(p for p in (base / folder / "test" / "img").iterdir() if p.stem == subject)
                row.append((f"real, ROSE-1 test {subject}: {slab}", "ROSE-1 (restricted; Ma et al. 2021), RTVue XR Avanti, 3 x 3 mm", real_tile(path)))
        rows.append(row)
    return rows


def main() -> None:
    prefixes, out, mode, root = sys.argv[1].split(","), Path(sys.argv[2]).resolve(), sys.argv[3], Path(sys.argv[4])
    if mode == "rose":
        allowed = (root / "_sheets").resolve()
        if allowed not in out.parents:
            raise SystemExit(f"A sheet with ROSE images may only be written under {allowed}")
        rows, note = rose_rows(root), "RESTRICTED: shows ROSE images. Not for the repository, not for any document that leaves this session."
    else:
        rows, note = open_rows(root), ("Real slabs of open datasets, resized to the scale of the model tiles. Device slabs: superficial = inner limiting membrane to "
                                       "the inner plexiform layer; deep = from there to the outer plexiform layer (the model's deep complex).")
    rows = [model_tiles(prefix) for prefix in prefixes] + rows
    font, small, bold = fonts()
    columns = max(len(row) for row in rows)
    sheet = Image.new("RGB", (GAP + columns * (TILE + GAP), TOP + len(rows) * (TILE + TEXT + GAP)), "white")
    draw = ImageDraw.Draw(sheet)
    draw.text((GAP, 8), "Model slabs (above) beside real slabs (below) at the same scale: 3 x 3 mm at the fovea, 608 px a side", fill=(20, 20, 20), font=bold)
    draw.text((GAP, 36), note, fill=(150, 30, 30) if mode == "rose" else (90, 90, 90), font=small)
    draw.text((GAP, 56), "The model is seen through the crude instrument that is the same for every design (bright, thick lines, no loss of slow capillaries); "
              "the real slabs come from three instruments. Compare the pattern, not the grey levels.", fill=(90, 90, 90), font=small)
    for r, row in enumerate(rows):
        for c, (title, source, tile) in enumerate(row):
            left, upper = GAP + c * (TILE + GAP), TOP + r * (TILE + TEXT + GAP)
            draw.text((left, upper + 2), title, fill=(20, 20, 20), font=font)
            draw.text((left, upper + 27), source, fill=(100, 100, 100), font=small)
            sheet.paste(tile, (left, upper + TEXT))
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, optimize=True)
    print(out, sheet.size)


if __name__ == "__main__":
    main()

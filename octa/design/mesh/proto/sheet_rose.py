"""Simulated slabs beside slabs of the ROSE datasets (restricted: the sheet is written under
restricted/_sheets/mesh/ and nowhere else). Run with ``python -I``: the ROSE files are only
opened as images."""
from __future__ import annotations

import sys

ROOT = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
sys.path[:0] = [f"{ROOT}/design/mesh/proto", f"{ROOT}/design/kit", "/home/user/vivarium_eye_vessels/src"]

from pathlib import Path

from PIL import Image

import interchange as ix
import sheets

RESTRICTED = Path(ROOT) / "restricted"
OUT = RESTRICTED / "_sheets" / "mesh"


def main() -> None:
    size = 608
    images, meta = sheets.simulated(sheets.NETWORKS / "2001_fovea3", ("superficial", "intermediate", "deep"))
    columns = [(
        f"SIMULATED, seed {meta['seed']}, design 'mesh', crude instrument of the kit\n(3 x 3 mm on the fovea, 304 pixels, shown at twice the size)",
        [("superficial slab", sheets.tile(images[0], size)), ("intermediate slab", sheets.tile(images[1], size)), ("deep slab", sheets.tile(images[2], size))],
    )]
    rose_o = RESTRICTED / "rose_o/unpacked/ROSE-O/test/img"
    for number in ("1", "5"):
        tiles = []
        for slab, label in (("SVC", "superficial complex"), ("IVC", "intermediate"), ("DVC", "deep complex")):
            found = sorted((rose_o / slab).glob(f"{number}.*")) + sorted((rose_o / slab).glob(f"{int(number):02d}.*"))
            tiles.append((f"ROSE-O test image {number}: {label}", sheets.tile(Image.open(found[0]), size) if found else None))
        columns.append((f"REAL, RESTRICTED: ROSE-O (Optovue), test image {number}\nMa et al. 2021; for looking and measuring inside this project only", tiles))
    more, _ = sheets.simulated(sheets.NETWORKS / "2001_fovea3", ("superficial", "all", "deep_complex"))
    columns.append((
        f"SIMULATED, the same network, slabs as ROSE-1 has them\n(crude instrument of the kit)",
        [("superficial slab", sheets.tile(more[0], size)), ("all beds", sheets.tile(more[1], size)), ("slab 'deep_complex': intermediate and deep beds", sheets.tile(more[2], size))],
    ))
    rose_1 = RESTRICTED / "rose/unpacked/ROSE/ROSE-1"
    tiles = []
    for slab, label in (("SVC", "superficial complex"), ("SVC_DVC", "both complexes"), ("DVC", "deep complex")):
        found = sorted((rose_1 / slab / "test" / "img").glob("01.*"))
        tiles.append((f"ROSE-1 test image 01: {label}", sheets.tile(Image.open(found[0]), size) if found else None))
    columns.append(("REAL, RESTRICTED: ROSE-1 (Optovue RTVue XR, 3 x 3 mm), test image 01\nMa et al. 2021, IEEE TMI 40:928; not to leave this session", tiles))
    OUT.mkdir(parents=True, exist_ok=True)
    sheets.grid(columns, OUT / "compare_rose_2001_fovea3.png", size, "RESTRICTED: shows ROSE images. Keep under restricted/_sheets/. All tiles 3 x 3 mm at the same scale.")
    print(OUT / "compare_rose_2001_fovea3.png")


if __name__ == "__main__":
    main()

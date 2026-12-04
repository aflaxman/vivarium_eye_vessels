"""Private review sheets of the finished tiles (python -I -B review_sheets.py). They show the key: they stay in
panel_work/review/ and are for the maker of the panel only.

  review/keyed_<kind>_<slab>.png   row 1 real, row 2 physics, row 3 export; columns: the six eyes
                                   (rendered: mesh 2001, mesh 57, units 2001, units 57, growth 2001, growth 57)
  review/blind_<n>.png             the tiles in panel order, 12 per sheet, no key
  review/full_<tile>.png           copies are not made: open tiles/tile_xxx.png itself
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

WORK = Path(__file__).resolve().parent.parent
TILES, KEY = WORK.parent / "tiles", WORK.parent / "key"
OUT = WORK / "review"
OUT.mkdir(exist_ok=True)
key = json.loads((KEY / "key.json").read_text())
HALF = 304


def small(name: str) -> np.ndarray:
    return np.asarray(Image.open(TILES / name).resize((HALF, HALF), Image.BOX))


def sheet(rows: list[list[str]], path: Path) -> None:
    gap = 6
    h = len(rows) * HALF + (len(rows) - 1) * gap
    w = max(len(r) for r in rows) * HALF + (max(len(r) for r in rows) - 1) * gap
    canvas = np.full((h, w), 128, np.uint8)
    for i, row in enumerate(rows):
        for j, name in enumerate(row):
            canvas[i * (HALF + gap) : i * (HALF + gap) + HALF, j * (HALF + gap) : j * (HALF + gap) + HALF] = small(name)
    Image.fromarray(canvas).save(path)


order = {("mesh", 2001): 0, ("mesh", 57): 1, ("units", 2001): 2, ("units", 57): 3, ("growth", 2001): 4, ("growth", 57): 5}
listing = {}
for kind, word in (("triton", "Triton"), ("plex", "PLEX")):
    for slab in ("superficial", "deep"):
        mine = [k for k in key if word in k["device"] and k["slab"] == slab]
        real = sorted([k for k in mine if k["real_or_rendered"] == "real"], key=lambda k: k["eye"])
        rows = [[k["tile"] for k in real]]
        for proto in ("physics", "export"):
            rendered = sorted([k for k in mine if k["source_or_instrument"] == proto], key=lambda k: order[(k["capillary_design"], k["eye"])])
            rows.append([k["tile"] for k in rendered])
        sheet(rows, OUT / f"keyed_{kind}_{slab}.png")
        listing[f"keyed_{kind}_{slab}.png"] = rows
names = [k["tile"] for k in key]
for n in range(0, len(names), 12):
    chunk = names[n : n + 12]
    sheet([chunk[0:4], chunk[4:8], chunk[8:12]], OUT / f"blind_{n // 12 + 1}.png")
    listing[f"blind_{n // 12 + 1}.png"] = [chunk[0:4], chunk[4:8], chunk[8:12]]
(OUT / "listing.json").write_text(json.dumps(listing, indent=1))
print("sheets in", OUT)

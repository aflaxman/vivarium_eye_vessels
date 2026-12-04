"""Sheets of the update: a real picture beside eye 6001 of each design, the form of version 1 beside the new one.

    python -I -B make_sheets_update.py [DEVICE ...] [out=FOLDER]
    python -I -B make_sheets_update.py restricted     AngioVue with two ROSE-1 training scans as the real pictures:
                                                      written under octa/restricted/_sheets/round2_judging/ and
                                                      nowhere else (the names end in _rose); never without the word
        -> FOLDER/sheet_vl_DEVICE.png            the whole field, superficial and deep
           FOLDER/pixels_vl_superficial_DEVICE.png the middle 1.2 mm, every pixel shown as 3 x 3
           FOLDER/pixels_vl_deep_DEVICE.png

The renders are read from renders/DEVICE/VARIANT/NET__s1__SLAB.png, which measure_update.py wrote (noise seed
1); nothing is rendered here. Rows: real, then units (round 1), lobules, sprouts, fitted, each eye 6001.
Columns of the whole-field sheet: superficial "all" (every capillary, version 1) | "vl" | "vl" without the
drawn vessels under 15 um and without the bed of the nerve fibre layer | the same three for the deep slab.
The sheets at the size of pixels add the form "vlb" (trains) where it was rendered.

Open pictures only: OCTAGON (Topcon Triton; CC BY-NC 4.0), AROMA (Zeiss PLEX Elite 9000; CC BY 4.0), regions
1 to 30 of Giarratano et al. (Optovue AngioVue; CC BY 4.0). No ROSE picture is opened by this script. No
subject code or date is printed.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
RENDER = HERE.parent
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402

sys.path.append(str(RENDER))
from instrument_stats import rd  # noqa: E402

ROWS = (("units (round 1)", "units_6001"), ("lobules", "lobules_6001"), ("sprouts", "sprouts_6001"), ("fitted", "fitted_6001"))
WHOLE = (("all", "version 1: every capillary"), ("vl", "vl"), ("vl_fd15", "PROBE (no model of a network): vl, no drawn vessel under 15 um, no nerve fibre bed"))
PIXELS = {
    "superficial": (("all", "version 1: every capillary"), ("vl", "vl"), ("vl_fd15", "PROBE: vl, drawn < 15 um and nerve fibre bed out"), ("vlb_fd15", "PROBE: vlb (trains), the same switches")),
    "deep": (("all", "version 1: every capillary"), ("vl", "vl"), ("vlb", "vlb (trains)"), ("vl_fd15", "PROBE: vl, drawn < 15 um and nerve fibre bed out")),
}
STRIP, GAP, ZOOM, MIDDLE_MM = 18, 6, 3, 1.2


def caption(width: int, text: str) -> np.ndarray:
    strip = Image.new("L", (width, STRIP), 255)
    ImageDraw.Draw(strip).text((4, 3), text, fill=0)
    return np.asarray(strip)


def fit(img: np.ndarray, side: int) -> np.ndarray:
    tile = np.full((side, side), 255, dtype=np.uint8)
    h, w = min(img.shape[0], side), min(img.shape[1], side)
    r, c = (side - h) // 2, (side - w) // 2
    tile[r : r + h, c : c + w] = img[:h, :w]
    return tile


def note(side: int, lines: list[str]) -> np.ndarray:
    tile = Image.new("L", (side, side), 235)
    draw = ImageDraw.Draw(tile)
    for i, line in enumerate(lines):
        draw.text((10, 10 + 14 * i), line, fill=0)
    return np.asarray(tile)


def middle(img: np.ndarray, um: float) -> np.ndarray:
    """The middle MIDDLE_MM of a picture, every pixel as ZOOM x ZOOM."""
    n = int(round(1000.0 * MIDDLE_MM / um))
    r, c = (img.shape[0] - n) // 2, (img.shape[1] - n) // 2
    return np.kron(img[r : r + n, c : c + n], np.ones((ZOOM, ZOOM), dtype=np.uint8))


RESTRICTED_SHEETS = HERE.parents[3] / "restricted" / "_sheets" / "round2_judging"
RESTRICTED = False  # set by the word "restricted" alone: ROSE-1 pictures as the real row, output under RESTRICTED_SHEETS


def real_pictures(name: str) -> tuple[dict, str]:
    """slab -> list of real pictures (whole exports), and what they are. AngioVue: regions only."""
    if RESTRICTED:
        assert name == "angiovue_3mm"
        items = [i for i in rd.scans("angiovue_3mm") if i["key"].startswith("train_")]
        picks = [items[2], items[17]]
        return {slab: [rd.read_grey(p["slabs"][slab]).astype(np.uint8) for p in picks] for slab in ("superficial", "deep")}, "real: ROSE-1, two scans of the training folders (RESTRICTED: this sheet must stay in restricted/_sheets)"
    if name == "triton_3mm":
        items = rd.scans(name)
        picks = [items[5], items[22]]
        return {slab: [rd.read_grey(p["slabs"][slab]).astype(np.uint8) for p in picks] for slab in ("superficial", "deep")}, "real: OCTAGON (Topcon Triton, healthy, 3 mm), two eyes"
    if name == "plex_3mm":
        items = rd.scans(name, quality=("Good",))
        picks = [items[7], items[61]]
        return {slab: [rd.read_grey(p["slabs"][slab]).astype(np.uint8) for p in picks] for slab in ("superficial", "deep")}, "real: AROMA (Zeiss PLEX Elite 9000, 3 mm, graded Good), two scans; deep with projections removed"
    regions = {i["key"]: i for i in rd.scans("angiovue_regions") if int(i["key"]) <= 30}
    mosaics = []
    for group in (range(1, 10), range(10, 19)):
        mosaic = np.full((3 * 93 + 1, 3 * 93 + 1), 255, dtype=np.uint8)
        for n, key in enumerate(group):
            img = rd.read_grey(regions[str(key)]["slabs"]["superficial"]).astype(np.uint8)
            r, c = divmod(n, 3)
            mosaic[1 + 93 * r : 92 + 93 * r, 1 + 93 * c : 92 + 93 * c] = img
        mosaics.append(mosaic)
    singles = [rd.read_grey(regions[str(key)]["slabs"]["superficial"]).astype(np.uint8) for key in (1, 2, 3, 4)]
    return {"superficial": mosaics, "regions": singles, "deep": []}, "real: regions of Giarratano et al. (AngioVue, superficial, 0.9 mm each; regions 1 to 18), same pixel size as the renders; no open real deep slab of this device"


def render_of(name: str, variant: str, net: str, slab: str) -> np.ndarray | None:
    path = HERE / "renders" / name / variant / f"{net}__s1__{slab}.png"
    return np.asarray(Image.open(path)) if path.exists() else None


def assemble(rows: list[list[np.ndarray]], captions: list[str], side: int, head: list[str]) -> np.ndarray:
    width = len(rows[0]) * side + (len(rows[0]) - 1) * GAP
    parts = [caption(width, text) for text in head]
    for text, tiles in zip(captions, rows):
        parts.append(caption(width, text))
        line = []
        for i, tile in enumerate(tiles):
            line.append(tile)
            if i < len(tiles) - 1:
                line.append(np.full((side, GAP), 255, dtype=np.uint8))
        parts.append(np.hstack(line))
    return np.vstack(parts)


def whole_sheet(name: str, out: Path) -> Path:
    dev = R.device(name)
    side = max(dev.pixels, 304)
    real, what = real_pictures(name)
    blank = note(side, ["No open real picture of the deep slab", "of this device on disk.", "", "ROSE-1 is restricted: its pictures are", "compared in numbers only."])
    spare = note(side, ["(two real pictures per slab)"])
    sup = [fit(img, side) for img in real["superficial"][:2]]
    deep = [fit(img, side) for img in real["deep"][:2]] or [blank, blank]
    rows, captions = [sup + [spare] + deep + [spare]], [what + ": superficial, superficial, -, deep, deep, -"]
    for label, net in ROWS:
        tiles = []
        for slab in ("superficial", "deep"):
            for variant, _ in WHOLE:
                img = render_of(name, variant, net, slab)
                tiles.append(fit(img, side) if img is not None else note(side, ["not rendered"]))
        rows.append(tiles)
        captions.append(f"{label}, eye 6001: " + " | ".join(f"{slab}: {text}" for slab in ("superficial", "deep") for _, text in WHOLE))
    head = [f"{name}: {dev.pixels} px, {dev.pitch_um:.2f} um per pixel. Renders: octa_render.py version 2, noise seed 1. 'vl': looks of a lumen by its height, the estimate's law of a look, no loss; its floor, deep slab and white fitted under it."]
    path = out / f"sheet_vl_{name}{'_rose' if RESTRICTED else ''}.png"
    Image.fromarray(assemble(rows, captions, side, head)).save(path)
    return path


def pixel_sheet(name: str, slab: str, out: Path) -> Path:
    dev = R.device(name)
    um = dev.pitch_um
    side = int(round(1000.0 * MIDDLE_MM / um)) * ZOOM
    real, what = real_pictures(name)
    columns = PIXELS[slab]
    if real.get(slab) and (name != "angiovue_3mm" or RESTRICTED):
        first = [fit(middle(img, um), side) for img in real[slab][:2]]
        first_caption = f"{what}: the middle {MIDDLE_MM} mm of the {slab} slab, twice"
    elif slab == "superficial":
        first = [fit(np.kron(img, np.ones((ZOOM, ZOOM), dtype=np.uint8)), side) for img in real["regions"][:2]]
        first_caption = "real: two regions of Giarratano et al. (0.9 mm, beside or on the fovea), every pixel as 3 x 3; the renders show the middle 1.2 mm"
    else:
        first = [note(side, ["No open real picture of the deep slab", "of this device on disk."])] * 2
        first_caption = "real: none (ROSE-1 is restricted; numbers only)"
    filler = note(side, [""])
    rows, captions = [first + [filler] * (len(columns) - 2)], [first_caption]
    for label, net in ROWS:
        tiles = []
        for variant, _ in columns:
            img = render_of(name, variant, net, slab)
            tiles.append(fit(middle(img, um), side) if img is not None else note(side, ["not rendered"]))
        rows.append(tiles)
        captions.append(f"{label}, eye 6001, {slab}: " + " | ".join(text for _, text in columns))
    head = [f"{name}, {slab} slab at the size of pixels: the middle {MIDDLE_MM} mm, every pixel ({um:.2f} um) shown as {ZOOM} x {ZOOM}. Renders: octa_render.py version 2, noise seed 1."]
    path = out / f"pixels_vl_{slab}_{name}{'_rose' if RESTRICTED else ''}.png"
    Image.fromarray(assemble(rows, captions, side, head)).save(path)
    return path


def main() -> None:
    global RESTRICTED
    names = [a for a in sys.argv[1:] if "=" not in a] or ["angiovue_3mm", "triton_3mm", "plex_3mm"]
    options = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
    out = Path(options.get("out", HERE / "sheets"))
    if names == ["restricted"]:
        RESTRICTED, names, out = True, ["angiovue_3mm"], RESTRICTED_SHEETS
    assert "restricted" not in names, "the word restricted stands alone"
    out.mkdir(parents=True, exist_ok=True)
    for name in names:
        print(whole_sheet(name, out), pixel_sheet(name, "superficial", out), pixel_sheet(name, "deep", out), flush=True)


if __name__ == "__main__":
    main()

"""Sheets: a real picture beside the chain as specified and the best model; tracings by the common tracer.

    python sheets_m.py BEST_ANGIOVUE BEST_TRITON [EYE]      -> sheets/*.png

No ROSE picture is read or drawn. Real pictures: OCTAGON (Topcon Triton 3 mm, healthy, CC BY-NC 4.0) and, for
the AngioVue geometry, a region of the development part of Giarratano et al. (regions 1 to 30; superficial
slab only, 0.9 mm). There is no open real deep slab of an AngioVue 3 mm scan on disk, so that panel shows
renderings only and says so.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import cont_measures as cm  # noqa: E402
import pictures as pc  # noqa: E402
import run_measure as rm  # noqa: E402
import tracer as tr  # noqa: E402

RENDERS = HERE / "work" / "renders"
SHEETS = HERE / "sheets"
SHEETS.mkdir(exist_ok=True)
rd = pc.rd


def grey(path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L"))


def big(img: np.ndarray, zoom: int) -> np.ndarray:
    return np.kron(np.asarray(img, np.uint8), np.ones((zoom, zoom), np.uint8))


def sheet(columns: list, rows: list, cells: dict, zoom: int, name: str, note: str) -> None:
    """cells[(row, column)] = 2-D uint8 or RGB array, or None."""
    first = next(v for v in cells.values() if v is not None)
    h, w = first.shape[0] * zoom, first.shape[1] * zoom
    pad, top, left = 8, 34, 26
    canvas = Image.new("RGB", (left + len(columns) * (w + pad), top + len(rows) * (h + pad) + 44), (18, 18, 18))
    draw = ImageDraw.Draw(canvas)
    for j, c in enumerate(columns):
        draw.text((left + j * (w + pad) + 4, 10), c, fill=(235, 235, 235))
    for i, r in enumerate(rows):
        draw.text((4, top + i * (h + pad) + 4), r[:3], fill=(235, 235, 235))
        for j, c in enumerate(columns):
            img = cells.get((r, c))
            if img is None:
                draw.text((left + j * (w + pad) + 20, top + i * (h + pad) + h // 2), "no open real picture of this slab", fill=(170, 170, 170))
                continue
            arr = np.asarray(img)
            tile = Image.fromarray(big(arr, zoom)) if arr.ndim == 2 else Image.fromarray(np.kron(arr, np.ones((zoom, zoom, 1), np.uint8)))
            canvas.paste(tile.convert("RGB"), (left + j * (w + pad), top + i * (h + pad)))
    draw.text((left, top + len(rows) * (h + pad) + 6), note[:230], fill=(200, 200, 200))
    draw.text((left, top + len(rows) * (h + pad) + 22), note[230:460], fill=(200, 200, 200))
    canvas.save(SHEETS / name)
    print("wrote", SHEETS / name, canvas.size)


def traced(img: np.ndarray, um: float, device: str | None) -> np.ndarray:
    """The tracer's drawing (0.25 W) in white, its free ends in red, on black."""
    img = np.asarray(img, float)
    region = rd.valid_mask(device, img.shape) if device else None
    lines = tr.trace(img, um, region=region)
    st = cm.set_measures(lines, region, um).get("_set")
    out = np.zeros(img.shape + (3,), np.uint8)
    out[lines] = (255, 255, 255)
    if st is not None:
        end = st["degree"] <= 1
        for r, c in zip(st["rows"][end], st["cols"][end]):
            out[max(r - 1, 0) : r + 2, max(c - 1, 0) : c + 2] = (255, 60, 60)
    return out


def crop(img: np.ndarray, row: int, col: int, size: int) -> np.ndarray:
    r0, c0 = max(0, min(row - size // 2, img.shape[0] - size)), max(0, min(col - size // 2, img.shape[1] - size))
    return img[r0 : r0 + size, c0 : c0 + size]


def main() -> None:
    best = {"angiovue_3mm": sys.argv[1], "triton_3mm": sys.argv[2]}
    eye = sys.argv[3] if len(sys.argv) > 3 else "6001"
    # ---- Triton geometry: a real OCTAGON eye, whole field of 3 mm
    items = rd.scans("triton_3mm")
    item = items[7]
    um_t = item["um"]
    real = {slab: rd.read_grey(p) for slab, p in item["slabs"].items()}
    for design in ("lobules", "sprouts", "units"):
        net = f"{design}_{eye}_3"
        cells, cells_tr = {}, {}
        cols = [f"real: OCTAGON, one healthy eye ({item['key']})", "chain as specified (A0)", f"best model ({best['triton_3mm']})"]
        for slab in ("superficial", "deep"):
            pics = [real.get(slab), grey(RENDERS / "triton_3mm" / "A0" / f"{net}__s1__{slab}.png"), grey(RENDERS / "triton_3mm" / best["triton_3mm"] / f"{net}__s1__{slab}.png")]
            for c, p in zip(cols, pics):
                cells[(slab, c)] = None if p is None else crop(np.asarray(p), p.shape[0] // 2 + 40, p.shape[1] // 2 + 40, 220)
                cells_tr[(slab, c)] = None if p is None else crop(traced(p, um_t, "triton_3mm"), p.shape[0] // 2 + 40, p.shape[1] // 2 + 40, 220)
        sheet(cols, ["superficial", "deep"], cells, 2, f"triton_{design}_{eye}.png", f"Topcon Triton 3 mm geometry, 2.06 mm of the field, one acquisition each. Rendered: design '{design}', eye {eye}. Rows: superficial, deep slab. The reader of this sheet was an AI vision model.")
        sheet(cols, ["superficial", "deep"], cells_tr, 2, f"tracings_triton_{design}_{eye}.png", "The same pictures drawn by the common tracer (centre lines at 0.25 of the white level, nothing removed); free ends in red. Rows: superficial, deep slab.")
    # ---- AngioVue geometry: a Giarratano region of the development part (0.9 mm) beside cut-outs of the renderings
    regions = [it for it in pc.giarratano() if it["key"] in ("7", "12")]
    um_a = regions[0]["um"]
    um_r = rd.UM["angiovue_3mm"]
    for design in ("lobules", "sprouts", "units"):
        net = f"{design}_{eye}_3"
        cols = ["real: Giarratano region (development part)", "chain as specified (A0)", f"best model ({best['angiovue_3mm']})"]
        cells, cells_tr = {}, {}
        sup = {v: grey(RENDERS / "angiovue_3mm" / v / f"{net}__s1__superficial.png") for v in ("A0", best["angiovue_3mm"])}
        deep = {v: grey(RENDERS / "angiovue_3mm" / v / f"{net}__s1__deep.png") for v in ("A0", best["angiovue_3mm"])}
        reg = pc.regions(sup["A0"], um_r, "angiovue_3mm")
        tiles = {v: rm.region_tiles(np.asarray(img), reg["zone_row"], reg["zone_col"]) for v, img in sup.items()}
        tiles_deep = {v: rm.region_tiles(np.asarray(img), reg["zone_row"], reg["zone_col"]) for v, img in deep.items()}
        for row_name, region, tile in (("superficial, beside the fovea (1)", regions[0], "left"), ("superficial, beside the fovea (2)", regions[1], "up")):
            real_img = rd.read_grey(region["slabs"]["superficial"])
            pics = [real_img, tiles["A0"][tile], tiles[best["angiovue_3mm"]][tile]]
            for c, p in zip(cols, pics):
                cells[(row_name, c)] = np.asarray(p)[:91, :91]
                cells_tr[(row_name, c)] = traced(np.asarray(p)[:91, :91], um_a if c.startswith("real") else um_r, None)
        row_name = "deep, beside the fovea"
        for c, p in zip(cols, [None, tiles_deep["A0"]["left"], tiles_deep[best["angiovue_3mm"]]["left"]]):
            cells[(row_name, c)] = None if p is None else np.asarray(p)[:91, :91]
            cells_tr[(row_name, c)] = None if p is None else traced(np.asarray(p)[:91, :91], um_r, None)
        rows = ["superficial, beside the fovea (1)", "superficial, beside the fovea (2)", "deep, beside the fovea"]
        sheet(cols, rows, cells, 4, f"angiovue_{design}_{eye}.png", f"Optovue AngioVue 3 mm geometry, regions of 0.9 mm beside the fovea, one acquisition each. Rendered: design '{design}', eye {eye}. Rows: two superficial regions, one deep region (no open real deep slab on disk; no ROSE picture is shown).")
        sheet(cols, rows, cells_tr, 4, f"tracings_angiovue_{design}_{eye}.png", "The same regions drawn by the common tracer (centre lines at 0.25 of the white level); free ends in red.")


if __name__ == "__main__":
    main()

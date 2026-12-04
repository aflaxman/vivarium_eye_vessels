"""Sheets with crops that show each finding. No ROSE picture is read here.

    python sheets.py cuts DEVICE      a real and a rendered scan cut at 0.25 and 0.4 W, with the closed cells filled
    python sheets.py lines DEVICE     the same crops with their line sets, coloured by how they hang in the net
    python sheets.py tracer           Giarratano regions: picture, hand tracing, tracer; a rendered region beside them
    python sheets.py pairs SET        two acquisitions of one eye and what one shows that the other does not

Crops are 1.2 mm wide, shown four times enlarged without interpolation. Real pictures: OCTAGON
(CC BY-NC 4.0), AROMA (CC BY 4.0), Cardiff (CC BY 4.0), Giarratano et al. (CC BY 4.0).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import pairs
import pictures as pc
import tracer as tr

HERE = Path(__file__).resolve().parent.parent
SHEETS = HERE / "sheets"
RENDERS = HERE / "work" / "renders"
rd = pc.rd
BLUE, ORANGE, AQUA, WHITE, INK, MUTED = (37, 125, 224), (244, 114, 48), (0, 184, 148), (255, 255, 255), (25, 25, 25), (102, 102, 102)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ZOOM = 4


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT, size)


def grey_rgb(a: np.ndarray) -> np.ndarray:
    g = np.clip(a, 0, 255).astype(np.uint8)
    return np.stack([g, g, g], axis=-1)


def cells_rgb(img: np.ndarray, um: float, cut: float, closing: bool = False) -> np.ndarray:
    """Bright phase white, closed cells of the ground blue, the rest of the ground black."""
    w = cm.white(img)
    bright = img >= cut * w
    if closing:
        bright = ndi.binary_closing(bright, structure=cm.EIGHT)
    ground = ~bright
    labels, count = ndi.label(ground, structure=cm.FOUR)
    size = np.bincount(labels.ravel(), minlength=count + 1) * um * um
    frame = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    closed = (size >= cm.CELL_LEAST_UM2) & (size <= cm.CELL_MOST_UM2)
    closed[frame] = False
    closed[0] = False
    out = np.zeros(img.shape + (3,), dtype=np.uint8)
    out[bright] = WHITE
    out[closed[labels]] = BLUE
    return out


def lines_rgb(img: np.ndarray, um: float, cut: float, region: np.ndarray | None = None) -> np.ndarray:
    """The line set at a cut on a dark ground: links white, spurs aqua, islands orange."""
    w = cm.white(img)
    c = cm.crests(img, um, region, w)
    ls = cm.line_set(c, cut * w, region, um)
    out = np.full(img.shape + (3,), 28, dtype=np.uint8)
    s = ls.get("_set")
    if s is None:
        return out
    rows, cols, table, degree = s["rows"], s["cols"], s["table"], s["degree"]
    stretch = cm.stretches_of(table, degree)
    fork = np.zeros(img.shape, dtype=bool)
    fork[rows[degree >= 3], cols[degree >= 3]] = True
    cluster = ndi.label(fork, structure=cm.EIGHT)[0][rows, cols]
    src, dst = np.repeat(np.arange(len(rows)), 8), table.ravel()
    pair = (dst >= 0) & (stretch[src] > 0)
    pair[pair] &= cluster[dst[pair]] > 0
    touching = np.unique(np.stack([stretch[src[pair]], cluster[dst[pair]]], axis=1), axis=0) if pair.any() else np.zeros((0, 2), dtype=int)
    attached = np.bincount(touching[:, 0], minlength=int(stretch.max()) + 1)
    colour = np.array([ORANGE, AQUA, WHITE])[np.minimum(attached[stretch], 2)]
    colour[stretch == 0] = WHITE
    out[rows, cols] = colour
    return out


def enlarge(rgb: np.ndarray, zoom: int = ZOOM) -> Image.Image:
    return Image.fromarray(rgb).resize((rgb.shape[1] * zoom, rgb.shape[0] * zoom), Image.NEAREST)


def compose(rows: list[tuple[str, list[np.ndarray]]], column_titles: list[str], title: str, note: str, out: Path, zoom: int = ZOOM) -> None:
    tile_w, tile_h = rows[0][1][0].shape[1] * zoom, rows[0][1][0].shape[0] * zoom
    pad, side, head, foot = 10, 210, 96, 64
    width = side + len(column_titles) * (tile_w + pad) + pad
    height = head + len(rows) * (tile_h + pad) + foot
    sheet = Image.new("RGB", (width, height), WHITE)
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 10), title, fill=INK, font=font(22))
    for j, text in enumerate(column_titles):
        draw.text((side + pad + j * (tile_w + pad), head - 34), text, fill=INK, font=font(16))
    for i, (label, tiles) in enumerate(rows):
        y = head + i * (tile_h + pad)
        for k, part in enumerate(label.split("\n")):
            draw.text((pad, y + 6 + 22 * k), part, fill=INK if k == 0 else MUTED, font=font(16 if k == 0 else 14))
        for j, tile in enumerate(tiles):
            sheet.paste(enlarge(tile, zoom), (side + pad + j * (tile_w + pad), y))
    for k, part in enumerate(note.split("\n")):
        draw.text((pad, height - foot + 8 + 20 * k), part, fill=MUTED, font=font(14))
    SHEETS.mkdir(exist_ok=True)
    sheet.save(out)
    print(out, sheet.size)


def crop_box(reg: dict, um: float, shape: tuple, side_mm: float = 1.2, where: tuple = (-0.2, -0.95)) -> tuple[slice, slice]:
    """A box of side_mm whose centre lies `where` (mm: down, right) from the centre of the zone."""
    n = int(round(side_mm * 1000.0 / um))
    r = int(round(reg["zone_row"] + where[0] * 1000.0 / um - n / 2))
    c = int(round(reg["zone_col"] + where[1] * 1000.0 / um - n / 2))
    r, c = min(max(r, 0), shape[0] - n), min(max(c, 0), shape[1] - n)
    return slice(r, r + n), slice(c, c + n)


def real_example(device: str, index: int) -> dict:
    items = rd.scans(device, quality=("Good",)) if device.startswith("plex") else rd.scans(device)
    item = items[index]
    return {slab: rd.read_grey(p).astype(float) for slab, p in item["slabs"].items() if slab in ("superficial", "deep")}


def rendered_example(device: str, net: str, seed: int = 1) -> dict:
    return {slab: rd.read_grey(RENDERS / device / f"{net}__s{seed}__{slab}.png").astype(float) for slab in ("superficial", "deep")}


NAMES = {"triton_3mm": "Topcon Triton 3 mm", "plex_3mm": "Zeiss PLEX Elite 3 mm", "angiovue_3mm": "Optovue AngioVue 3 mm"}
REAL_SET = {"triton_3mm": "OCTAGON", "plex_3mm": "AROMA"}
REAL_INDEX = {"triton_3mm": 6, "plex_3mm": 3}


def medians_note(device: str) -> str:
    """The medians of the closed share over all eyes of the set, from out/summary.json (tables.py)."""
    import json

    summary = json.loads((HERE / "out" / "summary.json").read_text())
    real = {"triton_3mm": "real: OCTAGON", "plex_3mm": "real: AROMA, Good"}[device]
    parts = []
    for slab in ("superficial", "deep"):
        curves = summary[f"{device}, {slab} slab, ring of 0.5 to 1.4 mm"]["_curves"]
        r, c = curves[real], curves["rendered: lobules"]
        parts.append(f"{slab}: real {r['cc_closed'][1]:.2f} at 0.25 W, {r['cc_closed'][4]:.3f} at 0.4 W, {r['cc_closed_close1'][4]:.2f} after the closing; chain on lobules {c['cc_closed'][1]:.2f}, {c['cc_closed'][4]:.2f}, {c['cc_closed_close1'][4]:.2f}")
    return "Median share of the dark ground in closed cells over all eyes of the set, " + "; ".join(parts) + "."


def sheet_cuts(device: str) -> None:
    um = rd.UM[device]
    rows = []
    for label, scan in ((f"real\n{REAL_SET[device]}", real_example(device, REAL_INDEX[device])), ("rendered\nlobules, eye 6001\nevery capillary", rendered_example(device, "lobules_6001_3")), ("rendered\nsprouts, eye 6001\nevery capillary", rendered_example(device, "sprouts_6001_3"))):
        reg = pc.regions(scan["superficial"], um, device)
        box = crop_box(reg, um, scan["superficial"].shape)
        for slab in ("superficial", "deep"):
            img = scan[slab]
            tiles = [grey_rgb(img)[box], cells_rgb(img, um, 0.25)[box], cells_rgb(img, um, 0.4)[box], cells_rgb(img, um, 0.4, closing=True)[box]]
            rows.append((f"{label.splitlines()[0]}, {slab}\n" + "\n".join(label.splitlines()[1:]), tiles))
    compose(rows, ["picture (1.2 mm)", "cut at 0.25 W", "cut at 0.4 W (the rater's cut)", "0.4 W after a 3 x 3 closing"], f"{NAMES[device]}: the same picture closes or opens with the cut",
            "White: pixels at or above the cut (W = the 99th percentile of the picture). Blue: ground inside closed cells of 265 to 66,000 um2. Black: open ground.\n" + medians_note(device), SHEETS / f"cuts_{device}.png")  # fmt: skip


def sheet_lines(device: str) -> None:
    um = rd.UM[device]
    rows = []
    for label, scan in ((f"real\n{REAL_SET[device]}", real_example(device, REAL_INDEX[device])), ("rendered\nlobules, eye 6001\nevery capillary", rendered_example(device, "lobules_6001_3"))):
        reg = pc.regions(scan["superficial"], um, device)
        box = crop_box(reg, um, scan["superficial"].shape)
        for slab in ("superficial", "deep"):
            img = scan[slab]
            tiles = [grey_rgb(img)[box], lines_rgb(img, um, 0.25, reg["bed"])[box], lines_rgb(img, um, 0.3, reg["bed"])[box], lines_rgb(img, um, 0.4, reg["bed"])[box]]
            rows.append((f"{label.splitlines()[0]}, {slab}\n" + "\n".join(label.splitlines()[1:]), tiles))
    compose(rows, ["picture (1.2 mm)", "line set at 0.25 W", "line set at 0.3 W", "line set at 0.4 W"], f"{NAMES[device]}: centre lines at three cuts, by how they hang in the net",
            "Crest lines whose brightness is at or above the cut. White: between two forks (links). Aqua: one free end (spurs). Orange: two free ends (islands).\nOnly the widest vessels (2 to 3 % of the picture, the judge's rule) and 30 um about them are left out; arterioles and venules below that rule are lines like the capillaries.", SHEETS / f"lines_{device}.png")  # fmt: skip


def sheet_tracer() -> None:
    from PIL import Image as PILImage

    um = rd.UM["angiovue_regions"]
    rows = []
    for item in pc.giarratano(["2", "8", "15"]):
        img = rd.read_grey(item["slabs"]["superficial"]).astype(float)
        label = np.asarray(PILImage.open(item["label"]).convert("L")) > 127
        hand = tr.hand_skeleton(label)
        mine = tr.trace(img, um)
        both = np.full(img.shape + (3,), 28, dtype=np.uint8)
        to_mine, to_hand = ndi.distance_transform_edt(~mine), ndi.distance_transform_edt(~hand)
        both[hand & (to_mine <= 1.5)] = WHITE
        both[mine & (to_hand <= 1.5)] = WHITE
        both[hand & (to_mine > 1.5)] = ORANGE
        both[mine & (to_hand > 1.5)] = BLUE
        rows.append((f"real, region {item['key']}\nGiarratano et al.\nAngioVue, superficial", [grey_rgb(img), grey_rgb(label * 255.0), grey_rgb(tr.redraw(mine) * 255.0), both, lines_rgb(img, um, 0.4)]))
    scan = rd.read_grey(RENDERS / "angiovue_3mm" / "lobules_6001_3__s1__superficial.png").astype(float)
    reg = pc.regions(scan, rd.UM["angiovue_3mm"], "angiovue_3mm")
    for name, dr, dc in (("left", 0, -90), ("up", -90, 0)):
        r0, c0 = reg["zone_row"] + dr - 45, reg["zone_col"] + dc - 45
        img = scan[r0 : r0 + 91, c0 : c0 + 91]
        mine = tr.trace(img, um)
        blank = np.full(img.shape + (3,), 255, dtype=np.uint8)
        rows.append((f"rendered, region {name}\nlobules, eye 6001\nevery capillary", [grey_rgb(img), blank, grey_rgb(tr.redraw(mine) * 255.0), blank, lines_rgb(img, um, 0.4)]))
    compose(rows, ["picture (0.9 mm)", "hand tracing", "tracer, cut 0.25 W", "hand against tracer", "line set at 0.4 W"], "The tracer beside the hand tracings (regions of the development part)",
            "Fourth column: white = hand and tracer agree within 15 um; orange = drawn by the hand only; blue = drawn by the tracer only.\nFifth column: links white, spurs aqua, islands orange. The hand draws a closed net; the picture at the rater's cut is broken.", SHEETS / "tracer_beside_hand.png", zoom=5)  # fmt: skip


def match_rgb(a: np.ndarray, b2: np.ndarray, um: float, ring: np.ndarray, cut_a: float = 0.4, cut_b: float = 0.25) -> np.ndarray:
    """Lines of A at cut_a: white where B shows them at cut_b, orange where not; B's own lines in blue below."""
    wa, wb = cm.white(a), cm.white(b2)
    ca, cb = cm.crests(a, um, ring, wa), cm.crests(b2, um, ring, wb)
    sa, sb = pairs._lines(ca, wa, ring, cut_a), pairs._lines(cb, wb, ring, cut_b)
    miss = pairs._unmatched(sa, sb, ca["angle"], cb["angle"], pairs.MATCH_UM / um)
    out = np.full(a.shape + (3,), 28, dtype=np.uint8)
    out[sb] = (36, 76, 130)
    out[sa] = WHITE
    out[miss] = ORANGE
    return out


def sheet_pairs(which: str) -> None:
    import run_pairs as rp

    if which == "octagon":
        items, picks, device, title = rp.octagon_items(), (6, 20), "triton_3mm", "Triton: the 3 mm scan (A) and the middle of the 6 mm scan of the same eye (B)"
    elif which == "aroma":
        items, picks, device, title = rp.aroma_items(), (3, 30), "plex_3mm", "PLEX Elite: a 3 mm scan (A) and the 6 mm scan of the same eye about a minute later (B)"
    else:
        items, picks, device, title = rp.cardiff_items(), (4, 40), "triton_3mm", "Triton: the same eye in two sessions weeks apart (A, B)"
    rows = []
    for k in picks:
        item = items[k]
        a = rd.read_grey(item["a"]["superficial"]).astype(float)
        b = rd.read_grey(item["b"]["superficial"]).astype(float)
        m, _ = pairs.register(a, b, item["um_a"], item["um_b"])
        reg = pc.regions(a, item["um_a"], device)
        b2, inside = pairs.bring(b, m, a.shape)
        ring = reg["bed"] & ndi.binary_erosion(inside, iterations=3)
        b2 = np.where(inside, b2, 0.0)  # black where B does not cover A
        box = crop_box(reg, item["um_a"], a.shape)
        tiles = [grey_rgb(a)[box], grey_rgb(b2)[box], match_rgb(a, b2, item["um_a"], ring)[box], match_rgb(b2, a, item["um_a"], ring)[box]]
        if which != "cardiff":
            t = pairs.twin(a, 2.0 if which == "octagon" else 1.2, "point")
            tiles.insert(2, grey_rgb(t)[box])
        rows.append((f"eye {k}, superficial\n{'3 mm and 6 mm scan' if which != 'cardiff' else 'two sessions'}", tiles))
    columns = ["A (1.2 mm)", "B on the grid of A"] + (["A sampled as B is"] if which != "cardiff" else []) + ["lines of A (0.4 W) in B (0.25 W)", "lines of B (0.4 W) in A (0.25 W)"]
    compose(rows, columns, title, "Last two columns: white = the line is in the other acquisition within 15 um across, 0.75 px along and 30 degrees; orange = it is not;\nblue = lines of the other acquisition at the lower cut. The widest vessels and 30 um about them are left out; B is black where it does not cover A.", SHEETS / f"pairs_{which}.png")


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "cuts":
        sheet_cuts(sys.argv[2])
    elif what == "lines":
        sheet_lines(sys.argv[2])
    elif what == "tracer":
        sheet_tracer()
    elif what == "pairs":
        sheet_pairs(sys.argv[2])
    else:
        raise SystemExit(__doc__)

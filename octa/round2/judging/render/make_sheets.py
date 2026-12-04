"""Sheets: real pictures of a device beside renders of each design's eye 6001, both forms, both slabs.

    python -I make_sheets.py [DEVICE ...]              -> sheets/sheet_DEVICE.png, sheets/labels_DEVICE.png
    python -I make_sheets.py labels [DEVICE ...]       -> sheets/labels_DEVICE.png alone
    python -I make_sheets.py restricted                -> OCTA/restricted/_sheets/round2_judging/sheet_angiovue_3mm_rose.png

A sheet in sheets/ shows open pictures only: OCTAGON (Topcon Triton; CC BY-NC 4.0), AROMA (Zeiss PLEX Elite
9000; CC BY 4.0), the regions of Giarratano et al. (Optovue AngioVue; CC BY 4.0; regions 1 to 30). No ROSE
picture is opened unless the word "restricted" is given, and then the sheet is written under
restricted/_sheets/round2_judging/ and nowhere else. No subject code or date is printed on a sheet.

Rows: real, then one row per design that has a network of eye 6001 on disk (a design is a folder with
networks/; the prefixes are in DESIGNS). Columns: superficial slab with every capillary, superficial after
the stand-in loss, deep slab with every capillary, deep after the loss. Every render has noise seed 1.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import octa_render as R  # noqa: E402
from instrument_stats import rd  # noqa: E402

OCTA = HERE.parents[2]
DESIGNS = [
    ("units (round 1)", OCTA / "round2/lobules/units_ref/networks/6001_fovea3mm"),
    ("lobules", OCTA / "round2/lobules/networks/6001_fovea3mm"),
    ("sprouts", OCTA / "round2/sprouts/networks/eye6001_3mm_fovea"),
    ("fitted", OCTA / "round2/fitted/networks/6001_fovea3mm"),
]
RESTRICTED_SHEETS = OCTA / "restricted" / "_sheets" / "round2_judging"
SEED = 1
STRIP = 18
COLUMNS = ("superficial, every capillary", "superficial, after the loss", "deep, every capillary", "deep, after the loss")
BED_COLOURS = {0: (255, 220, 60), 1: (80, 200, 255), 2: (120, 255, 120), 3: (255, 110, 110), 4: (230, 130, 255)}


def caption(width: int, text: str) -> np.ndarray:
    strip = Image.new("L", (width, STRIP), 255)
    ImageDraw.Draw(strip).text((4, 3), text, fill=0)
    return np.asarray(strip)


def fit(img: np.ndarray, side: int) -> np.ndarray:
    """A picture on a white tile of side x side, at its own pixel size."""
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


def real_tiles(name: str, side: int, restricted: bool) -> tuple[list[np.ndarray], str]:
    if restricted:
        items = [i for i in rd.scans("angiovue_3mm") if i["key"].startswith("train_")]
        picks = [items[2], items[17]]
        tiles = [fit(rd.read_grey(p["slabs"][slab]).astype(np.uint8), side) for slab in ("superficial", "deep") for p in picks]
        return tiles, "real: ROSE-1, two scans of the training folders (RESTRICTED: this sheet must stay in restricted/_sheets): superficial, superficial, deep, deep"
    if name == "triton_3mm":
        items = rd.scans(name)
        picks = [items[5], items[22]]
        tiles = [fit(rd.read_grey(p["slabs"][slab]).astype(np.uint8), side) for slab in ("superficial", "deep") for p in picks]
        return tiles, "real: OCTAGON (Topcon Triton, healthy, 3 mm), two eyes: superficial, superficial, deep, deep"
    if name == "plex_3mm":
        items = rd.scans(name, quality=("Good",))
        picks = [items[7], items[61]]
        tiles = [fit(rd.read_grey(p["slabs"][slab]).astype(np.uint8), side) for slab in ("superficial", "deep") for p in picks]
        return tiles, "real: AROMA (Zeiss PLEX Elite 9000, 3 mm, graded Good), two scans: superficial, superficial, deep (projections removed), deep"
    regions = {i["key"]: i for i in rd.scans("angiovue_regions") if int(i["key"]) <= 30}
    tiles = []
    for group in (range(1, 10), range(10, 19)):
        mosaic = np.full((3 * 93 + 1, 3 * 93 + 1), 255, dtype=np.uint8)
        for n, key in enumerate(group):
            img = rd.read_grey(regions[str(key)]["slabs"]["superficial"]).astype(np.uint8)
            r, c = divmod(n, 3)
            mosaic[1 + 93 * r : 92 + 93 * r, 1 + 93 * c : 92 + 93 * c] = img
        tiles.append(fit(mosaic, side))
    blank = note(side, ["No open real picture of the deep slab", "of this device on disk.", "", "ROSE-1 is restricted: its pictures are", "compared in numbers only (LOG.md)."])
    return tiles + [blank, blank], "real: regions of Giarratano et al. (AngioVue, superficial, 0.9 mm each; regions 1 to 9 and 10 to 18), same pixel size as the renders"


CHECKED = (("lumen_superficial", "superficial"), ("centreline_superficial", "superficial"), ("visible_superficial", "superficial"), ("traced_superficial", "superficial"), ("lumen_deep", "deep"), ("centreline_deep", "deep"), ("visible_deep", "deep"))
LABEL_DESIGN = "lobules"


def design_rows(name: str, labels: bool = True) -> tuple[list[tuple[str, list[np.ndarray], dict]], dict | None]:
    """One row of four tiles per design, what each cost and where its labels sit on its pictures; and the
    labels of LABEL_DESIGN after the loss, for the label sheet."""
    rows, kept = [], None
    for design, prefix in DESIGNS:
        if not Path(f"{prefix}_segments.parquet").exists():
            continue
        start = time.time()
        net = R.load_network(prefix)
        scene = R.build_scene(net, name, label_layers=labels)
        shots = {form: R.render(scene, SEED, form) for form in ("all", "loss")}
        tiles = [shots[form].images[slab] for slab in ("superficial", "deep") for form in ("all", "loss")]
        info = {"prefix": str(prefix), "scene_seconds": scene.seconds, "acquisition_seconds": [shots[f].record["seconds"] for f in shots], "segments_drawn": scene.counts["drawn"], "capillary_strands": scene.counts["capillary_strands"],
                "loss_number": scene.counts["loss_number"], "noise_thickness_from": scene.counts["noise_thickness_from"], "outside_depth_axis": scene.counts["outside_depth_axis"], "note": scene.counts.get("note"), "white_v": {f: shots[f].record["white_v"] for f in shots}}  # fmt: skip
        if labels:
            info["label_seconds"], info["labels_on_pictures"] = [], {}
            for form, shot in shots.items():
                t = time.time()
                lab = R.labels(scene, shot)
                info["label_seconds"].append(round(time.time() - t, 2))
                fits = {label: R.registration(lab[label], shot.images[slab]) for label, slab in CHECKED}
                info["labels_on_pictures"][form] = {label: {"dx": round(f["dx"], 3), "dy": round(f["dy"], 3), "correlation": round(f["peak"], 3)} for label, f in fits.items()}
                if design == LABEL_DESIGN and form == "loss":
                    kept = {"shot": shot, "labels": lab}
        rows.append((design, tiles, info))
        print(f"{name}: {design} rendered in {time.time() - start:.0f} s", flush=True)
        del scene
    return rows, kept


def sheet(name: str, restricted: bool = False) -> tuple[Path, dict | None]:
    dev = R.device(name)
    side = max(dev.pixels, 304)
    gap = 6
    width = 4 * side + 3 * gap
    real, real_caption = real_tiles(name, side, restricted)
    parts = [caption(width, f"{name}: {dev.pixels} px, {dev.pitch_um:.2f} um per pixel. Renders: octa_render.py, noise seed {SEED}, loss number {dev.loss_number:g}."), caption(width, real_caption)]

    def row(tiles: list[np.ndarray]) -> np.ndarray:
        out = []
        for i, tile in enumerate(tiles):
            out.append(fit(tile, side))
            if i < len(tiles) - 1:
                out.append(np.full((side, gap), 255, dtype=np.uint8))
        return np.concatenate(out, axis=1)

    parts.append(row(real))
    record = {}
    rows, kept = design_rows(name, labels=not restricted)
    for design, tiles, info in rows:
        parts.append(caption(width, f"rendered: {design}, eye 6001: " + " | ".join(COLUMNS)))
        parts.append(row(tiles))
        record[design] = info
    image = np.concatenate(parts, axis=0)
    if restricted:
        RESTRICTED_SHEETS.mkdir(parents=True, exist_ok=True)
        path = RESTRICTED_SHEETS / f"sheet_{name}_rose.png"
    else:
        path = HERE / "sheets" / f"sheet_{name}.png"
        (HERE / "out" / f"sheet_{name}.json").write_text(json.dumps(record, indent=1, default=float) + "\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(image).save(path, optimize=True)
    return path, kept


def colour(picture: np.ndarray) -> np.ndarray:
    return np.repeat(picture[:, :, None], 3, axis=2).astype(np.uint8)


def label_sheet(name: str, kept: dict | None, design: str = LABEL_DESIGN) -> Path | None:
    """The labels of one render on its picture: superficial and deep slab after the loss."""
    if kept is None:
        return None
    dev = R.device(name)
    shot, lab = kept["shot"], kept["labels"]
    p = dev.pixels
    rows = []
    for slab in ("superficial", "deep"):
        picture = shot.images[slab]
        lumen = np.zeros((p, p, 3), dtype=np.uint8)
        for kind, channel in (("capillary", (90, 200, 255)), ("large", (255, 120, 80))):
            for bed in R.BEDS:
                value = lab.get(f"lumen_{slab}_{kind}_bed{bed}")
                if value is not None:
                    lumen = np.maximum(lumen, (value[:, :, None] * np.array(channel)[None, None, :]).astype(np.uint8))
        lost = lab[f"lost_{slab}"]
        lumen[lost > 0.25] = (150, 150, 150)
        lines = (0.6 * colour(picture)).astype(np.uint8)
        for bed in R.BEDS:
            for kind in R.KINDS:
                line = lab.get(f"centreline_{slab}_{kind}_bed{bed}")
                if line is not None:
                    lines[line] = BED_COLOURS[bed]
        seen = (0.6 * colour(picture)).astype(np.uint8)
        if slab == "superficial":
            seen[lab["traced_superficial"]] = (255, 200, 90)
            seen[lab["visible_superficial"]] = (255, 60, 60)
            last = "traced_superficial (orange) with visible_superficial (red)"
        else:
            seen[lab["centreline_deep"] & ~lab["visible_deep"]] = (90, 140, 255)
            seen[lab["visible_deep"]] = (255, 60, 60)
            last = "visible_deep (red); centre lines that are not visible (blue)"
        tiles = [colour(picture), lumen, lines, seen]
        gap = np.full((p, 6, 3), 255, dtype=np.uint8)
        strip = np.concatenate([tiles[0], gap, tiles[1], gap, tiles[2], gap, tiles[3]], axis=1)
        text = f"{name}, {design} 6001, {slab} slab after the loss: picture | lumen: capillaries blue, arteries and veins orange, lost capillaries grey | centre lines by bed (0 yellow, 1 blue, 2 green, 3 red, 4 violet) | {last}"
        rows += [colour(caption(strip.shape[1], text)), strip]
    path = HERE / "sheets" / f"labels_{name}.png"
    Image.fromarray(np.concatenate(rows, axis=0)).save(path, optimize=True)
    return path


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "restricted":
        print(sheet("angiovue_3mm", restricted=True)[0])
        return
    if args and args[0] == "labels":  # the label sheets alone
        prefix = dict(DESIGNS)[LABEL_DESIGN]
        for name in args[1:] or sorted(R.DEVICES):
            scene = R.build_scene(R.load_network(prefix), name)
            shot = R.render(scene, SEED, "loss")
            print(label_sheet(name, {"shot": shot, "labels": R.labels(scene, shot)}))
            del scene
        return
    for name in args or sorted(R.DEVICES):
        path, kept = sheet(name)
        print(path)
        print(label_sheet(name, kept))


if __name__ == "__main__":
    main()

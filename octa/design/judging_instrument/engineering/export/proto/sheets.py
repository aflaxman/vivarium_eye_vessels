"""The pictures of the design: rendered slabs beside real slabs, and one sheet per kind of label.

    python -I sheets.py compare OUT_DIR RESTRICTED_DIR     # per preset; sheets with ROSE images go to RESTRICTED_DIR
    python -I sheets.py labels OUT_DIR                     # one sheet per label kind over its image

Tiles are shown at an integer zoom, nearest neighbour, so that one picture pixel stays one square.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import instrument as oi
import labels as lb
import realdata as rd
import standin

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
SMALL = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
INK, SOFT = (25, 25, 25), (102, 102, 102)


def grid_sheet(rows: list[tuple[str, list[tuple[str, np.ndarray | None]]]], zoom: int, out: Path, title: str, note: str = "") -> None:
    """rows: (row label, [(tile caption, array or None), ...]); arrays are grey (2-D) or RGB (3-D)."""
    tile = max(a.shape[0] for _, tiles in rows for _, a in tiles if a is not None) * zoom
    columns = max(len(tiles) for _, tiles in rows)
    gap, text, top = 14, 22, 62 if note else 44
    width = gap + columns * (tile + gap)
    canvas = Image.new("RGB", (width, top + len(rows) * (tile + text + 24 + gap)), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((gap, 12), title, fill=INK, font=BOLD)
    if note:
        draw.text((gap, 36), note, fill=SOFT, font=SMALL)
    y = top
    for label, tiles in rows:
        draw.text((gap, y), label, fill=INK, font=FONT)
        y += 24
        for column, (caption, array) in enumerate(tiles):
            x = gap + column * (tile + gap)
            draw.text((x, y), caption, fill=SOFT, font=SMALL)
            if array is None:
                continue
            picture = Image.fromarray(np.clip(array, 0, 255).astype(np.uint8))
            picture = picture.resize((array.shape[1] * zoom, array.shape[0] * zoom), Image.NEAREST)
            canvas.paste(picture.convert("RGB"), (x, y + text))
        y += tile + text + gap
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)
    print(out, canvas.size)


def by_scan(entries: list[rd.Real]) -> dict[str, dict[str, rd.Real]]:
    table: dict[str, dict[str, rd.Real]] = {}
    for e in entries:
        table.setdefault(e.key, {})[e.slab] = e
    return table


def rendered(preset_name: str, eye: str, seed: int, strengths: dict | None = None) -> oi.Shot:
    nodes, segments, meta = standin.load(eye)
    return oi.render(oi.Scene(nodes, segments, meta, oi.PRESETS[preset_name]), seed=seed, strengths=strengths)


def compare(out_dir: Path, restricted_dir: Path) -> None:
    def real_rows(name: str, table: dict, keys: list[str], slabs: list[tuple[str, str]], credit: str) -> list:
        rows = []
        for key in keys:
            tiles = [(f"{caption}", rd.read(table[key][slab]) if slab in table[key] else None) for slab, caption in slabs]
            rows.append((f"REAL  {name}, {credit}", tiles))
        return rows

    def render_rows(preset: str, eyes: list[tuple[str, int]], slabs: list[tuple[str, str]]) -> list:
        rows = []
        for eye, seed in eyes:
            shot = rendered(preset, eye, seed)
            rows.append((f"RENDERED  stand-in {eye}, preset {preset}, seed {seed}", [(caption, shot.images[slab]) for slab, caption in slabs]))
        return rows

    note = "Stand-in networks: trees of an eye plus three crude Voronoi meshes. Judge background, grain, vessel edges, grey levels, replicas and lines; not the pattern of the capillaries."
    # --- Topcon Triton 3 mm
    octagon = by_scan([e for e in rd.octagon() if e.field == 3.0])
    keys = sorted(octagon)
    slabs = [("superficial", "superficial"), ("deep", "deep (after the device's removal)"), ("deep_raw", "deep before removal (rendered only)"), ("all", "all beds (rendered only)")]
    rows = render_rows("triton_3mm", [("eye2001_3mm", 1), ("eye2003_3mm", 2)], slabs)
    rows += real_rows("Topcon Triton 3 mm, 320 px", octagon, [keys[0], keys[14], keys[21]], slabs[:2] + [("-", ""), ("-", "")], "OCTAGON (CC BY-NC 4.0)")
    grid_sheet(rows, 2, out_dir / "compare_triton_3mm.png", "Topcon Triton, 3 x 3 mm, 320 x 320: rendered beside real, one picture pixel = 2 x 2 screen pixels", note)
    # --- Zeiss PLEX Elite 3 mm
    aroma = by_scan([e for e in rd.aroma() if e.field == 3.0])
    grades = rd.aroma_grades()
    clean = [k for k in sorted(aroma) if grades[k]["quality"] == "Good" and all(grades[k][g] == 0 for g in rd.AROMA_GRADES.values())]
    slabs = [("superficial", "superficial"), ("deep", "deep, projections removed"), ("deep_raw", "deep before removal (rendered only)"), ("all", "whole retina")]
    real_slabs = [("superficial", "superficial"), ("deep_pr", "deep, projections removed"), ("-", ""), ("retina", "whole retina")]
    rows = render_rows("plex_3mm", [("eye2001_3mm", 1), ("eye2003_3mm", 2)], slabs)
    rows += real_rows("Zeiss PLEX Elite 9000 3 mm, 300 px", aroma, [clean[0], clean[9], clean[21]], real_slabs, "AROMA (CC BY 4.0)")
    grid_sheet(rows, 2, out_dir / "compare_plex_3mm.png", "Zeiss PLEX Elite 9000, 3 x 3 mm, 300 x 300: rendered beside real", note)
    # --- Optovue AngioVue 3 mm: open data (regions of 91 px) and, restricted, ROSE-1
    gia = rd.giarratano()
    shot = rendered("angiovue_3mm", "eye2001_3mm", 1)
    shot2 = rendered("angiovue_3mm", "eye2003_3mm", 2)
    crops = [shot.images["superficial"][20:111, 20:111], shot.images["superficial"][190:281, 30:121], shot2.images["superficial"][20:111, 190:281], shot2.images["superficial"][107:198, 107:198]]
    rows = [
        ("RENDERED  four regions of 91 x 91 px of the superficial slab (stand-ins, preset angiovue_3mm)", [(f"region {i + 1}", c) for i, c in enumerate(crops)]),
        ("REAL  Optovue AngioVue 3 mm, regions of 91 x 91 px, Giarratano et al. (CC BY 4.0)", [(f"region {i}", rd.read(gia[i - 1])) for i in (1, 13, 26, 41)]),
    ]
    grid_sheet(rows, 5, out_dir / "compare_angiovue_3mm_regions.png", "Optovue AngioVue, 3 x 3 mm, superficial slab: rendered regions beside real regions (5 x)", note)
    slabs = [("superficial", "superficial"), ("deep", "deep complex, projections removed"), ("deep_raw", "deep before removal"), ("all", "all beds")]
    rows = render_rows("angiovue_3mm", [("eye2001_3mm", 1), ("eye2003_3mm", 2)], slabs)
    grid_sheet(rows, 2, out_dir / "rendered_angiovue_3mm.png", "Optovue AngioVue, 3 x 3 mm, 304 x 304: rendered slabs (real slabs of this pattern are restricted data)", note)
    rose = by_scan(rd.rose1())
    keys = sorted(rose)
    real_slabs = [("superficial", "superficial (SVC)"), ("deep_pr", "deep (DVC), device's removal"), ("-", ""), ("all", "SVC + DVC")]
    rows = rows + real_rows("Optovue AngioVue 3 mm, 304 px", rose, [keys[20], keys[32], keys[2]], real_slabs, "ROSE-1 (RESTRICTED: academic use only)")
    grid_sheet(rows, 2, restricted_dir / "compare_angiovue_3mm_rose.png", "RESTRICTED (ROSE-1). Optovue AngioVue, 3 x 3 mm, 304 x 304: rendered beside real", note)
    # --- six millimetres
    edmond = by_scan(rd.edmond())
    keys = sorted(k for k in edmond if len(edmond[k]) == 2)
    slabs = [("superficial", "superficial"), ("deep_raw", "deep, projections not removed"), ("deep", "deep after removal (rendered only)")]
    rows = render_rows("angiovue_6mm", [("eye2001_6mm", 1)], slabs)
    rows += real_rows("Optovue AngioVue HD 6 mm, 400 px", edmond, [keys[3], keys[40]], [("superficial", "superficial"), ("deep", "deep, projections not removed"), ("-", "")], "Edmond controls (CC0)")
    grid_sheet(rows, 2, out_dir / "compare_angiovue_6mm.png", "Optovue AngioVue HD, 6 x 6 mm, 400 x 400: rendered beside real", note)
    octagon6 = by_scan([e for e in rd.octagon() if e.field == 6.0])
    keys = sorted(octagon6)
    slabs = [("superficial", "superficial"), ("deep", "deep")]
    rows = render_rows("triton_6mm", [("eye2001_6mm", 1)], slabs) + real_rows("Topcon Triton 6 mm, 320 px", octagon6, [keys[0], keys[14]], slabs, "OCTAGON (CC BY-NC 4.0)")
    grid_sheet(rows, 2, out_dir / "compare_triton_6mm.png", "Topcon Triton, 6 x 6 mm, 320 x 320: rendered beside real", note)
    aroma6 = by_scan([e for e in rd.aroma() if e.field == 6.0])
    clean6 = [k for k in sorted(aroma6) if grades[k]["quality"] == "Good" and all(grades[k][g] == 0 for g in rd.AROMA_GRADES.values())]
    rows = render_rows("plex_6mm", [("eye2001_6mm", 1)], [("superficial", "superficial"), ("deep", "deep, projections removed"), ("all", "whole retina")])
    rows += real_rows("Zeiss PLEX Elite 9000 6 mm, 500 px", aroma6, [clean6[0], clean6[12]], [("superficial", "superficial"), ("deep_pr", "deep, projections removed"), ("retina", "whole retina")], "AROMA (CC BY 4.0)")
    grid_sheet(rows, 1, out_dir / "compare_plex_6mm.png", "Zeiss PLEX Elite 9000, 6 x 6 mm, 500 x 500: rendered beside real (1 x)", note)


def tint(grey: np.ndarray, mask: np.ndarray, colour: tuple[int, int, int], strength: float = 0.6) -> np.ndarray:
    rgb = np.repeat(grey[..., None].astype(float), 3, axis=2) if grey.ndim == 2 else grey.astype(float)
    weight = (mask.astype(float) * strength)[..., None]
    return rgb * (1 - weight) + np.array(colour, dtype=float) * weight


BLUE, ORANGE, AQUA, YELLOW, MAGENTA, RED = (37, 125, 224), (244, 114, 48), (0, 184, 148), (242, 166, 0), (238, 127, 172), (236, 70, 71)


def labels(out_dir: Path) -> None:
    preset = "angiovue_3mm"
    nodes, segments, meta = standin.load("eye2001_3mm")
    scene = oi.Scene(nodes, segments, meta, oi.PRESETS[preset])
    shot = oi.render(scene, seed=1)
    lab = lb.labels(scene, shot)
    sup, deep, raw, every = (shot.images[k] for k in ("superficial", "deep", "deep_raw", "all"))
    crop = (slice(60, 212), slice(76, 228))  # 152 px round the fovea, shown 4 x, so that single pixels can be judged

    def c(a: np.ndarray) -> np.ndarray:
        return a[crop]

    def fine(a: np.ndarray) -> np.ndarray:
        return a[crop[0].start * 4 : crop[0].stop * 4, crop[1].start * 4 : crop[1].stop * 4]

    up = lambda a: np.repeat(np.repeat(a, 4, axis=0), 4, axis=1)
    head = f"stand-in eye2001_3mm, preset {preset}, seed 1; crop of 152 x 152 px (1.5 mm) round the fovea, 4 x"
    # 1 exact lumen
    rows = [
        ("superficial slab", [("picture", up(c(sup))), ("exact lumen, fine grid (share of the pixel in a lumen)", 255 * fine(lab["lumen_superficial_fine"])), ("lumen over the picture (blue: share >= 0.5 of the picture pixel)", up(tint(c(sup), c(lab["lumen_superficial"]) >= 0.5, BLUE)))]),
        ("deep complex", [("picture (after removal)", up(c(deep))), ("exact lumen, fine grid", 255 * fine(lab["lumen_deep_fine"])), ("lumen over the picture", up(tint(c(deep), c(lab["lumen_deep"]) >= 0.5, BLUE)))]),
    ]
    grid_sheet(rows, 1, out_dir / "labels_1_exact_lumen.png", "Label: exact lumen (from the network, at four times the picture grid and on the picture grid)", head)
    # 2 centre lines
    line = fine(lab["centreline_superficial_fine"]) > 0
    rows = [("superficial slab", [("picture", up(c(sup))), ("centre lines on the fine grid (value: radius in um)", np.clip(fine(lab["centreline_superficial_fine"]) * 12, 0, 255)), ("centre lines over the picture", tint(up(c(sup)), line, YELLOW, 0.9))])]
    grid_sheet(rows, 1, out_dir / "labels_2_centre_lines.png", "Label: centre lines with the calibre of the vessel", head)
    # 3 grader
    rows = [
        ("superficial slab", [("picture", up(c(sup))), ("what a grader would draw (visible), fine grid", 255 * fine(lab["visible_superficial_fine"])), ("visible (orange) against exact lumen (blue outline)", tint(tint(up(c(sup)), fine(lab["visible_superficial_fine"]), ORANGE, 0.45), fine(lab["lumen_superficial_fine"]) >= 0.5, BLUE, 0.6))]),
        ("deep complex", [("picture (after removal)", up(c(deep))), ("visible, fine grid", 255 * fine(lab["visible_deep_fine"])), ("visible (orange) and exact lumen (blue)", tint(tint(up(c(deep)), fine(lab["visible_deep_fine"]), ORANGE, 0.45), fine(lab["lumen_deep_fine"]) >= 0.5, BLUE, 0.6))]),
    ]
    grid_sheet(rows, 1, out_dir / "labels_3_grader.png", "Label: the widened vessel above the visibility threshold of the scan (what a grader of this picture would draw)", head)
    # 4 policies (whole field, 2 x)
    whole = lambda a: np.repeat(np.repeat(a, 2, axis=0), 2, axis=1)
    rows = [
        ("policies of public data sets, whole field (304 px, 2 x)", [
            (f"OCTA-500 large vessels on 'all' ({lab['policy_octa500_length_mm_per_mm2']:.1f} mm/mm2 labelled)", whole(tint(every, lab["policy_octa500_large"], ORANGE, 0.75))),
            ("ROSE-1 superficial: thick (orange) and thin (aqua)", whole(tint(tint(sup, lab["policy_rose_thick"], ORANGE, 0.75), lab["policy_rose_thin"], AQUA, 0.9))),
            ("Giarratano: every visible vessel of the superficial slab", whole(tint(sup, lab["policy_giarratano"], BLUE, 0.6))),
            ("ROSE-1 deep: centre lines of the plainest vessels", whole(tint(deep, lab["policy_rose_deep"], YELLOW, 0.9))),
        ]),
    ]
    grid_sheet(rows, 1, out_dir / "labels_4_policies.png", "Labels: calibre cuts and strokes that follow the labelling policies of public data sets", f"stand-in eye2001_3mm, preset {preset}, seed 1")
    # 5 artery / vein and beds
    kind = lab["visible_kind_all"]
    av = tint(tint(tint(every, kind == 3, (120, 120, 120), 0.35), kind == 1, RED, 0.8), kind == 2, BLUE, 0.8)
    exact = tint(tint(every, lab["lumen_artery"] >= 0.3, RED, 0.85), lab["lumen_vein"] >= 0.3, BLUE, 0.85)
    bed = tint(tint(tint(every, lab["bed_1"] >= 0.3, ORANGE, 0.7), lab["bed_2"] >= 0.3, AQUA, 0.7), lab["bed_3"] >= 0.3, MAGENTA, 0.7)
    rows = [("slab 'all', whole field (2 x)", [("picture", whole(every)), ("artery (red) and vein (blue): exact lumen", whole(exact)), ("artery, vein, capillary (grey) of the visible mask", whole(av)), ("bed: superficial (orange), intermediate (aqua), deep (magenta)", whole(bed))])]
    grid_sheet(rows, 1, out_dir / "labels_5_artery_vein_bed.png", "Labels: artery or vein, and capillary bed", f"stand-in eye2001_3mm, preset {preset}, seed 1")
    # 6 avascular zone
    rows = [("avascular zone: exact (blue) and as it can be outlined on the picture (orange outline)", [
        (f"{slab}", up(tint(tint(c(shot.images[slab]), c(lab[f"zone_{slab}"]), BLUE, 0.45), c(lab[f"zone_visible_{slab}"]) & ~np.asarray(lb.ndi.binary_erosion(c(lab[f"zone_visible_{slab}"]))), ORANGE, 1.0)))
        for slab in ("superficial", "deep", "all")
    ])]
    grid_sheet(rows, 1, out_dir / "labels_6_avascular_zone.png", "Label: avascular zone of each slab", head)
    # 7 artifacts: a scan with strong motion, shadow and tails
    strong = oi.render(scene, seed=4, strengths={"motion": 6.0, "floaters": 2, "tilt": 0.35, "tilt_angle": 0.6, "blinks": 1})
    strong_scene = oi.Scene(nodes, segments, meta, oi.with_preset(oi.PRESETS["triton_3mm"], removal="none"))
    tri = oi.render(strong_scene, seed=9, strengths={"motion": 5.0})
    tri_lab = lb.labels(strong_scene, tri, fine=False)
    lab2 = lb.labels(scene, strong, fine=False)
    rows = [
        ("projection: deep slab of the scan above", [
            ("deep before removal", whole(raw)),
            ("replica pixels before removal (orange)", whole(tint(raw, lab["replica"], ORANGE, 0.7))),
            ("deep after removal: replica left (orange), flow removed (aqua)", whole(tint(tint(deep, lab["replica_left"], ORANGE, 0.8), lab.get("removed_flow", np.zeros_like(lab["replica"])), AQUA, 0.7))),
            ("shadow under vessels (1 - attenuation)", whole(255 * np.clip(3 * (1 - lab["shadow"]), 0, 1))),
        ]),
        ("signal strength and motion (AngioVue preset, motion x 6, two floaters, tilt, one blink)", [
            ("superficial picture", whole(strong.images["superficial"])),
            ("reflectance (log10) of the scan: tilt and floaters", whole(255 * np.clip(1 + lab2["reflectance_log10"] / 0.8, 0, 1))),
            ("displacement of B-scans (um, x 8), lines (orange), blink (aqua)", whole(tint(tint(np.clip(lab2["displacement_um"] * 8, 0, 255), lab2["white_lines"] > 0, ORANGE, 1.0), lab2["blink"], AQUA, 1.0))),
            ("doubling between the two merged volumes (um, x 8)", whole(np.clip(lab2["doubling_um"] * 8, 0, 255))),
        ]),
        ("motion lines of a single-volume device (Triton preset without removal, motion x 5)", [
            ("superficial picture", whole(tri.images["superficial"][:304, :304])),
            ("added decorrelation of B-scans (x 4), lines (orange)", whole(tint(np.clip(1020 * tri_lab["row_raise"][:304, :304], 0, 255), tri_lab["white_lines"][:304, :304] > 0, ORANGE, 1.0))),
            ("deep picture: the same lines", whole(tri.images["deep"][:304, :304])),
            ("replica pixels of the deep slab (orange)", whole(tint(tri.images["deep"][:304, :304], tri_lab["replica"][:304, :304], ORANGE, 0.7))),
        ]),
    ]
    grid_sheet(rows, 1, out_dir / "labels_7_artifacts.png", "Labels: where each artifact acted", f"stand-in eye2001_3mm; first row preset {preset}, seed 1")


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "compare":
        compare(Path(sys.argv[2]), Path(sys.argv[3]))
    elif what == "labels":
        labels(Path(sys.argv[2]))
    else:
        raise SystemExit(what)

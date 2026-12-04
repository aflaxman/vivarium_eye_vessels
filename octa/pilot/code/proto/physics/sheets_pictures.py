"""Sheets of rendered slabs beside real slabs of the same device at the same pixel size.

    python -I sheets_pictures.py BUILD_DIR SHEET_DIR RESTRICTED_SHEET_DIR

Every tile is shown at twice its native pixels (nearest neighbour), so one screen pixel is the
same distance on the retina for the real and the rendered picture of a row.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import realdata

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def sheet(title: str, note: str, rows: list[list[tuple[str, np.ndarray | None]]], path: Path, scale: int = 2) -> None:
    font, small, big = ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT, 14), ImageFont.truetype(BOLD, 22)
    tile = max(a.shape[0] for row in rows for _, a in row if a is not None) * scale
    gap, top, text = 18, 86, 44
    columns = max(len(row) for row in rows)
    width = gap + columns * (tile + gap)
    canvas = Image.new("RGB", (max(width, 1100), top + len(rows) * (tile + text + gap)), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((gap, 14), title, fill=(20, 20, 20), font=big)
    draw.text((gap, 48), note, fill=(90, 90, 90), font=small)
    for r, row in enumerate(rows):
        for c, (caption, picture) in enumerate(row):
            left, upper = gap + c * (tile + gap), top + r * (tile + text + gap)
            for i, line in enumerate(caption.split("\n")[:2]):
                draw.text((left, upper + 19 * i), line, fill=(20, 20, 20) if i == 0 else (90, 90, 90), font=font if i == 0 else small)
            if picture is None:
                continue
            image = Image.fromarray(picture.astype(np.uint8))
            image = image.resize((picture.shape[1] * scale, picture.shape[0] * scale), Image.NEAREST)
            canvas.paste(image, (left, upper + text))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, optimize=True)
    print(path, canvas.size)


def real(records: list[dict], index: int) -> np.ndarray:
    return realdata.picture(records[index])[0]


def sim(build: Path, preset: str, eye: str, seed: int, slab: str) -> np.ndarray | None:
    path = build / "pictures" / preset / f"{eye}_seed{seed}_{slab}.png"
    return np.asarray(Image.open(path)) if path.exists() else None


def main() -> None:
    build, out, restricted = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    note = "Left: real exports (two eyes). Right: renderings of the stand-in networks (chicken-wire capillaries: judge background, vessel profiles, grain, replicas, lines, not the capillary pattern)."

    for field, eyes, pick in ((3, ("eye2001_3mm", "eye2003_3mm"), (5, 20)), (6, ("eye2001_6mm", "eye2001_6mm"), (5, 20))):
        name = f"triton_{field}mm"
        sup, deep = realdata.octagon(field, "superf"), realdata.octagon(field, "prof")
        seeds = (1, 1) if field == 3 else (1, 2)
        rows = [
            [(f"real: Topcon Triton {field} mm, superficial\nOCTAGON (CC BY-NC 4.0), {1000 * field / 320:.1f} um per pixel", real(sup, pick[0])), ("real, another eye\n ", real(sup, pick[1])),
             (f"rendered: preset {name}, superficial\n{eyes[0]}, seed {seeds[0]}", sim(build, name, eyes[0], seeds[0], "superficial")), (f"rendered, superficial\n{eyes[1]}, seed {seeds[1]}", sim(build, name, eyes[1], seeds[1], "superficial"))],
            [("real: deep (the device's removal of projections)\nsame eyes", real(deep, pick[0])), ("real, deep\n ", real(deep, pick[1])),
             ("rendered: deep, the preset's removal\n(a share of the replica left)", sim(build, name, eyes[0], seeds[0], "deep_complex")), ("rendered: deep, no removal\nreplicas of the superficial vessels", sim(build, name, eyes[0], seeds[0], "deep_complex_no_removal"))],
        ]
        if field == 3:
            rows.append([("", None), ("", None), ("rendered: all beds together\n ", sim(build, name, eyes[0], 1, "all")), ("rendered: all beds, other eye\n ", sim(build, name, eyes[1], 1, "all"))])
        sheet(f"Topcon Triton {field} x {field} mm: real slabs beside renderings at the same pixel size", note, rows, out / f"{name}_real_and_rendered.png")

    for field, eyes in ((3, ("eye2001_3mm", "eye2003_3mm")), (6, ("eye2001_6mm", "eye2001_6mm"))):
        name = f"plex_{field}mm"
        sup, deep, ret = realdata.aroma(field, "superficial"), realdata.aroma(field, "deep"), realdata.aroma(field, "retina")
        seeds = (1, 1) if field == 3 else (1, 2)
        scale = 2 if field == 3 else 1
        px = 300 if field == 3 else 500
        rows = [
            [(f"real: Zeiss PLEX Elite {field} mm, superficial\nAROMA (CC BY 4.0), ARI export, {1000 * field / px:.0f} um per pixel", real(sup, 3)), ("real, another eye\n ", real(sup, 30)),
             (f"rendered: preset {name}, superficial\n{eyes[0]}, seed {seeds[0]}", sim(build, name, eyes[0], seeds[0], "superficial")), (f"rendered, superficial\n{eyes[1]}, seed {seeds[1]}", sim(build, name, eyes[1], seeds[1], "superficial"))],
            [("real: deep, projections removed\nsame eyes", real(deep, 3)), ("real, deep\n ", real(deep, 30)),
             ("rendered: deep, the preset's removal\n ", sim(build, name, eyes[0], seeds[0], "deep_complex")), ("rendered: deep, no removal\n ", sim(build, name, eyes[0], seeds[0], "deep_complex_no_removal"))],
        ]
        if field == 3:
            rows.append([("real: whole retina\n ", real(ret, 3)), ("real: whole retina\n ", real(ret, 30)), ("rendered: whole retina (ILM to BM - 41 um)\n ", sim(build, name, eyes[0], 1, "retina")), ("rendered: all beds (ILM to the device's OPL)\n ", sim(build, name, eyes[0], 1, "all"))])
        sheet(f"Zeiss PLEX Elite 9000 {field} x {field} mm: real slabs beside renderings at the same pixel size", note, rows, out / f"{name}_real_and_rendered.png", scale=scale)

    name = "angiovue_6mm_hd"
    sup, deep = realdata.edmond("Superficial"), realdata.edmond("Deep")
    by_key = {r["key"]: r for r in deep}
    pairs = [r for r in sup if r["key"] in by_key][:40]
    rows = [
        [("real: AngioVue HD 6 mm, superficial\nYildiz 2025 controls (CC0); device by the look", real(pairs, 4)), ("real, another eye\n ", real(pairs, 17)),
         (f"rendered: {name}, superficial\neye2001_6mm, seed 1, 15 um per pixel", sim(build, name, "eye2001_6mm", 1, "superficial")), ("rendered, superficial\neye2001_6mm, seed 2", sim(build, name, "eye2001_6mm", 2, "superficial"))],
        [("real: deep, projections NOT removed\nsame eyes", realdata.picture(by_key[pairs[4]["key"]])[0]), ("real, deep\n ", realdata.picture(by_key[pairs[17]["key"]])[0]),
         ("rendered: deep, no removal (as this export)\n ", sim(build, name, "eye2001_6mm", 1, "deep_complex")), ("rendered: deep, no removal\nseed 2", sim(build, name, "eye2001_6mm", 2, "deep_complex"))],
    ]
    sheet("Optovue AngioVue HD 6 x 6 mm: real slabs beside renderings at the same pixel size", note, rows, out / f"{name}_real_and_rendered.png", scale=1)

    # ROSE-1 is restricted: this sheet stays under the restricted folder.
    name = "angiovue_3mm"
    svc, dvc, both = realdata.rose1("SVC"), realdata.rose1("DVC"), realdata.rose1("SVC_DVC")
    rows = [
        [("real: AngioVue 3 mm, superficial (SVC)\nROSE-1 (restricted), 9.9 um per pixel", real(svc, 2)), ("real, another eye\n ", real(svc, 31)),
         (f"rendered: preset {name}, superficial\neye2001_3mm, seed 1", sim(build, name, "eye2001_3mm", 1, "superficial")), ("rendered, superficial\neye2003_3mm, seed 1", sim(build, name, "eye2003_3mm", 1, "superficial"))],
        [("real: deep complex (DVC), the device's removal\nsame eyes", real(dvc, 2)), ("real, deep complex\n ", real(dvc, 31)),
         ("rendered: deep complex, the preset's removal\n ", sim(build, name, "eye2001_3mm", 1, "deep_complex")), ("rendered: deep complex, no removal\n ", sim(build, name, "eye2001_3mm", 1, "deep_complex_no_removal"))],
        [("real: both (SVC + DVC)\n ", real(both, 2)), ("real: both\n ", real(both, 31)),
         ("rendered: all beds together\n ", sim(build, name, "eye2001_3mm", 1, "all")), ("rendered: all beds, other eye\n ", sim(build, name, "eye2003_3mm", 1, "all"))],
    ]
    sheet("Optovue AngioVue 3 x 3 mm: real slabs (ROSE-1, restricted) beside renderings at the same pixel size", note + " Not to leave the restricted folder.", rows, restricted / f"{name}_real_and_rendered.png")


if __name__ == "__main__":
    main()

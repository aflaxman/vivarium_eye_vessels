"""Sheets for the look before the trainings: the same eye under U, S and B*, picture and label, eight eyes, per test.

    /opt/vev/bin/python -I -B code/tt_sheets.py [SEED ...]        default: the first eight eyes (6501 to 6508)

Simulated pictures only; no real picture is opened. Per test:
    sheets/<test>.png                      eight eyes (rows) x [U picture, U label, S picture, S label, B* picture, B* label]
    sheets/looking/<test>__eyes_A_to_B.png the same four eyes at a time (what was looked at)
    sheets/looking/<test>__centre__eyes_A_to_B.png   the middle 1.5 mm of each panel, twice enlarged
Pictures and labels are the files of the sets (first acquisition of each eye), shown as stored (even seeds mirrored).
The label of ROSE-1 superficial: thick in grey, thin lines in white; of ROSE-1 deep: the lines grown by a pixel, as the
harness trains them.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tt_paths as tp  # noqa: E402

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

TITLE = {"octa500_3m": "OCTA-500 recipe (g1lumen_units_inner): slab of both, large vessels cut by lumen", "giarratano": "Giarratano recipe (g1_units_svc): superficial slab, label 'all' (grey of 64 or more)",
         "rose1_svc": "ROSE-1 superficial recipe (g1s_units_svc): thick (grey) and thin (white), stricter rule", "rose1_dvc": "ROSE-1 deep recipe (g1_units_dvc): deep slab, lines about the zone (grown by a pixel)"}
GAP, HEAD, SIDE = 6, 34, 64


def picture(root: str, set_name: str, sid: str) -> np.ndarray:
    return np.asarray(Image.open(tp.SETS / root / set_name / "images" / f"{sid}.png").convert("L"))


def label(root: str, test: str, sid: str) -> np.ndarray:
    set_name = tp.SET_OF_TEST[test]

    def mask(name: str) -> np.ndarray:
        return np.asarray(Image.open(tp.SETS / root / set_name / "labels" / name / f"{sid}.png")) > 127

    if test == "octa500_3m":
        return mask("large").astype(np.uint8) * 255
    if test == "giarratano":
        return mask("all").astype(np.uint8) * 255
    if test == "rose1_svc":
        out = mask("thick").astype(np.uint8) * 150
        out[mask("thin")] = 255
        return out
    return ndi.binary_dilation(mask("thin"), structure=np.ones((3, 3), bool)).astype(np.uint8) * 255


def crop(a: np.ndarray, centre: bool) -> np.ndarray:
    if not centre:
        return a
    n = a.shape[0]
    q = n // 4
    return np.kron(a[q:n - q, q:n - q], np.ones((2, 2), dtype=a.dtype))


def sheet(test: str, seeds: list[int], path: Path, centre: bool = False) -> None:
    set_name = tp.SET_OF_TEST[test]
    n = tp.PIXELS
    width = SIDE + 6 * n + 7 * GAP
    height = HEAD + len(seeds) * (n + GAP) + GAP
    canvas = Image.new("L", (width, height), 30)
    draw = ImageDraw.Draw(canvas)
    draw.text((6, 4), TITLE[test] + ("; the middle 1.5 mm, twice enlarged" if centre else "; 3 x 3 mm at the fovea") + "; first acquisition of each eye; simulated pictures only", fill=255)
    for k, root in enumerate(tp.ROOTS):
        name = {"U": "U (engine as it is)", "S": "S (studied stage)", "Bs": "B* (bound, slack 0.3)"}[root]
        draw.text((SIDE + GAP + (2 * k) * (n + GAP) + 4, 19), f"{name}: picture", fill=255)
        draw.text((SIDE + GAP + (2 * k + 1) * (n + GAP) + 4, 19), f"{name}: label", fill=255)
    for row, seed in enumerate(seeds):
        sid = tp.sample_id(seed, 0)
        y = HEAD + row * (n + GAP)
        draw.text((4, y + 4), f"eye {seed}", fill=255)
        draw.text((4, y + 18), "mirrored" if seed % 2 == 0 else "", fill=160)
        for k, root in enumerate(tp.ROOTS):
            for j, array in enumerate((picture(root, set_name, sid), label(root, test, sid))):
                canvas.paste(Image.fromarray(crop(array, centre)), (SIDE + GAP + (2 * k + j) * (n + GAP), y))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, format="PNG", optimize=True)


def main() -> None:
    seeds = [int(s) for s in sys.argv[1:]] or list(tp.SEEDS[:8])
    for test in tp.TESTS:
        sheet(test, seeds, tp.SHEETS / f"{test}.png")
        for i in range(0, len(seeds), 4):
            part = seeds[i:i + 4]
            sheet(test, part, tp.SHEETS / "looking" / f"{test}__eyes_{part[0]}_to_{part[-1]}.png")
            sheet(test, part, tp.SHEETS / "looking" / f"{test}__centre__eyes_{part[0]}_to_{part[-1]}.png", centre=True)
        print("sheet written:", tp.SHEETS / f"{test}.png")


if __name__ == "__main__":
    main()

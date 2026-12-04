"""Sheets of the sets (no ROSE image in any of them).

    /opt/vev/bin/python -I -B sheets.py sets [FORM ...]     sheets/sets_e<seed>_a0.png: per design and form the three pictures of one eye beside their labels
    /opt/vev/bin/python -I -B sheets.py large2-real         sheets/large2_on_octa500_training.png: the second rule on six training pictures beside the graders' labels
    /opt/vev/bin/python -I -B sheets.py large2-sim          sheets/large2_on_rendered.png: the pilot's label, the second rule's label and the rule on the picture alone

Every panel is a stored file at its own size (304 x 304 px, one screen pixel per pixel). A label is laid
over its picture, which is dimmed under it so that both can be seen; the picture alone stands beside it.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import common as c  # noqa: E402

N = c.PIXELS
GAP = 6
HEAD = 40
LEFT = 150
SEED = 6301  # the first eye of the list; an odd seed, so nothing on the sheet is mirrored
COLOURS = {"all": (90, 220, 110), "large": (255, 215, 0), "thick": (255, 140, 30), "thin": (0, 220, 255), "deep": (0, 220, 255), "graders": (70, 150, 255), "rule": (255, 90, 70), "both": (255, 255, 255)}


def font(size: int):
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def grey_rgb(picture: np.ndarray, dim: float = 1.0) -> np.ndarray:
    return np.repeat((picture.astype(float) * dim).clip(0, 255).astype(np.uint8)[:, :, None], 3, axis=2)


def overlay(picture: np.ndarray, layers: list[tuple[np.ndarray, tuple]], dim: float = 0.45) -> np.ndarray:
    out = grey_rgb(picture, dim)
    for mask, colour in layers:
        out[mask] = colour
    return out


def compose(rows: list[tuple[str, list[np.ndarray]]], heads: list[str], title: str) -> Image.Image:
    columns = max(len(panels) for _, panels in rows)
    width = LEFT + columns * (N + GAP)
    height = HEAD + 26 + len(rows) * (N + GAP)
    sheet = Image.new("RGB", (width, height), (18, 18, 18))
    pen = ImageDraw.Draw(sheet)
    words, lines, line = title.split(" "), [], ""
    for word in words:  # wrap the title to the width of the sheet (about 7.4 px per letter at this size)
        if len(line) + len(word) + 1 > max(40, int((width - 16) / 7.4)):
            lines.append(line)
            line = word
        else:
            line = (line + " " + word).strip()
    lines.append(line)
    extra = 20 * (len(lines) - 1)
    if extra:
        taller = Image.new("RGB", (width, height + extra), (18, 18, 18))
        sheet = taller
        pen = ImageDraw.Draw(sheet)
    for i, text in enumerate(lines):
        pen.text((8, 6 + 20 * i), text, fill=(235, 235, 235), font=font(15))
    for k, head in enumerate(heads[:columns]):
        pen.text((LEFT + k * (N + GAP) + 2, HEAD + extra), head, fill=(200, 200, 200), font=font(13))
    for r, (name, panels) in enumerate(rows):
        top = HEAD + 26 + extra + r * (N + GAP)
        for i, line in enumerate(name.split("\n")):
            pen.text((8, top + 6 + 18 * i), line, fill=(235, 235, 235), font=font(14))
        for k, panel in enumerate(panels):
            sheet.paste(Image.fromarray(panel), (LEFT + k * (N + GAP), top))
    return sheet


def save(sheet: Image.Image, name: str) -> Path:
    c.SHEETS.mkdir(parents=True, exist_ok=True)
    path = c.SHEETS / name
    sheet.save(path, format="PNG", optimize=True)
    c.say(f"{path} {sheet.size[0]} x {sheet.size[1]} px, {path.stat().st_size / 1e6:.1f} MB")
    return path


def label(folder: Path, name: str, sample: str) -> np.ndarray:
    return c.read_png(folder / "labels" / name / f"{sample}.png") > 127


def sets_sheet(forms: tuple[str, ...], seed: int = SEED, acquisition: int = 0) -> None:
    """One sheet: per design and form a row with the three pictures of one eye, each beside its labels."""
    sample = c.sample_id(seed, acquisition)
    rows = []
    for design in c.DESIGNS:
        for form in forms:
            svc, inner, dvc = (c.set_dir(design, form, slab) for slab in ("svc", "inner", "dvc"))
            if not (svc / "images" / f"{sample}.png").exists():
                continue
            p_svc, p_inner, p_dvc = (c.read_png(f / "images" / f"{sample}.png") for f in (svc, inner, dvc))
            panels = [
                grey_rgb(p_svc),
                overlay(p_svc, [(label(svc, "all", sample), COLOURS["all"])]),
                overlay(p_svc, [(label(svc, "thick", sample), COLOURS["thick"]), (label(svc, "thin", sample), COLOURS["thin"])]),
                overlay(p_svc, [(label(svc, "large", sample), COLOURS["large"])]),
                grey_rgb(p_inner),
                overlay(p_inner, [(label(inner, "large", sample), COLOURS["large"])]),
                grey_rgb(p_dvc),
                overlay(p_dvc, [(label(dvc, "thin", sample), COLOURS["deep"])]),
            ]
            second = c.HOME / (inner.name + "_large2")
            if (second / "labels" / "large" / f"{sample}.png").exists():
                panels.append(overlay(p_inner, [(label(second, "large", sample), COLOURS["rule"])]))
            rows.append((f"{design}\nform {form}", panels))
    heads = ["superficial slab (_svc)", "labels/all", "labels/thick (orange), thin (blue)", "labels/large", "slab of both (_inner)", "labels/large", "deep slab (_dvc)", "labels/thin",
             "_inner_large2: labels/large"]
    title = (f"Round 2 training sets: eye {seed}, acquisition {acquisition} (sample {sample}; not mirrored), renderer angiovue_3mm, 304 px at 9.87 um; one row per design and form. "
             "Labels laid over the dimmed picture. Simulated pictures only.")
    save(compose(rows, heads, title), f"sets_{sample}.png")


def difference(a: np.ndarray, b: np.ndarray, picture: np.ndarray, colour_a: tuple, colour_b: tuple) -> np.ndarray:
    return overlay(picture, [(a & ~b, colour_a), (b & ~a, colour_b), (a & b, COLOURS["both"])], dim=0.35)


def large2_real_sheet() -> None:
    import json

    import large2_rule as l2

    data = np.load(l2.OUT / "try_real_examples.npz")
    rule = l2.read_rule()
    tried = json.loads((l2.OUT / "try_real.json").read_text())
    rows = []
    for sid in l2.EXAMPLES:
        picture, graders, mine = data[f"picture_{sid}"], data[f"graders_{sid}"], data[f"rule_{sid}"]
        panels = [grey_rgb(picture), overlay(picture, [(graders, COLOURS["graders"])]), overlay(picture, [(mine, COLOURS["rule"])]), difference(graders, mine, picture, COLOURS["graders"], COLOURS["rule"])]
        rows.append((f"OCTA-500\neye {sid}\ngraders {graders.mean():.3f}\nrule {mine.mean():.3f}\nDice {l2.dice(graders, mine):.2f}", panels))
    heads = ["picture (ILM to OPL)", "the graders' label", "the rule on the picture alone", "blue: graders only; red: rule only; white: both"]
    a = tried["agreement"]
    title = (f"Second rule of the large-vessel label on six pictures of the TRAINING part of OCTA-500 3 mm (every 28th eye): ridge at {rule['Z_STAR']} SD above the mean, "
             f"stroke = apparent width - {rule['STROKE_MARGIN_PX']} px. All 140: Dice {a['dice']['mean']:.3f}.")
    save(compose(rows, heads, title), "large2_on_octa500_training.png")


def large2_sim_sheet() -> None:
    import large2_rule as l2

    rule = l2.read_rule()
    rows = []
    for design, form in l2.LARGE2_SETS:
        data = np.load(l2.OUT / f"try_sim_example_{design}_{form}.npz")
        picture, mine, pilot, on_picture = data["picture"], data["label"], data["pilot"], data["rule_on_picture"]
        panels = [grey_rgb(picture), overlay(picture, [(pilot, COLOURS["large"])]), overlay(picture, [(mine, COLOURS["rule"])]), difference(pilot, mine, picture, COLOURS["large"], COLOURS["rule"]),
                  overlay(picture, [(on_picture, COLOURS["graders"])]), difference(on_picture, mine, picture, COLOURS["graders"], COLOURS["rule"])]
        rows.append((f"{design}\nform {form}\neye {c.SEEDS[0]}, a0\npilot {pilot.mean():.3f}\nsecond {mine.mean():.3f}\non picture {on_picture.mean():.3f}", panels))
    heads = ["slab of both (_inner)", "pilot's rule (19.8 um, 2.3 px)", f"second rule ({rule['rendered']['D_STAR_UM']} um, by look)", "yellow: pilot only; red: second only", "the rule on the picture alone",
             "blue: picture only; red: label only"]
    save(compose(rows, heads, "The large-vessel label of the rendered inner pictures: the pilot's rule, the second rule made from the network, and the second rule applied to the stored picture alone."),
         "large2_on_rendered.png")


def main() -> None:
    mode = sys.argv[1]
    if mode == "sets":
        sets_sheet(tuple(sys.argv[2:]) or c.FORMS)
    elif mode == "large2-real":
        large2_real_sheet()
    elif mode == "large2-sim":
        large2_sim_sheet()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

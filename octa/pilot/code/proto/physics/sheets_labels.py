"""One sheet per kind of label, each label beside and over its picture.

    python sheets_labels.py SHEET_DIR [preset] [eye]
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import interchange as ix
import labels
import measure_render
import octa_instrument as oi

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
KIND_COLOURS = {1: (226, 62, 62), 2: (56, 118, 226), 3: (72, 176, 110)}
BED_COLOURS = {0: (240, 200, 60), 1: (226, 62, 62), 2: (72, 176, 110), 3: (56, 118, 226), 4: (170, 90, 200)}


def rgb(picture: np.ndarray) -> np.ndarray:
    if picture.dtype == bool:
        picture = picture.astype(np.uint8) * 255
    if picture.ndim == 2:
        return np.stack([picture.astype(np.uint8)] * 3, axis=-1)
    return picture.astype(np.uint8)


def over(picture: np.ndarray, mask: np.ndarray, colour: tuple[int, int, int], weight: float = 0.55) -> np.ndarray:
    out = rgb(picture).astype(float)
    out[mask] = (1.0 - weight) * out[mask] + weight * np.array(colour, float)
    return out.astype(np.uint8)


def classes(values: np.ndarray, colours: dict) -> np.ndarray:
    out = np.zeros(values.shape + (3,), np.uint8)
    for value, colour in colours.items():
        out[values == value] = colour
    return out


def sheet(title: str, note: str, tiles: list[tuple[str, np.ndarray]], path: Path, scale: int = 2, per_row: int = 3) -> None:
    font, small, big = ImageFont.truetype(FONT, 16), ImageFont.truetype(FONT, 13), ImageFont.truetype(BOLD, 21)
    size = tiles[0][1].shape[0] * scale
    gap, top, text = 16, 96, 42
    rows = (len(tiles) + per_row - 1) // per_row
    canvas = Image.new("RGB", (gap + per_row * (size + gap), top + rows * (size + text + gap)), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((gap, 12), title, fill=(20, 20, 20), font=big)
    for i, line in enumerate(note.split("\n")[:3]):
        draw.text((gap, 42 + 17 * i), line, fill=(90, 90, 90), font=small)
    for index, (caption, picture) in enumerate(tiles):
        left, upper = gap + (index % per_row) * (size + gap), top + (index // per_row) * (size + text + gap)
        for i, line in enumerate(caption.split("\n")[:2]):
            draw.text((left, upper + 18 * i), line, fill=(20, 20, 20) if i == 0 else (90, 90, 90), font=font if i == 0 else small)
        image = Image.fromarray(rgb(picture)).resize((size, size), Image.NEAREST)
        canvas.paste(image, (left, upper + text))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, optimize=True)
    print(path, canvas.size)


def main() -> None:
    out_dir = Path(sys.argv[1])
    preset = oi.PRESETS[sys.argv[2] if len(sys.argv) > 2 else "angiovue_3mm"]
    eye = sys.argv[3] if len(sys.argv) > 3 else "eye2001_3mm"
    nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
    layers = measure_render.standin_layers(meta)
    table = labels.response(preset, cache=Path(__file__).resolve().parent / f"response_{preset.name}.json")
    out = oi.render(nodes, segments, layers, preset, seed=1)
    lab = {slab: labels.make(out, layers, preset, slab, meta=meta, table=table) for slab in ("superficial", "deep_complex", "all")}
    pic = {slab: out["slabs"][slab]["picture"] for slab in lab}
    head = f"preset {preset.name}, {eye}, seed 1; every label is computed from the network, at the pixels of the picture"
    um = 1000.0 * preset.field_mm / preset.export_px

    sheet("Label: the exact lumen", head + "\nshare of each pixel that is lumen of a vessel of the slab (0 to 255); the picture shows vessels wider than this",
          [("picture, superficial slab", pic["superficial"]), ("lumen share", lab["superficial"]["lumen"]), ("lumen (half a pixel or more) over the picture", over(pic["superficial"], lab["superficial"]["lumen"] >= 128, (255, 70, 70))),
           ("picture, deep complex", pic["deep_complex"]), ("lumen share", lab["deep_complex"]["lumen"]), ("over the picture", over(pic["deep_complex"], lab["deep_complex"]["lumen"] >= 128, (255, 70, 70)))], out_dir / "label_lumen.png")

    lines = lab["superficial"]["centreline"]
    diameter = np.clip(lines["diameter_um"] / 60.0, 0, 1)[..., None] ** 0.6
    coloured = np.zeros(pic["superficial"].shape + (3,), np.uint8)
    ramp = (1.0 - diameter) * np.array([45.0, 125.0, 190.0]) + diameter * np.array([255.0, 244.0, 200.0])  # one hue, light with size
    coloured[lines["line"]] = ramp[lines["line"]].astype(np.uint8)
    sheet("Label: centre lines", head + "\none pixel wide, with the lumen diameter, the kind and the bed of the vessel under each pixel (dim blue: capillaries; lighter with the lumen, to 60 um and more)",
          [("picture, superficial slab", pic["superficial"]), ("centre lines, coloured by lumen diameter", coloured), ("over the picture", over(pic["superficial"], lines["line"], (255, 210, 0), 0.9))], out_dir / "label_centreline.png")

    sheet("Label: what a grader of this picture would draw", head + "\nevery vessel whose peak signal passes the visibility threshold (0.08 of the plateau), as wide as this preset shows a vessel of its lumen (half height, no noise)",
          [("picture, superficial slab", pic["superficial"]), ("visible vessels", lab["superficial"]["visible"]), ("over the picture", over(pic["superficial"], lab["superficial"]["visible"], (255, 70, 70))),
           ("picture, deep complex", pic["deep_complex"]), ("visible vessels", lab["deep_complex"]["visible"]), ("over the picture", over(pic["deep_complex"], lab["deep_complex"]["visible"], (255, 70, 70)))], out_dir / "label_visible.png")

    l_all, l_sup = lab["all"], lab["superficial"]
    rose = np.zeros(pic["superficial"].shape + (3,), np.uint8)
    rose[l_sup["rose_thick"]] = (255, 255, 255)
    rose[l_sup["rose_thin"] & ~l_sup["rose_thick"]] = (255, 210, 0)
    sheet("Labels by the policies of public data sets", head + "\ncalibre cut and stroke of each policy; lengths of labelled centre line per area are in measured.json",
          [("picture, all beds (the projection of OCTA-500)", pic["all"]), (f"OCTA-500 large vessels: lumen of 19.8 um or more,\nstroke 2.25 px at least; share {l_all['octa500_large'].mean():.3f}", l_all["octa500_large"]), ("over the picture", over(pic["all"], l_all["octa500_large"], (255, 70, 70))),
           ("picture, superficial slab", pic["superficial"]), (f"Giarratano: every visible vessel, stroke 1.6 px at least;\nshare {l_sup['giarratano_all'].mean():.3f}", l_sup["giarratano_all"]), (f"ROSE-1: thick as pixels (white, share {l_sup['rose_thick'].mean():.3f}),\nthin as centre lines (yellow)", rose)], out_dir / "label_policies.png")

    sheet("Label: artery, vein, capillary", head + "\nkind of the vessel on top where several overlap (the shallower one); red artery, blue vein, green capillary",
          [("picture, superficial slab", pic["superficial"]), ("kind", classes(l_sup["kind"], KIND_COLOURS)), ("arteries and veins over the picture", over(over(pic["superficial"], l_sup["kind"] == 1, KIND_COLOURS[1], 0.7), l_sup["kind"] == 2, KIND_COLOURS[2], 0.7))], out_dir / "label_kind.png")

    sheet("Label: bed", head + "\nbed of the vessel on top: red superficial (the trees and their capillaries), green intermediate, blue deep",
          [("picture, all beds", pic["all"]), ("bed", classes(l_all["bed"], BED_COLOURS)), ("picture, deep complex", pic["deep_complex"]), ("bed, deep complex", classes(lab["deep_complex"]["bed"], BED_COLOURS)),
           ("intermediate bed over the deep complex", over(pic["deep_complex"], lab["deep_complex"]["bed"] == 2, BED_COLOURS[2])), ("deep bed over the deep complex", over(pic["deep_complex"], lab["deep_complex"]["bed"] == 3, BED_COLOURS[3]))], out_dir / "label_bed.png")

    zone = np.zeros(pic["superficial"].shape + (3,), np.uint8)
    zone[l_sup["zone_graded"]] = (255, 210, 0)
    zone[l_sup["zone_network"] & l_sup["zone_graded"]] = (255, 255, 255)
    zone[l_sup["zone_network"] & ~l_sup["zone_graded"]] = (56, 118, 226)
    sheet("Label: the avascular zone", head + "\nof the network (its own outline) and as it would be outlined on the slab (the vessel-free region round the fovea after gaps of 30 um are closed)",
          [("picture, superficial slab", pic["superficial"]), (f"white: both; yellow: graded only; blue: network only\nnetwork {l_sup['zone_network'].sum() * um**2 / 1e6:.3f} mm2, graded {l_sup['zone_graded'].sum() * um**2 / 1e6:.3f} mm2", zone), ("graded zone over the picture", over(pic["superficial"], l_sup["zone_graded"], (255, 210, 0), 0.4))], out_dir / "label_zone.png")

    # Artifacts: a scan with strong ones, so that every map has something in it.
    strong = oi.Strengths(motion=6.0, blink=100.0, shadows=2.0, vignetting=150.0, doubling_um=30.0 if preset.volumes > 1 else 0.0)
    bad = oi.render(nodes, segments, layers, preset, seed=4, strengths=strong)
    b_sup = labels.make(bad, layers, preset, "superficial", meta=meta, table=table)
    b_deep = labels.make(bad, layers, preset, "deep_complex", meta=meta, table=table)
    lines_map = np.zeros(pic["superficial"].shape + (3,), np.uint8)
    lines_map[(b_sup["motion_lines"] & 1) > 0] = (255, 210, 0)
    lines_map[(b_sup["motion_lines"] & 2) > 0] = (255, 120, 40)
    lines_map[b_sup["blink"]] = (56, 118, 226)
    strength = b_sup["signal_strength"]
    shade = np.clip(255 * (strength - strength.min()) / max(float(np.ptp(strength)), 1e-6), 0, 255).astype(np.uint8)
    shift = np.hypot(b_sup["displacement_um"][..., 0], b_sup["displacement_um"][..., 1])
    replica = np.clip(255 * b_deep["replica_signal"] / max(float(b_deep["replica_signal"].max()), 1e-6), 0, 255).astype(np.uint8)
    sheet("Labels: where each artifact acted", f"preset {preset.name}, {eye}, seed 4, artifacts made strong for the picture (6 times the lines, a blink, shadows, loss of signal to the corners, doubling)\ncopies of shallower vessels are recorded as copies; lines, blink, offsets, signal strength per pixel; the events are also listed with their strength",
          [("picture, superficial slab", bad["slabs"]["superficial"]["picture"]), ("lines the eye moved during (yellow: x-fast volume,\norange: y-fast) and blink (blue)", lines_map), (f"offset of the scan lines, 0 to {shift.max():.0f} um", np.clip(255 * shift / max(float(shift.max()), 1e-6), 0, 255).astype(np.uint8)),
           (f"signal strength (S), {strength.min():.0f} to {strength.max():.0f}\nagainst the reference", shade), ("deep complex without removal", bad["slabs"]["deep_complex"]["picture_no_removal"]), ("expected copy of the shallower vessels there\n(replica label)", replica),
           ("deep complex with the preset's removal", bad["slabs"]["deep_complex"]["picture"]), ("replica label over the picture without removal", over(bad["slabs"]["deep_complex"]["picture_no_removal"], b_deep["replica"], (255, 70, 70))), ("visible deep vessels (true anatomy) over it", over(bad["slabs"]["deep_complex"]["picture_no_removal"], b_deep["visible"], (72, 176, 110)))], out_dir / "label_artifacts.png")


if __name__ == "__main__":
    main()

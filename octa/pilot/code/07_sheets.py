"""Sheets of the pilot sets.

    /opt/vev/bin/python -I -B 07_sheets.py instruments [SEED ACQUISITION]   sheets/<instrument>_e<seed>_a<n>.png
    /opt/vev/bin/python -I -B 07_sheets.py giarratano [SEED ACQUISITION]    sheets/giarratano_regions_e<seed>_a<n>.png
    /opt/vev/bin/python -I -B 07_sheets.py rose [SEED ACQUISITION]          restricted/_sheets/pilot/ only
    /opt/vev/bin/python -I -B 07_sheets.py random [COUNT]                    sheets/acquisitions_<instrument>.png

instruments  one sheet per instrument: a row per network (the three capillary designs, trees only and,
             for the thin-volume instrument, mesh without thin twigs), and the columns superficial
             picture, the same with each label laid over it, deep picture, the same with its label;
             all of one eye and one acquisition, read from the set folders as the harness reads them.
giarratano   six simulated superficial regions of 91 x 91 pixels of each instrument beside six real
             regions of Giarratano et al. 2020 (open data), all magnified four times, each with its label.
rose         simulated pictures and labels beside ROSE-1 pictures and labels. It shows ROSE images, so it
             is written under restricted/_sheets/pilot/ and nowhere else.
random       the superficial and deep pictures of several eyes and acquisitions of one design, to see
             what the samplers do.

Default eye and acquisition: 6001, 1 (an eye that is not mirrored).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import common as c  # noqa: E402

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
GREEN, CYAN, RED, YELLOW, ORANGE = (60, 200, 90), (40, 190, 230), (230, 60, 60), (250, 220, 40), (250, 150, 30)
GIARRATANO = c.OCTA / "data" / "giarratano_edinburgh" / "unpacked"
ROSE1 = c.OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1"
NETWORK_TEXT = {
    "mesh": "mesh",
    "units": "units",
    "growth": "growth",
    "trees": "trees only\n(no capillary)",
    "meshnotwigs": "mesh without\ntwigs under 12 um",
}


def grey(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L"))


def mask(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("L")) > 127


def rgb(picture: np.ndarray) -> np.ndarray:
    return np.stack([picture.astype(np.uint8)] * 3, axis=-1)


def over(picture: np.ndarray, layers: list[tuple[np.ndarray, tuple[int, int, int], float]]) -> np.ndarray:
    out = rgb(picture).astype(float)
    for label, colour, weight in layers:
        out[label] = (1.0 - weight) * out[label] + weight * np.array(colour, float)
    return out.astype(np.uint8)


def binary(label: np.ndarray) -> np.ndarray:
    return rgb(label.astype(np.uint8) * 255)


def text_size(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    return int(draw.textlength(text, font=font))


def grid_sheet(title: str, notes: list[str], column_heads: list[str], row_heads: list[str], tiles: list[list[np.ndarray]], path: Path, scale: int,
               row_head_width: int = 150) -> None:
    """Rows of tiles (H x W x 3 arrays of one size) with a head per column and per row."""
    big, font, small = ImageFont.truetype(BOLD, 22), ImageFont.truetype(BOLD, 15), ImageFont.truetype(FONT, 14)
    size = tiles[0][0].shape[0] * scale
    gap, head = 10, 44
    top = 46 + 19 * len(notes) + 8
    width = row_head_width + len(column_heads) * (size + gap) + gap
    height = top + head + len(tiles) * (size + gap) + gap
    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((gap, 10), title, fill=(20, 20, 20), font=big)
    for i, line in enumerate(notes):
        draw.text((gap, 44 + 19 * i), line, fill=(80, 80, 80), font=small)
    for j, text in enumerate(column_heads):
        left = row_head_width + j * (size + gap)
        for i, line in enumerate(text.split("\n")[:2]):
            draw.text((left, top + 20 * i), line, fill=(20, 20, 20) if i == 0 else (80, 80, 80), font=font if i == 0 else small)
    for i, row in enumerate(tiles):
        upper = top + head + i * (size + gap)
        for k, line in enumerate(row_heads[i].split("\n")):
            draw.text((gap, upper + 4 + 20 * k), line, fill=(20, 20, 20) if k == 0 else (80, 80, 80), font=font if k == 0 else small)
        for j, tile in enumerate(row):
            image = Image.fromarray(tile).resize((size, size), Image.NEAREST)
            canvas.paste(image, (row_head_width + j * (size + gap), upper))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, optimize=True)
    print(path, canvas.size, f"{path.stat().st_size / 1e6:.1f} MB")


def load_sample(network: str, instrument: str, sample: str) -> dict:
    svc, dvc = c.SETS / c.set_name(network, instrument, "svc"), c.SETS / c.set_name(network, instrument, "dvc")
    out = {"svc": grey(svc / "images" / f"{sample}.png"), "dvc": grey(dvc / "images" / f"{sample}.png"), "dvc_thin": mask(dvc / "labels" / "thin" / f"{sample}.png")}
    for name in c.SVC_LABELS:
        out[name] = mask(svc / "labels" / name / f"{sample}.png")
    return out


def record_of(network: str, instrument: str, sample: str) -> dict:
    return json.loads((c.RECORDS / f"render_{instrument}_{network}_{sample}.json").read_text())


def acquisition_note(instrument: str, record: dict) -> str:
    if instrument == "physics":
        s, p = record["strengths"], record["preset"]
        if record["clean"]:
            return "this acquisition: the sampler's clean scan (one in ten): no noise, no artifact, the preset unchanged"
        return (f"this acquisition (sampler's draw): noise x {s['noise']:.2f}, speckle x {s['speckle']:.2f}, line noise x {s['line_noise']:.2f}, replica x {s['replica']:.2f}, "
                f"motion x {s['motion']:.2f}, signal {s['signal_offset']:+.0f}, defocus {s['defocus_um']:.0f} um, beam {p['beam_fwhm_um']:.1f} um, "
                f"display white {p['display_hi']:.2f}, gamma {p['display_gamma']:.2f}, removal {p['removal']} ({p['removal_residual']:.2f})")
    s = record["strengths"]
    return (f"this acquisition (sampler's draw): signal {s['signal']:+.3f} log10, display gain x {s['display_gain']:.2f}, speckle x {s['speckle']:.2f}, motion x {s['motion']:.2f}, "
            f"tails x {s['tails']:.2f}, defocus {s['defocus_um']:.0f} um, tilt {s['tilt']:.2f}, floaters {int(s['floaters'])}, blinks {int(s['blinks'])}")


def instruments(seed: int, acquisition: int) -> None:
    sample = c.sample_id(seed, acquisition)
    heads = ["superficial slab\nthe picture", "labels/all\nevery visible vessel", "labels/large\nlarge vessels, strokes", "labels/thick, labels/thin\nred: thick; yellow: thin lines",
             "deep slab\nthe picture", "labels/thin (deep)\ncentre lines at the zone"]
    for instrument in c.INSTRUMENTS:
        networks = [n for n, i in c.COMBINATIONS if i == instrument and (c.SETS / c.set_name(n, instrument, "svc") / "images" / f"{sample}.png").exists()]
        if not networks:
            continue
        rows, row_heads = [], []
        for network in networks:
            s = load_sample(network, instrument, sample)
            f = record_of(network, instrument, sample)["fractions"]
            rows.append([
                rgb(s["svc"]),
                over(s["svc"], [(s["all"], GREEN, 0.55)]),
                over(s["svc"], [(s["large"], CYAN, 0.7)]),
                over(s["svc"], [(s["thick"], RED, 0.55), (s["thin"], YELLOW, 0.9)]),
                rgb(s["dvc"]),
                over(s["dvc"], [(s["dvc_thin"], YELLOW, 0.9)]),
            ])
            row_heads.append(f"{NETWORK_TEXT[network]}\n \nfractions:\nall {f['all']:.3f}\nlarge {f['large']:.3f}\nthick {f['thick']:.3f}\nthick or thin {f['thick_or_thin']:.3f}\n"
                             f"deep lines,\ngrown {f['deep_thin_grown']:.3f}")
        name = {"physics": "thin-volume instrument (physics)", "export": "picture-plane instrument (export)"}[instrument]
        notes = [
            f"eye {seed}, acquisition {acquisition} ({sample}), AngioVue 3 mm preset, 304 x 304 px at 9.87 um, shown twice the size; every row is the same eye and the same acquisition seed.",
            acquisition_note(instrument, record_of(networks[0], instrument, sample)),
            "labels are computed from the network and the acquisition, never from the picture; fractions are shares of the pixels of this picture "
            "(real labels: all 0.39, large 0.068, thick or thin 0.185, deep lines grown 0.033).",
        ]
        grid_sheet(f"Pilot sets, {name}: one eye through every network", notes, heads, row_heads, rows, c.SHEETS / f"{instrument}_{sample}.png", scale=2, row_head_width=170)


def region(picture: np.ndarray, centre_row: int, centre_column: int, side: int = 91) -> np.ndarray:
    r0, c0 = centre_row - side // 2, centre_column - side // 2
    return picture[r0 : r0 + side, c0 : c0 + side]


def giarratano(seed: int, acquisition: int) -> None:
    sample = c.sample_id(seed, acquisition)
    foveal, beside = (1, 17, 38), (2, 18, 39)  # first file of a scan: the foveal region; the next: a region beside it
    real_images = [np.asarray(Image.open(GIARRATANO / "original_images" / f"{n}.tif").convert("L")) for n in foveal + beside]
    real_labels = [np.asarray(Image.open(GIARRATANO / "segmented_images" / f"{n}.png").convert("L")) > 127 for n in foveal + beside]
    rows = [[rgb(a) for a in real_images], [binary(a) for a in real_labels]]
    row_heads = ["Giarratano 2020\nreal, Optovue\nfiles\n" + ", ".join(str(n) for n in foveal + beside), "its label\n(one rater)\nfractions:\n" + "\n".join(
        f"{n}: {a.mean():.2f}" for n, a in zip(foveal + beside, real_labels))]
    half = c.PIXELS // 2
    # the region beside the fovea: the neighbouring tile on the temporal side, which is to the left in an eye that is not mirrored
    places = [(half, half)] * 3 + [(half, half + (-90 if not c.mirrored(seed) else 90))] * 3
    for instrument in c.INSTRUMENTS:
        pictures, labels = [], []
        for network, (row, column) in zip(("mesh", "units", "growth") * 2, places):
            s = load_sample(network, instrument, sample)
            pictures.append(region(s["svc"], row, column))
            labels.append(region(s["all"], row, column))
        rows += [[rgb(a) for a in pictures], [binary(a) for a in labels]]
        row_heads += [f"simulated,\n{instrument}\ninstrument\neye {seed},\nacquisition {acquisition}", "its labels/all\nfractions:\n" + "\n".join(f"{a.mean():.2f}" for a in labels)]
    heads_real = ["real: foveal\nsimulated: " + t for t in ("mesh", "units", "growth")] + ["real: beside the fovea\nsimulated: " + t for t in ("mesh", "units", "growth")]
    notes = [
        "Regions of 91 x 91 px (0.9 mm) of superficial-slab pictures at 9.87 um per pixel, all magnified four times. Real: Giarratano et al. 2020 (CC BY 4.0), six regions of three scans.",
        "Simulated: the same eye and acquisition through each capillary design and each instrument; left three columns centred on the fovea, right three the tile on its temporal side.",
        "Under each picture its label of 'every visible vessel' (real: the rater's; simulated: labels/all, from the network).",
    ]
    grid_sheet("Six simulated superficial regions beside six real ones (Giarratano)", notes, heads_real, row_heads, rows, c.SHEETS / f"giarratano_regions_{sample}.png", scale=4,
               row_head_width=170)


def rose(seed: int, acquisition: int) -> None:
    """Shows ROSE-1 images: written under restricted/_sheets/pilot/ only."""
    sample = c.sample_id(seed, acquisition)
    out_dir = c.RESTRICTED_SHEETS
    assert "restricted" in out_dir.parts and out_dir.parts[-2:] == ("_sheets", "pilot")

    def rose_tiles(number: str) -> list[np.ndarray]:
        svc, dvc = ROSE1 / "SVC" / "train", ROSE1 / "DVC" / "train"
        image, thick, thin = grey(svc / "img" / f"{number}.tif"), mask(svc / "thick_gt" / f"{number}.tif"), mask(svc / "thin_gt" / f"{number}.tif")
        deep, deep_lines = grey(dvc / "img" / f"{number}.tif"), mask(dvc / "gt" / f"{number}.tif")
        return [rgb(image), over(image, [(thick, RED, 0.55), (thin, YELLOW, 0.9)]), binary(thick | thin), rgb(deep), over(deep, [(deep_lines, YELLOW, 0.9)]), binary(deep_lines)]

    heads = ["superficial\npicture", "thick (red), thin (yellow)\nlaid over it", "thick or thin\nthe training target", "deep\npicture", "deep lines\nlaid over it", "deep lines\n"]
    rows = [rose_tiles("03"), rose_tiles("11")]
    row_heads = ["ROSE-1 train 03\n(real)", "ROSE-1 train 11\n(real)"]
    for instrument in c.INSTRUMENTS:
        for network in ("mesh", "units", "growth"):
            if not (c.SETS / c.set_name(network, instrument, "svc") / "images" / f"{sample}.png").exists():
                continue
            s = load_sample(network, instrument, sample)
            f = record_of(network, instrument, sample)["fractions"]
            rows.append([rgb(s["svc"]), over(s["svc"], [(s["thick"], RED, 0.55), (s["thin"], YELLOW, 0.9)]), binary(s["thick"] | s["thin"]), rgb(s["dvc"]),
                         over(s["dvc"], [(s["dvc_thin"], YELLOW, 0.9)]), binary(s["dvc_thin"])])
            row_heads.append(f"{network}, {instrument}\nthick or thin\n{f['thick_or_thin']:.3f}\ndeep, grown\n{f['deep_thin_grown']:.3f}")
    notes = ["RESTRICTED: shows ROSE-1 images (Ma et al. 2021), for use inside this project only. Simulated rows: eye %d, acquisition %d." % (seed, acquisition),
             "Real fractions: thick or thin 0.185 to 0.198, deep lines grown by one pixel 0.033 to 0.036."]
    grid_sheet("ROSE-1 beside the pilot sets (restricted)", notes, heads, row_heads, rows, out_dir / f"rose_beside_{sample}.png", scale=2, row_head_width=170)


def random_sheet(count: int) -> None:
    samples = [c.sample_id(seed, a) for seed, a in ((6001, 0), (6002, 1), (6003, 2), (6004, 3), (6005, 0), (6006, 1), (6007, 2), (6008, 3))][:count]
    for instrument in c.INSTRUMENTS:
        have = [s for s in samples if (c.SETS / c.set_name("mesh", instrument, "svc") / "images" / f"{s}.png").exists()]
        if not have:
            continue
        rows = [[rgb(grey(c.SETS / c.set_name("mesh", instrument, slab) / "images" / f"{s}.png")) for s in have] for slab in c.SLABS]
        notes = ["Design mesh; each column another eye and acquisition, as the instrument's own sampler drew it (even seeds are mirrored). Native size."]
        grid_sheet(f"Randomised acquisitions, {instrument} instrument", notes, [s for s in have], ["superficial", "deep"], rows, c.SHEETS / f"acquisitions_{instrument}.png", scale=1,
                   row_head_width=110)


def main() -> None:
    mode = sys.argv[1] if len(sys.argv) > 1 else "instruments"
    seed, acquisition = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (6001, 1)
    if mode == "instruments":
        instruments(seed, acquisition)
    elif mode == "giarratano":
        giarratano(seed, acquisition)
    elif mode == "rose":
        rose(seed, acquisition)
    elif mode == "random":
        random_sheet(int(sys.argv[2]) if len(sys.argv) > 2 else 8)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()

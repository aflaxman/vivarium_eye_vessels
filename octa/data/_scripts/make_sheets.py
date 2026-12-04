"""Contact sheets: tiles at native resolution (or at a stated integer scale) with file names.

Library part of make_sheets.py; the dataset selections follow below.
"""
from __future__ import annotations

import os
import textwrap

import numpy as np
from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = 600_000_000
FONT_DIR = "/opt/vev/lib/python3.11/site-packages/matplotlib/mpl-data/fonts/ttf"
PAD = 10
BACKGROUND = (255, 255, 255)
INK = (20, 20, 20)
MUTED = (90, 90, 90)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def load_rgb(path: str) -> Image.Image:
    """Open an image as RGB; transparent pixels are composited on white."""
    with Image.open(path) as image:
        image.load()
        if image.mode in ("RGBA", "LA"):
            rgba = image.convert("RGBA")
            canvas = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
            canvas.alpha_composite(rgba)
            return canvas.convert("RGB")
        if image.mode == "1":
            return Image.fromarray(np.asarray(image).astype(np.uint8) * 255).convert("RGB")
        if image.mode in ("I;16", "I", "F"):
            array = np.asarray(image).astype(np.float64)
            top = array.max() or 1.0
            return Image.fromarray((255.0 * array / top).astype(np.uint8)).convert("RGB")
        return image.convert("RGB")


def scaled(image: Image.Image, factor: float) -> Image.Image:
    """Integer factors > 1 use nearest neighbour; factors < 1 use area averaging."""
    if factor == 1:
        return image
    size = (max(1, round(image.width * factor)), max(1, round(image.height * factor)))
    if factor > 1:
        return image.resize(size, Image.NEAREST)
    return image.resize(size, Image.BOX)


def wrap(text: str, width_px: int, size: int) -> list[str]:
    """Wrap text to a pixel width, measuring with the real font."""
    face = font(size)
    lines: list[str] = []
    current = ""
    for word in text.split(" "):
        trial = word if not current else current + " " + word
        if face.getlength(trial) <= width_px:
            current = trial
            continue
        if current:
            lines.append(current)
        while face.getlength(word) > width_px and len(word) > 1:
            cut = len(word)
            while cut > 1 and face.getlength(word[:cut]) > width_px:
                cut -= 1
            lines.append(word[:cut])
            word = word[cut:]
        current = word
    if current:
        lines.append(current)
    return lines or [""]


def sheet(
    tiles: list[tuple[Image.Image, str]],
    columns: int,
    title: str,
    notes: list[str],
    out_path: str,
    caption_size: int = 11,
) -> tuple[int, int]:
    """Write a grid of (image, caption) tiles under a title and note lines."""
    caption_font = font(caption_size)
    title_font = font(17, bold=True)
    note_font = font(12)
    rows = [tiles[i : i + columns] for i in range(0, len(tiles), columns)]
    col_widths = [0] * columns
    for row in rows:
        for index, (image, _caption) in enumerate(row):
            col_widths[index] = max(col_widths[index], image.width)
    col_widths = [max(w, 150) for w in col_widths]
    width = PAD + sum(w + PAD for w in col_widths)
    width = max(width, 700)
    line_height = caption_size + 3
    row_heights = []
    wrapped: list[list[list[str]]] = []
    for row in rows:
        row_wrap = [wrap(caption, col_widths[i], caption_size) for i, (_image, caption) in enumerate(row)]
        wrapped.append(row_wrap)
        tallest = max(image.height for image, _ in row)
        row_heights.append(tallest + 4 + line_height * max(len(w) for w in row_wrap) + PAD)
    note_lines: list[str] = []
    for note in notes:
        note_lines.extend(wrap(note, width - 2 * PAD, 12))
    header = PAD + 24 + 16 * len(note_lines) + PAD
    height = header + sum(row_heights) + PAD
    canvas = Image.new("RGB", (width, height), BACKGROUND)
    draw = ImageDraw.Draw(canvas)
    draw.text((PAD, PAD), title, fill=INK, font=title_font)
    y = PAD + 24
    for line in note_lines:
        draw.text((PAD, y), line, fill=MUTED, font=note_font)
        y += 16
    y = header
    for row, row_wrap, row_height in zip(rows, wrapped, row_heights):
        x = PAD
        tallest = max(image.height for image, _ in row)
        for index, (image, _caption) in enumerate(row):
            canvas.paste(image, (x, y))
            text_y = y + tallest + 4
            for line in row_wrap[index]:
                draw.text((x, text_y), line, fill=INK, font=caption_font)
                text_y += line_height
            x += col_widths[index] + PAD
        y += row_height
    canvas.save(out_path, optimize=True)
    return canvas.size


def side_by_side(left: Image.Image, right: Image.Image, gap: int = 4) -> Image.Image:
    height = max(left.height, right.height)
    canvas = Image.new("RGB", (left.width + gap + right.width, height), BACKGROUND)
    canvas.paste(left, (0, 0))
    canvas.paste(right, (left.width + gap, 0))
    return canvas


# ----------------------------------------------------------------------------------------------
# Dataset-specific selections. usage: make_sheets.py DATA_DIR SHEET_DIR [NAME ...]
# ----------------------------------------------------------------------------------------------
import csv
import glob
import re
import sys


def rel(path: str, root: str) -> str:
    return os.path.relpath(path, root)


def tiles_from(paths: list[str], root: str, factor: float = 1, extra: dict[str, str] | None = None) -> list:
    out = []
    for path in paths:
        image = scaled(load_rgb(path), factor)
        caption = rel(path, root)
        if extra and path in extra:
            caption += "  [" + extra[path] + "]"
        out.append((image, caption))
    return out


def giarratano(data: str, out: str) -> list[str]:
    root = os.path.join(data, "giarratano_edinburgh", "unpacked")
    ids = [1, 5, 9, 14, 18, 23, 27, 32, 36, 41, 46, 53]
    paths = [os.path.join(root, "original_images", f"{i}.tif") for i in ids]
    a = os.path.join(out, "giarratano_edinburgh_images.png")
    sheet(tiles_from(paths, root, 3), 6, "Giarratano et al. (Edinburgh DataShare) - superficial-plexus ROIs, healthy eyes",
          ["RTVue-XR Avanti, 3x3 mm scan (304x304 A-scans), ROIs of 91x91 px (about 0.9 mm). Shown at 3x nearest neighbour (native 91 px). CC BY 4.0."], a)
    pairs = []
    for i in ids[:8]:
        left = scaled(load_rgb(os.path.join(root, "original_images", f"{i}.tif")), 3)
        right = scaled(load_rgb(os.path.join(root, "segmented_images", f"{i}.png")), 3)
        pairs.append((side_by_side(left, right), f"original_images/{i}.tif | segmented_images/{i}.png"))
    b = os.path.join(out, "giarratano_edinburgh_labels.png")
    sheet(pairs, 4, "Giarratano et al. - image | manual pixel-wise vessel label (rater A)",
          ["Binary PNG labels, all vessels visible in the superficial slab including capillaries. Shown at 3x nearest neighbour."], b)
    return [a, b]


def octagon(data: str, out: str) -> list[str]:
    root = os.path.join(data, "octagon", "unpacked", "OCTAGON2.0", "health_labeled")
    picks = [("20-29", "1", "ojo derecho"), ("40-49", "2", "ojo izquierdo"), ("60-69", "3", "ojo derecho")]
    names = ["angio3superf.tif", "angio3prof.tif", "angio6superf.tif", "angio6prof.tif"]
    paths = [os.path.join(root, a, s, e, n) for a, s, e in picks for n in names]
    a = os.path.join(out, "octagon_images.png")
    sheet(tiles_from(paths, root), 4, "OCTAGON - healthy eyes: 3x3 and 6x6 mm, superficial (superf) and deep (prof)",
          ["Topcon DRI OCT Triton, 320x320 px, native resolution. Folders: age range / subject / eye (ojo derecho = right, ojo izquierdo = left). CC BY-NC 4.0."], a)
    pairs = []
    for age, subj, eye in picks:
        for kind in ("3superf", "3prof", "6superf", "6prof"):
            img = os.path.join(root, age, subj, eye, f"angio{kind}.tif")
            lab = os.path.join(root, age, subj, eye, f"area{kind}_expert.png")
            if not os.path.exists(lab):
                continue
            label = load_rgb(lab)
            label = scaled(label, 320 / label.width) if label.width != 320 else label
            pairs.append((side_by_side(load_rgb(img), label), f"{age}/{subj}/{eye}: angio{kind}.tif | area{kind}_expert.png ({Image.open(lab).size[0]} px, shown at 320)"))
    b = os.path.join(out, "octagon_labels.png")
    sheet(pairs[:8], 2, "OCTAGON - image | FAZ outline drawn by expert 1 ('expert' files)",
          ["Labels are RGBA drawings (mostly 960x960 px) of the foveal avascular zone; a second expert's labels are the '_manual' files."], b)
    return [a, b]


def foctair(data: str, out: str) -> list[str]:
    root = os.path.join(data, "foctair", "unpacked", "images")
    paths = []
    for patient in sorted(os.listdir(root), key=int):
        for moment in ("INICIAL", "FINAL"):
            p3 = os.path.join(root, patient, f"{moment} 3X3 SUPERF SANO.png")
            p6 = os.path.join(root, patient, f"{moment} 6X6 SUPERF SANO.png")
            if os.path.exists(p3) and os.path.exists(p6) and len(paths) < 12:
                paths += [p3, p6]
                break
    a = os.path.join(out, "foctair_images.png")
    sheet(tiles_from(paths, root), 4, "FOCTAIR - healthy fellow eyes ('SANO'): superficial plexus 3x3 and 6x6 mm",
          ["Topcon DRI OCT Triton, 320x320 px, native resolution. Each case also has a fluorescein angiogram (1536x1536 px, not shown). CC BY-NC 4.0."], a)
    return [a]


def mosaicking(data: str, out: str) -> list[str]:
    root = os.path.join(data, "octa_mosaicking", "unpacked")
    paths = []
    for patient, eye in (("Patient 3", "right eye"), ("Patient 7", "left eye"), ("Patient 10", "right eye")):
        folder = os.path.join(root, patient, eye)
        order = ["angio6discsup.jpeg", "angio6centersup.jpeg", "angio6macsup.jpeg", "angio6tempsup.jpeg"]
        paths += [os.path.join(folder, n) for n in order if os.path.exists(os.path.join(folder, n))]
    a = os.path.join(out, "octa_mosaicking_images.png")
    sheet(tiles_from(paths, root), 4, "OCTA-Mosaicking - overlapping 6x6 mm superficial-plexus scans from disc to temporal retina",
          ["Topcon DRI OCT Triton, 320x320 px (18.7 um/px), native resolution. Health status of the 10 patients is not stated. CC BY-NC 4.0."], a)
    return [a]


def aroma(data: str, out: str) -> list[str]:
    root = os.path.join(data, "aroma", "unpacked")
    folders = sorted(glob.glob(os.path.join(root, "AROMA_train", "*")))
    def kind_file(folder: str, kind: str) -> str | None:
        for name in sorted(os.listdir(folder)):
            if re.search(r"sn\d+_+" + re.escape(kind) + r"__", name):
                return os.path.join(folder, name)
        return None
    def field(folder: str) -> str:
        name = os.listdir(folder)[0]
        return "3x3" if "(3mmx3mm)" in name else "6x6"
    three = [f for f in folders if field(f) == "3x3"][:2]
    six = [f for f in folders if field(f) == "6x6"][:2]
    tiles = []
    for folder in three + six:
        for kind in ("SuperficialAngioEnface", "DeepAngioEnfaceProjectionRemoved", "RetinaAngioEnface"):
            path = kind_file(folder, kind)
            tiles.append((load_rgb(path), f"{rel(folder, root)} : {kind} ({field(folder)} mm)"))
    a = os.path.join(out, "aroma_images.png")
    sheet(tiles, 3, "AROMA - eyes without macular disease: superficial, deep (projection removed) and whole-retina slabs",
          ["Zeiss PLEX Elite 9000 (swept source); 3x3 mm scans exported at 300x300 px, 6x6 mm at 500x500 px; native resolution. One row per scan folder. CC BY 4.0."], a)
    pairs = []
    for folder in three[:1] + six[:2]:
        for slab in ("SuperficialAngioEnface", "DeepAngioEnfaceProjectionRemoved"):
            left = load_rgb(kind_file(folder, slab))
            right = load_rgb(kind_file(folder, slab + "_20Vessel_20Trace"))
            pairs.append((side_by_side(left, right), f"{rel(folder, root)} : {slab} | its 'Vessel Trace' ({right.width} px)"))
    b = os.path.join(out, "aroma_labels.png")
    sheet(pairs, 2, "AROMA - angio en face | the instrument software's binary 'Vessel Trace' (not a manual label)",
          ["The human labels of AROMA are artefact grades per scan (artefacts_labels.xlsx), not vessel masks. The trace maps are 256x256 (3x3 mm) or 512x512 px (6x6 mm)."], b)
    return [a, b]


def woives(data: str, out: str) -> list[str]:
    root = os.path.join(data, "woives", "unpacked", "WOIVES_v1.0")
    meta = {}
    with open(os.path.join(root, "metadata", "eye_metadata.csv"), newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            meta[row["eye_id"]] = row
    diag_key = next((k for k in next(iter(meta.values())) if "diagnos" in k.lower()), None)
    deep_dir = os.path.join(root, "Image", "OCTA", "OCTA_deep retina")
    emme = [e for e, r in sorted(meta.items()) if diag_key and "emme" in r[diag_key].lower() and os.path.exists(os.path.join(deep_dir, e + ".png"))]
    picks = (emme or sorted(meta))[:2]
    tiles = []
    for eye in picks:
        for slab in ("OCTA_superficial retina", "OCTA_deep retina"):
            path = os.path.join(root, "Image", "OCTA", slab, eye + ".png")
            tiles.append((load_rgb(path), f"{rel(path, root)}  [{meta[eye].get(diag_key, '')}]"))
    a = os.path.join(out, "woives_images.png")
    sheet(tiles, 2, "WOIVES - ultra-widefield swept-source OCTA, 24x20 mm: superficial and deep retina slabs",
          ["TowardPi SS-OCTA, 1536x1280 px (15.6 um/px), native resolution; 2 of 206 eyes (emmetropic eyes with a deep slab). CC BY 4.0."], a, caption_size=14)
    pairs = []
    for eye in picks:
        left = load_rgb(os.path.join(root, "Image", "OCTA", "OCTA_superficial retina", eye + ".png"))
        right = load_rgb(os.path.join(root, "Label", "mask_" + eye + ".png"))
        pairs.append((side_by_side(left, right, 8), f"Image/OCTA/OCTA_superficial retina/{eye}.png | Label/mask_{eye}.png"))
    b = os.path.join(out, "woives_labels.png")
    sheet(pairs, 1, "WOIVES - superficial slab | probabilistic soft vessel label (0-255 = agreement of annotators)",
          ["Five junior ophthalmologists annotated with SAM-OCTA; the mean of their binary masks was refined by two seniors. Native resolution."], b, caption_size=14)
    return [a, b]


def drac(data: str, out: str) -> list[str]:
    root = os.path.join(data, "drac2022", "unpacked")
    base = os.path.join(root, "C. Diabetic Retinopathy Grading")
    grades = {}
    with open(glob.glob(os.path.join(base, "2. Groundtruths", "*.csv"))[0], newline="", encoding="utf-8-sig") as handle:
        for row in csv.reader(handle):
            if row and row[0].endswith(".png"):
                grades[row[0]] = row[1]
    zero = sorted(n for n, g in grades.items() if g == "0")[:6]
    paths = [os.path.join(base, "1. Original Images", "a. Training Set", n) for n in zero]
    a = os.path.join(out, "drac2022_images.png")
    sheet(tiles_from(paths, root), 3, "DRAC 2022 - grade 0 (no diabetic retinopathy) images, 12x12 mm",
          ["VG200D swept-source OCTA, 1024x1024 px (11.7 um/px), native resolution. Whether grade-0 eyes are from people with diabetes is not stated. CC BY 4.0."], a, caption_size=13)
    seg = os.path.join(root, "A. Segmentation")
    gt = os.path.join(seg, "2. Groundtruths", "a. Training Set")
    names = sorted(os.listdir(os.path.join(gt, "2. Nonperfusion Areas")))[:2]
    pairs = []
    for name in names:
        image = load_rgb(os.path.join(seg, "1. Original Images", "a. Training Set", name))
        overlay = np.zeros((image.height, image.width, 3), dtype=np.uint8)
        for folder, colour in (("1. Intraretinal Microvascular Abnormalities", (255, 80, 80)), ("2. Nonperfusion Areas", (80, 160, 255)), ("3. Neovascularization", (255, 220, 60))):
            path = os.path.join(gt, folder, name)
            if os.path.exists(path):
                mask = np.asarray(Image.open(path).convert("L")) > 0
                overlay[mask] = colour
        pairs.append((side_by_side(image, Image.fromarray(overlay), 8), f"A. Segmentation: image {name} | lesion masks (red IRMA, blue non-perfusion, yellow neovascularisation)"))
    b = os.path.join(out, "drac2022_labels.png")
    sheet(pairs, 1, "DRAC 2022 - diseased eyes: image | lesion masks (task A)",
          ["Lesion masks exist only for eyes with retinopathy; there are no vessel labels. Native resolution."], b, caption_size=13)
    return [a, b]


def coips(data: str, out: str) -> list[str]:
    root = os.path.join(data, "coips_quality", "unpacked", "quality_assessment", "3x3")
    paths = []
    extra = {}
    for cls in ("outstanding", "gradable", "ungradable"):
        files = sorted(glob.glob(os.path.join(root, "internal", cls, "*.png")))
        big = [f for f in files if Image.open(f).size == (320, 320)] or files
        for path in (big + files)[:4]:
            paths.append(path)
            extra[path] = cls
    a = os.path.join(out, "coips_quality_images.png")
    sheet(tiles_from(paths, root, 1, extra), 4, "COIPS quality-assessment sample - 3x3 mm superficial OCTA by quality class",
          ["Topcon DRI OCT Triton; PNG of 320x320 or 256x256 px, native resolution. Clinic and screening patients; the health of single eyes is not given. CC BY 4.0."], a)
    return [a]


def ut_fsocta(data: str, out: str) -> list[str]:
    root = os.path.join(data, "ut_fsocta", "unpacked", "cropped")
    mac = sorted(glob.glob(os.path.join(root, "octa", "macula", "*.png")), key=lambda p: (int(os.path.basename(p).split("_")[0]), p))
    mac304 = [p for p in mac if Image.open(p).size == (304, 304)][:6]
    disc = sorted(glob.glob(os.path.join(root, "octa", "disc", "*.png")), key=lambda p: (int(os.path.basename(p).split("_")[0]), p))[:6]
    a = os.path.join(out, "ut_fsocta_images.png")
    sheet(tiles_from(mac304 + disc, root), 6, "UT-FSOCTA - AngioVue superficial slab: macula 3x3 mm (304 px) and optic disc 4.5x4.5 mm (400 px)",
          ["OptoVue Avanti with AngioVue, native resolution. 99 of 112 subjects had no retinal pathology; the files do not say which. Non-commercial research use only."], a)
    pairs = []
    for path in mac304[:3] + disc[:3]:
        part = "macula" if "macula" in path else "disc"
        label = os.path.join(root, "GT_OCT_net", "Thresh", part, os.path.basename(path))
        if os.path.exists(label):
            pairs.append((side_by_side(load_rgb(path), load_rgb(label)), f"octa/{part}/{os.path.basename(path)} | GT_OCT_net/Thresh/{part}/{os.path.basename(path)}"))
    b = os.path.join(out, "ut_fsocta_labels.png")
    sheet(pairs, 3, "UT-FSOCTA - OCTA | automatic vessel map (OCTA-Net trained on ROSE; not a manual label)", ["Thresholded network output supplied by the dataset authors. Native resolution."], b)
    return [a, b]


def soul(data: str, out: str) -> list[str]:
    root = os.path.join(data, "soul", "unpacked", "Soul", "S1", "s1t1")
    images = sorted(glob.glob(os.path.join(root, "image", "*", "*.jpg")))
    step = max(1, len(images) // 12)
    picks = images[::step][:12]
    a = os.path.join(out, "soul_images.png")
    sheet(tiles_from(picks, root), 6, "Soul - eyes with branch retinal vein occlusion (NO healthy eyes in this dataset)",
          ["Optovue RTVue XR, 6x6 mm superficial slab resized by the authors to 304x304 px JPEG; native resolution of the files. CC BY 4.0."], a)
    pairs = []
    for path in picks[:6]:
        label = path.replace(os.sep + "image" + os.sep, os.sep + "label" + os.sep)
        pairs.append((side_by_side(load_rgb(path), load_rgb(label)), f"{rel(path, root)} | {rel(label, root)}"))
    b = os.path.join(out, "soul_labels.png")
    sheet(pairs, 3, "Soul - image | vessel label (model fusion corrected by ophthalmologists; stored as JPEG)", ["Diseased eyes. Native resolution."], b)
    return [a, b]


def octa_cvd(data: str, out: str) -> list[str]:
    root = os.path.join(data, "octa_cvd", "unpacked", "OCTA-CVD")
    rows = {}
    for path in sorted(glob.glob(os.path.join(root, "Label", "folds_info", "*.csv"))):
        with open(path, newline="", encoding="utf-8-sig") as handle:
            for row in csv.DictReader(handle):
                rows[row["ImageID"]] = row
    core = ["HighRisk", "HighGlucose", "HighTC", "HighTG", "Hypertension"]
    guess = {}
    with open(os.path.join(data, "octa_cvd", "derived", "scan_type_guess.csv"), newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            guess[row["image"]] = row["guess"]
    clean = sorted(k for k, r in rows.items() if all(r[f] == "0" for f in core) and guess.get(k) == "macula")
    picks = clean[:: max(1, len(clean) // 3)][:3]
    disc = sorted(k for k, r in rows.items() if all(r[f] == "0" for f in core) and guess.get(k) == "disc")
    picks.append(disc[len(disc) // 2])
    tiles = []
    for name in picks:
        for slab in ("Superficial", "Deep", "Choriocapillaris"):
            path = os.path.join(root, "OCTA-Enface", slab, name)
            tiles.append((load_rgb(path), f"{slab}/{name}  [age {rows[name]['Age']}]"))
    a = os.path.join(out, "octa_cvd_images.png")
    sheet(tiles, 3, "OCTA-CVD - health check-up participants without a cardiovascular risk flag: three slabs per eye",
          ["Velite C3000, 6x6 mm, PNG 448x448 px as released, native resolution. Folders Superficial, Deep, Choriocapillaris. Rows 1-3 macula-centred, row 4 disc-centred (about half of the files are disc scans; the files do not say which). Eye disease status is not given. MIT licence tag."], a)
    return [a]


def kreitner(data: str, out: str) -> list[str]:
    root = os.path.join(data, "kreitner_synthetic", "raw", "OCTA-seg", "datasets")
    images = sorted(glob.glob(os.path.join(root, "images", "*.png")))[:12]
    a = os.path.join(out, "kreitner_synthetic_images.png")
    sheet(tiles_from(images, root), 6, "SYNTHETIC - Kreitner et al. (TUM-AIMED/OCTA-seg): simulated 3x3 mm OCTA images (GAN contrast)",
          ["Not real eyes: vessel graphs grown by simulation, rendered and given OCTA contrast by a GAN. 304x304 px, native resolution. MIT licence."], a)
    pairs = []
    for path in images[:4]:
        stem = os.path.basename(path).replace("G_", "")
        label = os.path.join(root, "labels", stem)
        lab = scaled(load_rgb(label), 0.25)
        pairs.append((side_by_side(load_rgb(path), lab), f"images/{os.path.basename(path)} | labels/{stem} (1216 px, shown at 1/4)"))
    backgrounds = sorted(glob.glob(os.path.join(root, "background_images", "*.png")))[:4]
    for path in backgrounds:
        pairs.append((load_rgb(path), rel(path, root)))
    b = os.path.join(out, "kreitner_synthetic_labels.png")
    sheet(pairs, 4, "SYNTHETIC - image | exact vessel label (top); 'background_images' of the repository (bottom)", ["Labels are binary PNG at 4x the image resolution, rendered from the vessel graph."], b)
    return [a, b]


def cardiff(data: str, out: str) -> list[str]:
    root = os.path.join(data, "cardiff_menstrual_octa", "unpacked")
    images = sorted(glob.glob(os.path.join(root, "ISSF_*", "*", "OCTA", "raw", "*.jpg")))
    step = max(1, len(images) // 12)
    a = os.path.join(out, "cardiff_menstrual_octa_images.png")
    sheet(tiles_from(images[::step][:12], root), 4, "Cardiff menstrual-cycle study (G-Node) - healthy young women, 3x3 mm superficial slab",
          ["Topcon Triton swept-source OCT, 320x320 px JPEG, native resolution. CC BY 4.0."], a)
    return [a]


def edmond(data: str, out: str) -> list[str]:
    root = os.path.join(data, "behcet_control_edmond", "unpacked", "Control")
    names = sorted(os.listdir(os.path.join(root, "Deep PNG")))
    picks = names[:: max(1, len(names) // 6)][:6]
    tiles = []
    for name in picks:
        tiles.append((load_rgb(os.path.join(root, "Superficial PNG", name)), f"Superficial PNG/{name}"))
    for name in picks:
        tiles.append((load_rgb(os.path.join(root, "Deep PNG", name)), f"Deep PNG/{name}"))
    a = os.path.join(out, "behcet_control_edmond_images.png")
    sheet(tiles, 6, "Control eyes of the Behcet uveitis study (Edmond) - superficial (top) and deep (bottom) plexus, 6x6 mm",
          ["400x400 px PNG, native resolution. Healthy controls (80 superficial, 79 deep images). CC0 1.0."], a)
    extra = []
    for folder in ("Sup Regular", "Sup ETDRS", "Sup Faz-Dep"):
        path = os.path.join(root, folder, picks[0])
        extra.append((load_rgb(path), f"{folder}/{picks[0]}"))
    b = os.path.join(out, "behcet_control_edmond_derived.png")
    sheet(extra, 3, "Control eyes (Edmond) - derived analysis images of one eye (897x770 px)", ["Outputs of the authors' analysis tool; FAZ and centre-of-fovea outlines are ImageJ .roi files (not drawn here)."], b)
    return [a, b]


def kafieh(data: str, out: str) -> list[str]:
    root = os.path.join(data, "kafieh_flow_index_samples", "raw")
    paths = sorted(glob.glob(os.path.join(root, "test*.png")))
    a = os.path.join(out, "kafieh_flow_index_samples_images.png")
    sheet(tiles_from(paths, root), 5, "Sample images of the flow-index MATLAB package (Mendeley Data)",
          ["Five PNG files (304x304 and 400x400 px), native resolution. Health status not stated. CC BY-NC 3.0."], a)
    return [a]


DATASETS = {
    "giarratano_edinburgh": giarratano,
    "octagon": octagon,
    "foctair": foctair,
    "octa_mosaicking": mosaicking,
    "aroma": aroma,
    "woives": woives,
    "drac2022": drac,
    "coips_quality": coips,
    "ut_fsocta": ut_fsocta,
    "soul": soul,
    "octa_cvd": octa_cvd,
    "kreitner_synthetic": kreitner,
    "cardiff_menstrual_octa": cardiff,
    "behcet_control_edmond": edmond,
    "kafieh_flow_index_samples": kafieh,
}


def main() -> None:
    data, out = sys.argv[1], sys.argv[2]
    names = sys.argv[3:] or list(DATASETS)
    os.makedirs(out, exist_ok=True)
    for name in names:
        try:
            written = DATASETS[name](data, out)
            for path in written:
                with Image.open(path) as image:
                    print(f"{name}: {os.path.basename(path)} {image.size[0]}x{image.size[1]} px, {os.path.getsize(path) / 1e6:.2f} MB")
        except Exception as error:  # noqa: BLE001
            print(f"{name}: FAILED {type(error).__name__}: {error}")


if __name__ == "__main__":
    main()

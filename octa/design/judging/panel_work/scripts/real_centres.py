"""Where is the fovea in real 3 mm scans, relative to the centre of the picture?  (python -I)

The avascular zone is found on the superficial slab: the picture is smoothed (Gaussian of
0.10 mm), the darkest place within 1.1 mm of the centre is taken, and the zone is the connected
region round it that is darker than a third of the way from that minimum to the median.
Writes OUT_JSON: per scan the offset of the zone's centroid (mm, x to the right, y upward), its
area, a sharpness measure, and a montage with the centres marked.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

DATA = Path(sys.argv[1])
TABLE = Path(sys.argv[2])
OUT = Path(sys.argv[3])
SHEETS = Path(sys.argv[4])
SHEETS.mkdir(parents=True, exist_ok=True)


def grey(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("L"), dtype=float)


def zone(image: np.ndarray, field_mm: float = 3.0) -> dict:
    n = image.shape[0]
    mm = field_mm / n
    smooth = ndimage.gaussian_filter(image, 0.10 / mm)
    yy, xx = np.mgrid[0:n, 0:n]
    x_mm, y_mm = (xx + 0.5) * mm - field_mm / 2, field_mm / 2 - (yy + 0.5) * mm
    central = np.hypot(x_mm, y_mm) < 1.1
    lowest = np.where(central, smooth, np.inf)
    at = np.unravel_index(np.argmin(lowest), lowest.shape)
    level = smooth[at] + (np.median(smooth) - smooth[at]) / 3.0
    labels, _ = ndimage.label(smooth < level)
    region = labels == labels[at]
    area = region.sum() * mm * mm
    cx, cy = float(x_mm[region].mean()), float(y_mm[region].mean())
    # sharpness: share of the spectrum's power beyond a third of the Nyquist frequency
    spectrum = np.abs(np.fft.fftshift(np.fft.fft2(image - image.mean()))) ** 2
    fy, fx = np.mgrid[-n // 2 : n - n // 2, -n // 2 : n - n // 2]
    radius = np.hypot(fx, fy) / (n / 2)
    sharp = float(spectrum[(radius > 1 / 3) & (radius <= 1)].sum() / spectrum[radius <= 1].sum())
    return {"dx_mm": cx, "dy_mm": cy, "zone_area_mm2": float(area), "sharpness": sharp, "touches_edge": bool(region[0].any() or region[-1].any() or region[:, 0].any() or region[:, -1].any())}


def montage(name: str, items: list[tuple[np.ndarray, dict]]) -> None:
    n = items[0][0].shape[0]
    cols = 9
    rows = int(np.ceil(len(items) / cols))
    canvas = Image.new("RGB", (cols * (n + 4), rows * (n + 4)), (128, 128, 128))
    for i, (image, z) in enumerate(items):
        r, c = divmod(i, cols)
        tile = Image.fromarray(image.astype(np.uint8)).convert("RGB")
        draw = ImageDraw.Draw(tile)
        u = (z["dx_mm"] + 1.5) / 3.0 * n
        v = (1.5 - z["dy_mm"]) / 3.0 * n
        draw.line([(u - 9, v), (u + 9, v)], fill=(255, 60, 60), width=1)
        draw.line([(u, v - 9), (u, v + 9)], fill=(255, 60, 60), width=1)
        draw.line([(n / 2 - 4, n / 2), (n / 2 + 4, n / 2)], fill=(60, 220, 255), width=1)
        draw.line([(n / 2, n / 2 - 4), (n / 2, n / 2 + 4)], fill=(60, 220, 255), width=1)
        canvas.paste(tile, (c * (n + 4), r * (n + 4)))
    canvas.save(SHEETS / f"{name}_centres.png")


result = {"octagon": [], "aroma": []}
items = []
root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
for path in sorted(root.glob("*/*/*/angio3superf.tif")):
    image = grey(path)
    z = zone(image)
    z.update({"age_group": path.parts[-4], "subject": path.parts[-3], "eye": "OD" if "derecho" in path.parts[-2] else "OS"})
    result["octagon"].append(z)
    items.append((image, z))
montage("octagon", items)

table = {r["id"]: r for r in json.loads(TABLE.read_text())}
items = []
for part in ("AROMA_train", "AROMA_test"):
    for folder in sorted(p for p in (DATA / "aroma/unpacked" / part).iterdir() if p.is_dir()):
        short = hashlib.sha256(folder.name.encode()).hexdigest()[:8]
        record = table.get(short)
        if record is None or record["field"] != "3mm":
            continue
        paths = [p for p in folder.iterdir() if "(3mmx3mm)" in p.name and "_SuperficialAngioEnface__" in p.name]
        image = grey(paths[0])
        z = zone(image)
        z.update({"id": short, "part": part, "eye": record["eye"], "quality": record["grades"].get("Global quality"), "subject_hash": hashlib.sha256(folder.name.split("_")[0].encode()).hexdigest()[:8] })
        result["aroma"].append(z)
        if record["grades"].get("Global quality") == "Good" and len(items) < 63:
            items.append((image, z))
montage("aroma_good", items)
OUT.write_text(json.dumps(result, indent=1))
for name, rows in result.items():
    for label, pick in (("all", rows), ("right eyes", [r for r in rows if r["eye"] == "OD"])):
        dx = np.array([r["dx_mm"] for r in pick]); dy = np.array([r["dy_mm"] for r in pick])
        d = np.hypot(dx, dy)
        print(f"{name} {label}: n={len(pick)} dx mean {dx.mean():+.3f} sd {dx.std():.3f}; dy mean {dy.mean():+.3f} sd {dy.std():.3f}; distance median {np.median(d):.3f} p75 {np.percentile(d,75):.3f} p90 {np.percentile(d,90):.3f} max {d.max():.3f}; within 0.05 mm {np.mean(d<0.05):.2f}; |dx|>0.25 or |dy|>0.25: {np.mean((np.abs(dx)>0.25)|(np.abs(dy)>0.25)):.2f}; zone area median {np.median([r['zone_area_mm2'] for r in pick]):.3f}; edge {sum(r['touches_edge'] for r in pick)}")
sharp = np.array([r["sharpness"] for r in result["octagon"]])
print("octagon sharpness: median %.3f min %.3f; sorted lowest five:" % (np.median(sharp), sharp.min()), np.round(np.sort(sharp)[:5], 3))
print(" lowest:", [(r["age_group"], r["subject"], r["eye"], round(r["sharpness"], 3)) for r in sorted(result["octagon"], key=lambda r: r["sharpness"])[:4]])
sharp = np.array([r["sharpness"] for r in result["aroma"] if r["quality"] == "Good"])
print("aroma good sharpness: median %.3f min %.3f p5 %.3f" % (np.median(sharp), sharp.min(), np.percentile(sharp, 5)))

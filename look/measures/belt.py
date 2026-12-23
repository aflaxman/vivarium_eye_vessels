"""The surroundings of the dark centre in numbers: a belt of 0.02 to 0.30 mm from its rim, and the
tissue from 0.35 to 0.75 mm beside it. Greys of one print on the tissue.

    python belt.py NAME=PICTURE [...]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, "/home/user/vivarium_eye_vessels/src")
from greys2 import at_the_tissue  # noqa: E402
from make_tiles import grey  # noqa: E402
from texture import PICTURES, REAL  # noqa: E402

from vivarium_eye_vessels.vnv import octa_continuity as oc  # noqa: E402


def zone_of(raw: np.ndarray) -> np.ndarray:
    """The dark centre: the connected dark place that holds the darkest spot, holes filled."""
    v = raw.astype(float)
    soft = ndimage.gaussian_filter(v, 6.0)
    h, w = raw.shape
    yy, xx = np.mgrid[:h, :w]
    near = np.hypot(yy - h / 2, xx - w / 2) < 50 if max(h, w) == 300 else np.ones((h, w), bool)
    i, j = np.unravel_index(np.where(near, soft, np.inf).argmin(), soft.shape)
    dark = ndimage.gaussian_filter(v, 1.0) < soft[i, j] + 0.45 * (np.median(soft) - soft[i, j])
    dark = ndimage.binary_opening(dark, iterations=3)
    label, _ = ndimage.label(dark)
    if not label[i, j]:
        raise SystemExit("no dark centre found")
    return ndimage.binary_fill_holes(label == label[i, j])


def measures(picture: np.ndarray, region: np.ndarray, um: float, from_rim: np.ndarray) -> dict[str, float]:
    img = picture / 255.0
    out = {"grey": float(picture[region].mean()), "dark <12%": float((img[region] < 0.12).mean())}
    w = oc.white(img)
    crest = oc.crests(img, um, region, w)
    strand_list = oc.strands(crest["crest"], crest["brightness"])
    units = oc.strand_image(strand_list, img.shape)
    for level_name, length in (("15", 15.0), ("20", 20.0)):
        cut, _ = oc.cut_for_length(crest, w, region, um, units, length)
        if not np.isfinite(cut):
            continue
        lines = oc.line_set(crest, cut * w, region, um, units=units)
        runs = oc.summarise_runs(oc.runs_and_gaps(strand_list, crest["brightness"], cut * w, um), lines["area_mm2"], um)
        ground = img >= cut * w
        cells = ndimage.label(~ground & region)[0]
        size = np.bincount(cells.ravel())[1:]
        rim = np.zeros_like(region)
        rim[1:, :] |= region[1:, :] & ~region[:-1, :]
        rim[:-1, :] |= region[:-1, :] & ~region[1:, :]
        rim[:, 1:] |= region[:, 1:] & ~region[:, :-1]
        rim[:, :-1] |= region[:, :-1] & ~region[:, 1:]
        open_ = np.unique(cells[rim])
        closed = np.setdiff1d(np.arange(1, len(size) + 1), open_)
        out[f"cut {level_name}"] = float(cut)
        out[f"closed {level_name}"] = float(size[closed - 1].sum() / max(size.sum(), 1)) if len(size) else 0.0
        out[f"ends/mm {level_name}"] = float(lines.get("ends_per_mm", np.nan))
        out[f"run um {level_name}"] = float(runs.get("run_weighted_um", np.nan))
    # the way of the lines against the way of the rim
    soft = ndimage.gaussian_filter(img, 1.2)
    gy, gx = np.gradient(soft)
    j11, j22, j12 = (ndimage.gaussian_filter(a, 1.5) for a in (gx * gx, gy * gy, gx * gy))
    line = 0.5 * np.arctan2(2 * j12, j11 - j22) + np.pi / 2
    strong = np.hypot(j11 - j22, 2 * j12)
    ry, rx = np.gradient(ndimage.gaussian_filter(from_rim, 2.0))
    of_rim = np.arctan2(ry, rx) + np.pi / 2
    along = np.cos(2 * (line - of_rim))
    out["along the rim"] = float((along * strong)[region].sum() / strong[region].sum())
    # the same way over 60 um: how parallel
    c = ndimage.gaussian_filter(np.where(region, strong * np.cos(2 * line), 0.0), 5.0)
    s = ndimage.gaussian_filter(np.where(region, strong * np.sin(2 * line), 0.0), 5.0)
    m = ndimage.gaussian_filter(np.where(region, strong, 0.0), 5.0)
    out["parallel"] = float((np.hypot(c, s))[region].sum() / m[region].sum())
    return out


def arrivals(picture: np.ndarray, zone: np.ndarray, away: float) -> int:
    """How many bright vessels wider than a capillary cross the line at that distance from the rim."""
    img = ndimage.gaussian_filter(picture / 255.0, 1.3)
    d = ndimage.distance_transform_edt(~zone)
    yy, xx = np.nonzero((d >= away - 0.5) & (d < away + 0.5))
    cy, cx = ndimage.center_of_mass(zone)
    turn = np.argsort(np.arctan2(yy - cy, xx - cx))
    v = img[yy[turn], xx[turn]]
    v = ndimage.gaussian_filter1d(v, 1.0, mode="wrap")
    level = 0.55
    on = v > level
    return int((on & ~np.roll(on, 1)).sum())


def main() -> None:
    reference = grey(str(REAL / "terheyden.png"))
    given = [("P " + n, str(p), 11.7 * 1.0 if n == "kawai" else 10.0) for n, (p, _) in PICTURES.items() if n != "kawai"]
    given += [(*g.split("=", 1), 10.0) for g in sys.argv[1:]]
    rows = []
    for name, path, um in given:
        raw = grey(path)
        picture = at_the_tissue(raw, reference).astype(float)
        zone = zone_of(raw)
        d = ndimage.distance_transform_edt(~zone)
        inside = np.zeros_like(zone)
        inside[4:-4, 4:-4] = True
        belt, beside = (d >= 2) & (d < 30) & inside, (d >= 35) & (d < 75) & inside
        a, b = measures(picture, belt, um, d), measures(picture, beside, um, d)
        a["arrive 6"], a["arrive 15"], a["arrive 30"] = arrivals(picture, zone, 6), arrivals(picture, zone, 15), arrivals(picture, zone, 30)
        a["zone mm"] = float(np.sqrt(zone.sum() / np.pi) * um / 1000 * 2)
        rows.append((name, a, b))
    for which, title in ((1, "BELT 0.02 to 0.30 mm"), (2, "BESIDE 0.35 to 0.75 mm")):
        names = list(rows[0][which])
        print(f"\n{title}\n{'':14s}" + "".join(f"{n[:10]:>11s}" for n in names))
        for r in rows:
            print(f"{r[0]:14s}" + "".join(f"{r[which].get(n, np.nan):11.3f}" for n in names))


if __name__ == "__main__":
    main()

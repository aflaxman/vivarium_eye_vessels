"""Overlay of what the analysis reads in a picture: avascular zone, cores of large vessels, cross-sections.

    python -I check_analysis.py OUT.png           (open data only)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import json

import numpy as np

import analysis as an
import realdata as rd
from look import sheet


def overlay(img: np.ndarray, um: float, valid: np.ndarray | None) -> tuple[np.ndarray, dict]:
    rgb = np.repeat(img[..., None], 3, axis=2).astype(float)
    zone = an.avascular_zone(img, um, valid)
    vessels = an.large_vessels(img, valid)
    edge = vessels["core"] & ~np.asarray(an.ndi.binary_erosion(vessels["core"]))
    rgb[edge] = (255, 60, 60)
    if zone["ok"]:
        ring = zone["inner"] & ~np.asarray(an.ndi.binary_erosion(zone["inner"]))
        rgb[ring] = (60, 140, 255)
    sections = an.cross_sections(img, um, valid, limit=1500)
    for m in sections:
        if not m["isolated"]:
            continue
        if m["fwhm"] <= 30:
            rgb[m["y"], m["x"]] = (60, 255, 60)
        elif m["fwhm"] >= 40:
            rgb[m["y"], m["x"]] = (255, 230, 40)
    summary = an.width_summary(sections, vessels["V"])
    return rgb, {"V": vessels["V"], "zone_ok": zone["ok"], "zone_area": zone["area_mm2"], "thin": summary["thin_fwhm"], "edge": summary["wide_edge"]}


def main() -> None:
    out = sys.argv[1]
    tiles = []
    oct3 = [e for e in rd.octagon() if e.field == 3.0]
    aroma3 = [e for e in rd.aroma() if e.field == 3.0]
    ut = [e for e in rd.ut_fsocta() if e.field == 3.0]
    chosen = [oct3[0], oct3[1], rd.cardiff()[5], aroma3[0], aroma3[1], aroma3[2], ut[3], ut[50]]
    for e in chosen:
        img = rd.read(e)
        valid = an.icon_mask(img.shape, e.device, e.dataset in ("ut_fsocta", "edmond", "rose1"))
        rgb, info = overlay(img, e.um, valid)
        print(e.dataset, e.slab, json.dumps(info, default=float)[:400])
        tiles.append((f"{e.dataset} {e.slab} V={info['V']:.0f}", rgb))
    sheet(tiles, 4, 2, out, "red: cores of large vessels; blue: inner avascular zone; green: thin isolated sections; yellow: wide")


if __name__ == "__main__":
    main()

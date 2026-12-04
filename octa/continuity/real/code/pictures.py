"""Real pictures and the regions in which their beds are measured.

The index of the real sets is the measuring judge's (realdata.py, read only). This module adds:

regions(sup, um, device)   the white level, the wide vessels and the avascular zone of a scan by the
                           judge's fixed rules, on its superficial picture, and two regions that are
                           used for every slab of the scan:
                           bed   valid pixels more than 30 um from a wide vessel, more than 20 um
                                 outside the zone, 4 pixels from the frame;
                           ring  the part of `bed` between 0.5 and 1.4 mm from the centre of the zone
                                 (the parafovea; the same tissue in every slab and on every device).
development_regions()      numbers of the Giarratano regions that may be read (1 to 30).
rose1_training()           the ROSE-1 scans of the training folders only (restricted: numbers only).
aroma_pairs()              3 mm and 6 mm scans of one eye taken on the same day (PLEX Elite).
cardiff_eyes()             the sessions of each eye of the Cardiff set (Triton, 3 mm).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

OCTA = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
import measures as ms  # noqa: E402
import realdata as rd  # noqa: E402

RING_UM = (500.0, 1400.0)


def regions(sup: np.ndarray, um: float, device: str) -> dict:
    sup = np.asarray(sup, dtype=float)
    valid = rd.valid_mask(device, sup.shape)
    wide = ms.wide_vessels(sup, um, valid)
    v = wide["V"] if wide is not None else float(np.percentile(ndi.gaussian_filter(sup, 0.7)[valid], 99.5))
    mask = ms.vessel_mask(sup, valid, v)
    zone = ms.avascular_zone(mask, um, valid)
    exclude = np.zeros(sup.shape, dtype=bool)
    exclude[:4] = exclude[-4:] = True
    exclude[:, :4] = exclude[:, -4:] = True
    wide_mask = wide["mask"] if wide is not None else np.zeros(sup.shape, dtype=bool)
    to_wide_um = ndi.distance_transform_edt(~wide_mask) * um if wide_mask.any() else np.full(sup.shape, 1e9)
    exclude |= to_wide_um < 30.0
    if zone["ok"]:
        exclude |= ndi.binary_dilation(zone["region"], iterations=max(1, int(round(20.0 / um))))
        row, col = zone["row"], zone["col"]
    else:
        row, col = sup.shape[0] // 2, sup.shape[1] // 2
    bed = valid & ~exclude
    rr, cc = np.indices(sup.shape)
    radius_um = np.hypot(rr - row, cc - col) * um
    ring = bed & (radius_um >= RING_UM[0]) & (radius_um <= RING_UM[1])
    to_zone_um = ndi.distance_transform_edt(~zone["region"]) * um if zone["ok"] and zone["region"].any() else np.full(sup.shape, 1e9)
    return {
        "valid": valid, "bed": bed, "ring": ring, "V": float(v), "wide_mask": wide_mask, "to_wide_um": to_wide_um, "to_zone_um": to_zone_um,
        "zone_ok": bool(zone["ok"]), "zone_row": int(row), "zone_col": int(col), "zone_region": zone["region"],
        "zone_area_mm2": float(zone["area_mm2"]), "zone_inscribed_radius_um": float(zone["inscribed_radius_um"]), "radius_um": radius_um,
    }  # fmt: skip


def development_regions() -> list[str]:
    split = json.loads((OCTA / "eval" / "splits.json").read_text())["splits"]["giarratano"]
    numbers = sorted(split["train"] + split["val"], key=int)
    assert all(1 <= int(n) <= 30 for n in numbers) and len(numbers) == 30
    return numbers


def giarratano_training() -> list[str]:
    return sorted(json.loads((OCTA / "eval" / "splits.json").read_text())["splits"]["giarratano"]["train"], key=int)


def giarratano(numbers: list[str] | None = None) -> list[dict]:
    """The regions of the development part (never a test region), with their hand tracings."""
    allowed = set(development_regions())
    numbers = sorted(allowed, key=int) if numbers is None else numbers
    assert set(numbers) <= allowed, "a test region was asked for"
    return [item for item in rd.scans("angiovue_regions") if item["key"] in set(numbers)]


def rose1_training() -> list[dict]:
    """ROSE-1 scans of the training folders (30). Restricted data: numbers only."""
    items = [item for item in rd.scans("angiovue_3mm") if item["key"].startswith("train_")]
    assert len(items) == 30 and not any("test" in str(p) for item in items for p in item["slabs"].values())
    return items


def _aroma_eye(folder: str) -> str:
    kind = re.sub(r"[A-Z]", "A", re.sub(r"[0-9]", "9", folder))
    if kind == "AAAA 9-999 9x9":
        return folder[:-4]
    if kind == "AAAA99999-A9":
        return folder[:-3]
    return folder


def aroma_pairs(quality: tuple[str, ...] | None = ("Good",)) -> list[dict]:
    """Pairs of a 3 mm and a 6 mm scan of one eye on the same day. Keys are numbered: folder names are
    subject codes and stay out of every output."""
    three = {(_aroma_eye(i["key"].split("_", 1)[1]), _aroma_stamp(i)[2]): i for i in rd.scans("plex_3mm")}
    six = {(_aroma_eye(i["key"].split("_", 1)[1]), _aroma_stamp(i)[2]): i for i in rd.scans("plex_6mm")}
    out = []
    for n, key in enumerate(sorted(set(three) & set(six))):
        a, b = three[key], six[key]
        da, db = _aroma_stamp(a), _aroma_stamp(b)
        if da[0] != db[0]:
            continue
        if quality is not None and (a.get("quality") not in quality or b.get("quality") not in quality):
            continue
        out.append({"key": f"pair{n:03d}", "three": a, "six": b, "seconds_apart": abs(da[1] - db[1])})
    return out


def _aroma_stamp(item: dict) -> tuple[str, int, str]:
    m = re.search(r"\)_(\d\d-\d\d-\d\d\d\d)_(\d\d)-(\d\d)-(\d\d)_(O[DGS])_", item["slabs"]["superficial"].name)
    return m.group(1), int(m.group(2)) * 3600 + int(m.group(3)) * 60 + int(m.group(4)), m.group(5)


def cardiff_eyes() -> dict:
    """{eye number: [paths of its sessions, in order of date]} for eyes with two or three sessions."""
    root = rd.DATA / "cardiff_menstrual_octa/unpacked"
    by: dict = {}
    for path in sorted(root.rglob("*.jpg")):
        subject = path.parts[len(root.parts)]
        m = re.search(r"_(\d{2})(\d{2})(\d{4})_(\d{6})_Angio \(1\)_([LR])_", path.name)
        by.setdefault((subject, m.group(5)), []).append((m.group(3) + m.group(2) + m.group(1), path))
    out = {}
    for n, key in enumerate(sorted(by)):
        sessions = [p for _, p in sorted(by[key])]
        if len(sessions) >= 2:
            out[f"eye{n:02d}"] = sessions
    return out

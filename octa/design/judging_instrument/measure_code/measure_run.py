"""Apply measures.py to real exports or to renderings, one picture at a time.

    python -I measure_run.py real DEVICE            -> work/measured/real__DEVICE.jsonl
    python -I measure_run.py rendered TAG PROTOTYPE -> work/measured/TAG__PROTOTYPE.jsonl

One line per picture: source, device, slab, key and the flat measurements. The superficial picture
of a scan is measured first; the deeper slabs of the same scan take its plateau V and its zone, and
get the relations between slabs. Finished pictures are skipped (delete the file to measure again).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import measures as ms
import realdata as rd

WORK = HERE.parent / "work"
OUT = WORK / "measured"
DEVICE_OF_PRESET = {"angiovue_3mm": "angiovue_3mm", "angiovue_6mm_hd": "angiovue_6mm_hd", "triton_3mm": "triton_3mm", "triton_6mm": "triton_6mm", "plex_3mm": "plex_3mm", "plex_6mm": "plex_6mm"}
REGION = 91


def flat(result: dict) -> dict:
    out = {}
    for k, v in result.items():
        if k.startswith("_"):
            continue
        if isinstance(v, (np.floating, np.integer)):
            v = v.item()
        if isinstance(v, (np.bool_,)):
            v = bool(v)
        out[k] = v
    return out


def measure_scan(pictures: dict, um: float, device: str) -> dict:
    """pictures: slab -> array. Returns slab -> flat measurements."""
    sup = pictures["superficial"]
    valid = rd.valid_mask(device, sup.shape)
    first = ms.measure_picture(sup, um, valid)
    aux = first["_aux"]
    out = {"superficial": flat(first)}
    reference = {"V": first["V"], "zone": aux["zone"]}
    for slab, img in pictures.items():
        if slab == "superficial":
            continue
        result = ms.measure_picture(img, um, valid, reference=reference)
        relation = ms.slab_relation(sup, img, um, valid, aux["wide"], aux["zone"])
        entry = flat(result)
        entry.update({"pair_" + k: v for k, v in relation.items()})
        out[slab] = entry
    return out


def region_tiles(img: np.ndarray, row: int, col: int) -> dict:
    """Five cut-outs of 91 x 91 pixels as in the set of Giarratano et al.: one on the zone and four
    that share a row or a column of pixels with it."""
    half = REGION // 2
    out = {}
    for name, dr, dc in (("fovea", 0, 0), ("up", -(REGION - 1), 0), ("down", REGION - 1, 0), ("left", 0, -(REGION - 1)), ("right", 0, REGION - 1)):
        r0, c0 = row + dr - half, col + dc - half
        if r0 < 0 or c0 < 0 or r0 + REGION > img.shape[0] or c0 + REGION > img.shape[1]:
            continue
        out[name] = img[r0 : r0 + REGION, c0 : c0 + REGION]
    return out


def measure_regions(img: np.ndarray, um: float, row: int, col: int) -> dict:
    return {name: flat(ms.measure_picture(tile, um, None, region_only=True)) for name, tile in region_tiles(img, row, col).items()}


def done_keys(path: Path) -> set:
    if not path.exists():
        return set()
    return {(r["key"], r["slab"]) for r in map(json.loads, path.read_text().splitlines())}


def run_real(device: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"real__{device}.jsonl"
    done = done_keys(path)
    items = rd.scans(device)
    start = time.time()
    with path.open("a") as handle:
        for n, item in enumerate(items):
            if (item["key"], "superficial") in done:
                continue
            pictures = {slab: rd.read_grey(p) for slab, p in item["slabs"].items()}
            extra = {k: item[k] for k in ("quality", "motion_grade") if k in item}
            if device == "angiovue_regions":
                results = {"superficial": flat(ms.measure_picture(pictures["superficial"], item["um"], None, region_only=True))}
                label = np.asarray(__import__("PIL.Image", fromlist=["Image"]).open(item["label"]).convert("L")) > 0
                results["superficial"]["label_fraction"] = float(label.mean())
                results["superficial"]["grey_on_label"] = float(pictures["superficial"][label].mean())
                results["superficial"]["grey_off_label"] = float(pictures["superficial"][~label].mean())
            else:
                results = measure_scan(pictures, item["um"], device)
            for slab, result in results.items():
                handle.write(json.dumps({"source": "real", "device": device, "slab": slab, "key": item["key"], **extra, **result}, default=float) + "\n")
            if device == "angiovue_3mm":  # the same cut-outs as Giarratano's, from the full pictures
                sup = results["superficial"]
                for name, result in measure_regions(pictures["superficial"], item["um"], sup["zone_row"], sup["zone_col"]).items():
                    handle.write(json.dumps({"source": "real", "device": device, "slab": "superficial_region", "key": f"{item['key']}/{name}", **result}, default=float) + "\n")
            handle.flush()
            if n % 10 == 0:
                print(f"{device}: {n + 1} of {len(items)} scans, {time.time() - start:.0f} s", flush=True)
    print(f"{device}: done, {len(items)} scans, {time.time() - start:.0f} s")


def run_rendered(tag: str, prototype: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{tag}__{prototype}.jsonl"
    done = done_keys(path)
    root = WORK / "renders" / tag / prototype
    start = time.time()
    count = 0
    with path.open("a") as handle:
        for folder in sorted(p for p in root.iterdir() if p.is_dir()):
            preset = folder.name
            device = DEVICE_OF_PRESET[preset]
            um = rd.UM[device]
            groups: dict = {}
            for file in sorted(folder.glob("*.png")):
                net, variant, seed, slab = file.stem.split("__")
                groups.setdefault((net, variant, seed), {})[slab] = file
            for (net, variant, seed), files in groups.items():
                key = f"{preset}/{net}/{variant}/{seed}"
                if (key, "superficial") in done or "superficial" not in files:
                    continue
                pictures = {slab: rd.read_grey(p) for slab, p in files.items()}
                results = measure_scan(pictures, um, device)
                base = {"source": prototype, "tag": tag, "device": device, "preset": preset, "net": net, "variant": variant, "seed": seed, "design": net.split("_")[0]}
                for slab, result in results.items():
                    handle.write(json.dumps({**base, "slab": slab, "key": key, **result}, default=float) + "\n")
                if device == "angiovue_3mm":
                    centre = pictures["superficial"].shape[0] // 2
                    for name, result in measure_regions(pictures["superficial"], um, centre, centre).items():
                        handle.write(json.dumps({**base, "slab": "superficial_region", "key": f"{key}/{name}", **result}, default=float) + "\n")
                handle.flush()
                count += 1
                if count % 10 == 0:
                    print(f"{tag} {prototype}: {count} acquisitions, {time.time() - start:.0f} s", flush=True)
    print(f"{tag} {prototype}: done, {count} new acquisitions, {time.time() - start:.0f} s")


if __name__ == "__main__":
    if sys.argv[1] == "real":
        run_real(sys.argv[2])
    else:
        run_rendered(sys.argv[2], sys.argv[3])

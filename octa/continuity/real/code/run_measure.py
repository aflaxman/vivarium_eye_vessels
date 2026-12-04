"""Apply cont_measures.py and the tracer to real pictures and to renderings, one picture at a time.

    python run_measure.py real SET        SET: triton_3mm (OCTAGON), plex_3mm (AROMA, graded Good), cardiff,
                                          giarratano (regions 1 to 30), rose1 (training folders; numbers only)
    python run_measure.py rendered DEVICE DEVICE: triton_3mm, plex_3mm, angiovue_3mm (work/renders/DEVICE)

One line of JSON per picture in out/measured__<real|rendered>__<name>.jsonl. A scan's regions (white
level, wide vessels, zone, ring) come from its superficial picture and are used for all its slabs.
Finished pictures are skipped; delete the file to measure again.

Full pictures are measured in the ring (0.5 to 1.4 mm from the centre of the zone, wide vessels and
their margin left out); the closed-cell curves and the tracer's cells are of the whole picture, as
the rater measured. AngioVue pictures are also cut into the five regions of 91 x 91 pixels of
Giarratano's set (one on the zone and four beside it), which are measured whole.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cont_measures as cm
import pictures as pc
import tracer as tr

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "out"
RENDERS = HERE / "work" / "renders"
rd = pc.rd
REGION = 91


def region_tiles(img: np.ndarray, row: int, col: int) -> dict:
    """Five cut-outs of 91 x 91 pixels laid out as in the set of Giarratano et al. (the judge's rule)."""
    half = REGION // 2
    out = {}
    for name, dr, dc in (("fovea", 0, 0), ("up", -(REGION - 1), 0), ("down", REGION - 1, 0), ("left", 0, -(REGION - 1)), ("right", 0, REGION - 1)):
        r0, c0 = row + dr - half, col + dc - half
        if r0 < 0 or c0 < 0 or r0 + REGION > img.shape[0] or c0 + REGION > img.shape[1]:
            continue
        out[name] = img[r0 : r0 + REGION, c0 : c0 + REGION]
    return out


def measure_whole(img: np.ndarray, um: float) -> dict:
    """A small region measured whole (no ring): bed measures and the tracer's drawing."""
    out = cm.flat(cm.measure_bed(img, um, None))
    lines = tr.trace(img, um)
    out.update({f"tr_{k}": v for k, v in tr.tracing_measures(lines, um).items()})
    return out


def measure_scan(pictures: dict, um: float, device: str) -> dict:
    """slab -> measurements, for the slabs of one scan (the superficial one gives the regions)."""
    reg = pc.regions(pictures["superficial"], um, device)
    base = {"V": reg["V"], "zone_ok": reg["zone_ok"], "zone_area_mm2": reg["zone_area_mm2"], "zone_row": reg["zone_row"], "zone_col": reg["zone_col"], "ring_mm2": float(reg["ring"].sum() * um * um * 1e-6), "bed_share": float(reg["bed"].mean())}
    out, raw = {}, {}
    for slab, img in pictures.items():
        img = np.asarray(img, dtype=float)
        raw[slab] = cm.measure_bed(img, um, reg["ring"])
        m = cm.flat(raw[slab])
        lines = tr.trace(img, um, region=reg["valid"])
        m.update({f"tr_{k}": v for k, v in tr.tracing_measures(lines, um, region=reg["ring"]).items()})
        m.update(base)
        out[slab] = m
    # does a line that ends in one slab go on in the other? Ends of S(0.4) of one slab, lines S(0.3) of the other
    for here, there in (("superficial", "deep"), ("deep", "superficial")):
        if here in raw and there in raw and 0.4 in raw[here]["_line_sets"] and 0.3 in raw[there]["_line_sets"]:
            target = raw[there]["_line_sets"][0.3].get("_set")
            if target is not None:
                found = cm.ahead_of_ends(raw[here]["_crests"], raw[here]["_line_sets"][0.4], um, target=target["mask"])
                out[here].update({f"other_slab_{k}": v for k, v in found.items()})
                # how much of the ring lies within 30 um of a line of the other slab (what a random place gives)
                near = cm.ndi.distance_transform_edt(~target["mask"]) * um <= 30.0
                out[here]["other_slab_within_30um_of_any_place"] = float(near[reg["ring"]].mean())
    return out, reg


def done_keys(path: Path) -> set:
    if not path.exists():
        return set()
    return {r["key"] for r in map(json.loads, path.read_text().splitlines())}


def write(handle, **row) -> None:
    handle.write(json.dumps(row, default=float) + "\n")
    handle.flush()


def run_real(name: str) -> None:
    path = OUT / f"measured__real__{name}.jsonl"
    done = done_keys(path)
    start = time.time()
    if name == "giarratano":
        items = pc.giarratano()
    elif name == "rose1":
        items = pc.rose1_training()
    elif name == "cardiff":
        items = [{"key": f"{eye}/s{k}", "slabs": {"superficial": p}, "um": rd.UM["triton_3mm_cardiff"], "device": "triton_3mm_cardiff"} for eye, sessions in pc.cardiff_eyes().items() for k, p in enumerate(sessions)]
    elif name == "plex_3mm":
        items = rd.scans("plex_3mm", quality=("Good",))
        for n, item in enumerate(items):  # folder names are subject codes: number the scans instead
            item["key"] = f"good{n:03d}"
    else:
        items = rd.scans(name)
    with path.open("a") as handle:
        for n, item in enumerate(items):
            if item["key"] in done:
                continue
            um = item["um"]
            if name == "giarratano":
                from PIL import Image
                from scipy import ndimage as ndi

                img = rd.read_grey(item["slabs"]["superficial"])
                label = np.asarray(Image.open(item["label"]).convert("L")) > 127
                on_fovea = bool((ndi.distance_transform_edt(~label) * um).max() >= 100.0)
                write(handle, source="real", set=name, device="angiovue_regions", slab="superficial", key=item["key"], tile="fovea" if on_fovea else "beside", **measure_whole(img, um))
                continue
            pictures = {slab: rd.read_grey(p) for slab, p in item["slabs"].items()}
            results, reg = measure_scan(pictures, um, item["device"])
            for slab, m in results.items():
                write(handle, source="real", set=name, device=item["device"], slab=slab, key=item["key"], tile=None, **m)
            if name == "rose1":
                for tile, cut in region_tiles(np.asarray(pictures["superficial"], dtype=float), reg["zone_row"], reg["zone_col"]).items():
                    write(handle, source="real", set=name, device="angiovue_3mm", slab="superficial", key=f"{item['key']}/{tile}", tile="fovea" if tile == "fovea" else "beside", **measure_whole(cut, um))
            if n % 10 == 0:
                print(f"{name}: {n + 1} of {len(items)}, {time.time() - start:.0f} s", flush=True)
    print(f"{name}: done, {len(items)} items, {time.time() - start:.0f} s")


def run_rendered(device: str) -> None:
    path = OUT / f"measured__rendered__{device}.jsonl"
    done = done_keys(path)
    um = rd.UM[device]
    groups: dict = {}
    for file in sorted((RENDERS / device).glob("*.png")):
        net, seed, slab = file.stem.split("__")
        groups.setdefault((net, seed), {})[slab] = file
    start = time.time()
    with path.open("a") as handle:
        for n, ((net, seed), files) in enumerate(groups.items()):
            key = f"{net}/{seed}"
            if key in done or "superficial" not in files:
                continue
            pictures = {slab: rd.read_grey(p) for slab, p in files.items()}
            results, reg = measure_scan(pictures, um, device)
            base = {"source": "rendered", "set": net.split("_")[0], "device": device, "net": net, "seed": seed}
            for slab, m in results.items():
                write(handle, slab=slab, key=key, tile=None, **base, **m)
            if device == "angiovue_3mm":
                for tile, cut in region_tiles(np.asarray(pictures["superficial"], dtype=float), reg["zone_row"], reg["zone_col"]).items():
                    write(handle, slab="superficial", key=f"{key}/{tile}", tile="fovea" if tile == "fovea" else "beside", **base, **measure_whole(cut, um))
            if n % 10 == 0:
                print(f"rendered {device}: {n + 1} of {len(groups)}, {time.time() - start:.0f} s", flush=True)
    print(f"rendered {device}: done, {len(groups)} acquisitions, {time.time() - start:.0f} s")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if sys.argv[1] == "real":
        run_real(sys.argv[2])
    else:
        run_rendered(sys.argv[2])

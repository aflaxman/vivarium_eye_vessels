"""The beading of the lines (cont_measures.beading) and the spread of their brightness (spread.py) for
the pictures that were measured before those measures existed: the same pictures, regions and keys
as run_measure.py.

    python run_beads.py real SET | rendered DEVICE            -> out/beads__<real|rendered>__<name>.jsonl
    python run_beads.py real SET | rendered DEVICE spread     -> out/spread__<real|rendered>__<name>.jsonl

tables.py joins these lines to the measured ones by key and slab.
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
import run_measure as rm
import spread as sp

OUT = rm.OUT
rd = pc.rd


def beads(img: np.ndarray, um: float, region: np.ndarray | None) -> dict:
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    c = cm.crests(img, um, region, w)
    return cm.beading(cm.strands(c["crest"], c["brightness"]), c["brightness"], w)


def spread_of(img: np.ndarray, um: float, region: np.ndarray | None) -> dict:
    img = np.asarray(img, dtype=float)
    w = cm.white(img)
    c = cm.crests(img, um, region, w)
    area = (img.size if region is None else int(region.sum())) * um * um * 1e-6
    return sp.brightness_spread(cm.strands(c["crest"], c["brightness"]), c["brightness"], w, area, um)


def run(kind: str, name: str, what: str = "beads") -> None:
    global beads
    if what == "spread":
        beads = spread_of
    path = OUT / f"{what}__{kind}__{name}.jsonl"
    if path.exists():
        path.unlink()
    start = time.time()
    rows = []
    if kind == "real" and name == "giarratano":
        for item in pc.giarratano():
            rows.append({"key": item["key"], "slab": "superficial", **beads(rd.read_grey(item["slabs"]["superficial"]), item["um"], None)})
    elif kind == "real":
        if name == "plex_3mm":
            items = rd.scans("plex_3mm", quality=("Good",))
        elif name == "rose1":
            items = pc.rose1_training()
        elif name == "cardiff":
            items = [{"key": f"{eye}/s{k}", "slabs": {"superficial": p}, "um": rd.UM["triton_3mm_cardiff"], "device": "triton_3mm_cardiff"} for eye, sessions in pc.cardiff_eyes().items() for k, p in enumerate(sessions)]
        else:
            items = rd.scans(name)
        for n, item in enumerate(items):
            key = f"good{n:03d}" if name == "plex_3mm" else item["key"]
            pictures = {slab: rd.read_grey(p) for slab, p in item["slabs"].items()}
            reg = pc.regions(pictures["superficial"], item["um"], item["device"])
            for slab, img in pictures.items():
                rows.append({"key": key, "slab": slab, **beads(img, item["um"], reg["ring"])})
            if name == "rose1":
                for tile, cut in rm.region_tiles(np.asarray(pictures["superficial"], dtype=float), reg["zone_row"], reg["zone_col"]).items():
                    rows.append({"key": f"{key}/{tile}", "slab": "superficial", **beads(cut, item["um"], None)})
    else:
        um = rd.UM[name]
        groups: dict = {}
        for file in sorted((rm.RENDERS / name).glob("*.png")):
            net, seed, slab = file.stem.split("__")
            groups.setdefault((net, seed), {})[slab] = file
        for (net, seed), files in groups.items():
            pictures = {slab: rd.read_grey(p) for slab, p in files.items()}
            reg = pc.regions(pictures["superficial"], um, name)
            for slab, img in pictures.items():
                rows.append({"key": f"{net}/{seed}", "slab": slab, **beads(img, um, reg["ring"])})
            if name == "angiovue_3mm":
                for tile, cut in rm.region_tiles(np.asarray(pictures["superficial"], dtype=float), reg["zone_row"], reg["zone_col"]).items():
                    rows.append({"key": f"{net}/{seed}/{tile}", "slab": "superficial", **beads(cut, um, None)})
    path.write_text("".join(json.dumps(r, default=float) + "\n" for r in rows))
    print(f"{what} {kind} {name}: {len(rows)} pictures, {time.time() - start:.0f} s")


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "beads")

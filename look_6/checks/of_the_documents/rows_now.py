"""rows_now.py: the rows of docs/validation.md, 7.10 and 7.11, read again on the tree that PYTHONPATH names.

    rows_now.py build OUT EYE[,EYE]        the field of 3 mm at the fovea of every eye, with side trees -> OUT/net_EYE.pkl
    rows_now.py measure OUT EYE[,EYE]      three nominal scans of every field under the three presets of a PLEX Elite and, under
                                           plex_3mm_export, four as the package draws them -> OUT/rows_EYE.json
    rows_now.py table OUT NAME=EYE,EYE...  medians over the nominal scans of every set of eyes, beside what the document prints

Written on 28 December 2026 in the place of a lost script; it is right where it gives, on the package of 0ede8960, what is printed."""
import json
import os
import pickle
import re
import sys
import time
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
PRESETS = tuple(os.environ.get("PRESETS", "plex_3mm,plex_3mm_matched,plex_3mm_export").split(","))
SLABS = ("superficial", "retina", "deep")
STATES = Path(os.environ.get("STATES", "/dev/shm/d/states"))


def eye(seed):
    from vivarium_eye_vessels.retina import network, plexus

    path = STATES / f"eye_{seed}.pkl"
    if not path.exists():
        state = plexus.run(seed)
        part = path.with_suffix(f".{os.getpid()}")
        part.write_bytes(pickle.dumps(state))
        os.replace(part, path)
    state = pickle.loads(path.read_bytes())
    return state, network.vessel_network(state, seed)


def build(out, seed):
    from vivarium_eye_vessels.retina import capillaries

    t = time.time()
    path = out / f"net_{seed}.pkl"
    if path.exists():
        return
    state, nodes = eye(seed)
    net = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1})
    part = path.with_suffix(".part")
    part.write_bytes(pickle.dumps(net))
    os.replace(part, path)
    print("built", seed, len(net[1]), "pieces", round(time.time() - t), "s", flush=True)


def read(shot):
    from vivarium_eye_vessels.vnv import octa_continuity as oc
    from vivarium_eye_vessels.vnv import octa_measures as om

    pictures = {s: np.asarray(shot.images[s], dtype=float) for s in SLABS}
    um = 3000.0 / pictures["superficial"].shape[0]
    valid = om.valid_mask(None, pictures["superficial"].shape)
    found = om.measure_scan(pictures, um, valid)
    region = oc.parafovea(pictures["superficial"], um, valid)
    for s in SLABS:
        more = oc.continuity(pictures[s], um, region)
        found[s].update(more)
        found[s]["alignment_020"] = None
    return found


def plain(value):
    if isinstance(value, dict):
        return {k: plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, (np.floating, float)):
        return float(value)
    if isinstance(value, (np.integer, np.bool_)):
        return int(value)
    return value


def measure(out, seed):
    from vivarium_eye_vessels.octa import acquire, presets, randomise, scene, surfaces

    path = out / f"rows_{seed}.json"
    if path.exists():
        return
    t = time.time()
    nd, sg, meta, grid = pickle.loads((out / f"net_{seed}.pkl").read_bytes())
    centre = tuple(float(v) for v in meta["field"]["centre"])
    rows = []
    for name in PRESETS:
        preset = presets.PRESETS[name]
        s = scene.build_scene(nd, sg, meta, surfaces.from_layer_grid(grid), preset, centre)
        for k in range(3):
            shot = acquire.acquire(s, 10 * seed + k, randomise.Acquisition(), slabs=SLABS)
            rows.append({"eye": seed, "preset": name, "scan": k, "drawn": 0, "rows": plain(read(shot))})
        if name == "plex_3mm_export":
            for k in range(4):
                shot = acquire.acquire(s, 100_000 + 10 * seed + k, randomise.draw(preset, 100_000 + 10 * seed + k), slabs=SLABS)
                rows.append({"eye": seed, "preset": name, "scan": k, "drawn": 1, "rows": plain(read(shot))})
        print(seed, name, round(time.time() - t), "s", flush=True)
    part = path.with_suffix(".part")
    part.write_text(json.dumps(rows))
    os.replace(part, path)


NAMES = {"superficial": "superficial", "whole retina": "retina", "deep": "deep"}


def value(row, slab, key):
    if key == "QUOTIENT":
        return row["rows"][slab]["ridge_brightness_rel"] / row["rows"]["superficial"]["ridge_brightness_rel"]
    v = row["rows"][slab].get(key)
    return np.nan if v is None else float(v)


def printed(path, head, stop):
    """(key, slab, cells) of every row of a table of the document."""
    text = Path(path).read_text(encoding="utf-8")
    text = text[text.index(head) : text.index(stop)]
    key, found = None, []
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("|---") or "What is read" in line:
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cells[0]:
            named = re.search(r"\(`(\w[\w.]*)`\)", cells[0])
            key = named.group(1) if named else "QUOTIENT"
        if cells[1] in NAMES:
            found.append((key, NAMES[cells[1]], cells[2:]))
    return found


def table(out, sets, doc):
    data = {}
    for name, eyes in sets.items():
        data[name] = [r for e in eyes for r in json.loads((out / f"rows_{e}.json").read_text())]
    first = next(iter(sets))
    print("== 7.10: printed plex_3mm / now ; printed plex_3mm_matched / now ; real")
    for key, slab, cells in printed(doc, "### 7.10", "### 7.11"):
        line = []
        for column, preset in ((1, "plex_3mm"), (2, "plex_3mm_matched")):
            values = [value(r, slab, key) for r in data[first] if r["preset"] == preset and not r["drawn"]]
            line.append(f"{cells[column]:>9} {np.nanmedian(values):9.5g}")
        print(f"{key:28}{slab:12}", " ; ".join(line), " ;", cells[3])
    print("== 7.11: printed / now for every set of eyes; real; spread of the drawn scans printed / now")
    drawn = [r for rows in data.values() for r in rows if r["drawn"]]
    for key, slab, cells in printed(doc, "### 7.11", "## 8."):
        line = []
        for column, name in enumerate(sets):
            values = [value(r, slab, key) for r in data[name] if r["preset"] == "plex_3mm_export" and not r["drawn"]]
            line.append(f"{cells[column]:>9} {np.nanmedian(values):9.5g}")
        q = np.nanpercentile([value(r, slab, key) for r in drawn], (25, 75))
        print(f"{key:28}{slab:12}", " ; ".join(line), " ;", cells[2], " ;", cells[3], f"{(q[1] - q[0]) / 1.349:.4g}")


if __name__ == "__main__":
    what, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    if what == "table":
        sets = {a.split("=")[0]: [int(e) for e in a.split("=")[1].split(",")] for a in sys.argv[3:]}
        table(out, sets, os.environ["DOC"])
    else:
        for seed in (int(e) for e in sys.argv[3].split(",")):
            {"build": build, "measure": measure}[what](out, seed)

"""Are the label files of the sets what the code, as it stands at the end, gives? Three pictures of every set (one odd seed, one
even seed, one of the validation eyes) are labelled again from their pictures and compared with the files, pixel for pixel.

    /opt/vev/bin/python -I -B verify_sets.py      -> out/verify_sets.json; exit = number of labels that differ
"""
import json
import sys
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g
import make_sets as M
import rules as R
import wander as W

PICKS = ("e6301_a0", "e6312_a2", "e6324_a4")
doc = json.loads(R.RULES_JSON.read_text())
out, differ = {}, 0
for pattern in ("units", "sprouts"):
    for slab in ("svc", "dvc", "inner"):
        sets = M.variants_for(slab, doc)
        source = g.R2SETS / f"r2_{pattern}_all_{slab}"
        for sid in PICKS:
            img = np.asarray(Image.open(source / "images" / f"{sid}.png")).astype(float)
            truth = M.truth_of(pattern, int(sid[1:5]), slab)
            cache: dict = {}
            for suffix, p in sets.items():
                name = f"g1{suffix}_{pattern}_{slab}"
                labels, _ = M.label_one(img, slab, p, truth, cache)
                for label, mask in labels.items():
                    stored = np.asarray(Image.open(g.SETS / name / "labels" / label / f"{sid}.png")) > 127
                    n = int((stored != mask).sum())
                    out.setdefault(name, {})[f"{label}/{sid}"] = n
                    differ += 1 if n else 0
                if slab == "svc" and suffix == "":
                    sigma, length = W.numbers()
                    lines, thick = labels["thin"], labels["thick"]
                    moved = (lines & thick) | (W.wander_lines(lines & ~thick, sigma, length, zlib.crc32(f"{pattern}|{sid}".encode())) & ~thick)
                    stored = np.asarray(Image.open(g.SETS / f"g1w_{pattern}_svc" / "labels" / "thin" / f"{sid}.png")) > 127
                    n = int((stored != moved).sum())
                    out.setdefault(f"g1w_{pattern}_svc", {})[f"thin/{sid}"] = n
                    differ += 1 if n else 0
                    for label in ("all", "thick"):
                        same = (g.SETS / f"g1w_{pattern}_svc" / "labels" / label / f"{sid}.png").read_bytes() == (g.SETS / name / "labels" / label / f"{sid}.png").read_bytes()
                        out[f"g1w_{pattern}_svc"][f"{label}/{sid} is the file of g1"] = bool(same)
                        differ += 0 if same else 1
        print(pattern, slab, "done", flush=True)
(g.OUT / "verify_sets.json").write_text(json.dumps(out, indent=1))
compared = sum(len(v) for v in out.values())
print(f"{compared} labels of {len(out)} sets made again and compared; labels that differ: {differ}")
sys.exit(differ)

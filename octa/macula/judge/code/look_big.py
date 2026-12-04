"""Enlarged panels for the judge's own look (three pictures side by side, each enlarged three times)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
J = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(J / "harness"))
import mh_paths as P
rd = P.colleague("realdata")
paths = {item["key"]: item["slabs"]["superficial"] for item in rd.scans("triton_3mm")}
def real(key): return np.clip(np.asarray(rd.read_grey(paths[key]), float), 0, 255).astype(np.uint8)
def sim(design, probe="as_it_is", seed=6001): return np.asarray(Image.open(J / "out" / "pictures" / f"{design}_eye{seed}__{probe}__triton_3mm__VL__cv0.35__b0.5__s1.png"))
def sheet(name, panels, scale=3):
    tiles = [np.asarray(Image.fromarray(p).resize((p.shape[1] * scale, p.shape[0] * scale), Image.LANCZOS)) for p in panels]
    gap = np.full((tiles[0].shape[0], 12), 255, np.uint8)
    out = tiles[0]
    for t in tiles[1:]:
        out = np.hstack([out, gap, t])
    Image.fromarray(out).save(J / "sheets" / name)
what = sys.argv[1]
if what == "A":
    sheet("look_big_real_real_spec.png", [real("60-69_3_L"), real("60-69_1_L"), sim("spec")])
    sheet("look_big_real_dissolve_branches.png", [real("60-69_1_L"), sim("dissolve"), sim("branches")])

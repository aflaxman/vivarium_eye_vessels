"""A sheet of the rules on two ROSE-1 TRAINING pictures, beside the graders' labels. It shows ROSE pictures and labels, so it is
written under octa/restricted/grader/ and nowhere else.

    /opt/vev/bin/python -I -B sheet_rules_rose.py     -> octa/restricted/grader/sheet_rules_on_rose1_training.png
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_sheets as S  # first: the measuring judge's folder, which grader.py puts on the path, holds a make_sheets.py of its own
import gpaths as g
import grader as gr
import rules as R

assert Path(S.__file__).resolve().parent == Path(__file__).resolve().parent

ds = g.harness_datasets()
p = R.params()
svc, dvc = ds.load("rose1_svc", "train"), ds.load("rose1_dvc", "train")
assert [s.sid for s in svc] == [f"train_{i:02d}" for i in range(1, 26)]
rows = []
for index in (0, 12):
    s, d = svc[index], dvc[index]
    sid = s.sid.split("_")[-1]
    img = 255.0 * s.image.astype(float)
    thick = ds._mask(ds.paths.ROSE1 / "SVC" / "train" / "thick_gt" / f"{sid}.tif")
    f = gr.front(img, s.valid)
    mask, lines, _ = R.rule_svc(img, f, p, valid=s.valid)
    def both(a, b):
        out = np.zeros(a.shape, np.uint8)
        out[a] = 120
        out[b] = 255
        return out
    dimg = 255.0 * d.image.astype(float)
    fd = gr.front(dimg, d.valid)
    deep, _ = R.rule_deep(fd, R.zone_of(dimg, fd.v, d.valid), p)
    rows.append((f"training picture {sid}", [np.round(img).astype(np.uint8), both(thick, s.centre), both(mask, lines), np.round(dimg).astype(np.uint8), (d.centre * 255).astype(np.uint8), (deep * 255).astype(np.uint8)]))
S.sheet(g.RESTRICTED / "sheet_rules_on_rose1_training.png", "ROSE-1, training pictures: the graders' labels and the rules of the grader model (RESTRICTED: shows ROSE pictures and labels; not to leave octa/restricted/)",
        "Superficial: thick grey, lines white. The rules read the picture alone; nothing is removed. ROSE-1 is for academic research only. Looked at by an AI model only.",
        ["superficial picture", "graders: thick and thin", "rule: thick and thin", "deep picture", "graders: deep lines", "rule: deep lines"], rows, side_in=4.2)

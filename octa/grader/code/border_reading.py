"""ROSE-1 superficial, training pictures 01 to 25 only: do the graders mark less towards the border of the picture, at
the same look, and does the fitted rule follow them there? A reading; nothing is fitted and no rule is changed by it.

    /opt/vev/bin/python -I -B border_reading.py      -> out/border_reading.json (numbers, means over the 25 pictures)

Per piece of the centre lines that a picture shows: its distance from the border, its look (z, step), whether the graders
marked it (thick: half of its pixels within a pixel of the thick label; a line: half within 2 px of a traced line) and
whether the fitted rule picks it. Nothing image-like is written; the fronts are computed in memory and not cached.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import grader as gr  # noqa: E402
import measure_graders as mg  # noqa: E402
import rules as R  # noqa: E402

CLASSES = [0, 4, 8, 16, 32, 999]
Z_BANDS = [(0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 9.0)]
STEP_BANDS = [(0.75, 1.25), (1.25, 2.0), (2.0, 9.0)]


def share(y: np.ndarray, w: np.ndarray, pick: np.ndarray) -> float | None:
    return float(np.average(y[pick], weights=w[pick])) if w[pick].sum() > 0 else None


def main() -> None:
    p = R.params()
    samples = mg.load_train("rose1_svc")
    rows: dict = {}
    for index, s in enumerate(samples):
        img = 255.0 * s.image.astype(float)
        valid = np.ones(img.shape, bool) if s.valid is None else s.valid
        f = gr.front(img, s.valid)
        thick, thin = mg.thick_of(s) & valid, s.centre & valid
        _, _, picks = R.rule_svc(img, f, p, valid=valid)
        r, c = f.row.astype(int), f.col.astype(int)
        edge = np.minimum(np.minimum(r, img.shape[0] - 1 - r), np.minimum(c, img.shape[1] - 1 - c)).astype(float)
        add = dict(n=f.piece_n.astype(float), edge=edge, z=f.z(), step=f.step(), graders_thick=gr.piece_share(f, gr.on_vessel(thick)) >= 0.5,
                   graders_line=gr.piece_share(f, gr.on_vessel(thin, reach=2)) >= 0.5, rule_thick=np.asarray(picks["thick"], bool),
                   rule_line=np.asarray(picks["thick"], bool) | np.asarray(picks["capillaries"], bool))
        for key, value in add.items():
            rows.setdefault(key, []).append(np.asarray(value))
        print(index + 1, s.sid, f.n, flush=True)
    rows = {k: np.concatenate(v) for k, v in rows.items()}
    w = rows["n"]
    out = dict(note="ROSE-1 superficial, training pictures 01 to 25. Per class of distance from the border of the picture (px): the centre-line pixels "
                    "of a picture, their look, the share that the graders marked and the share that the fitted rule picks; and the graders' share at "
                    "the same look. Numbers only; nothing was fitted on this.", pictures=len(samples), classes=[])
    for lo, hi in zip(CLASSES[:-1], CLASSES[1:]):
        pick = (rows["edge"] >= lo) & (rows["edge"] < hi)
        row = dict(low_px=lo, high_px=hi, centre_line_px_per_picture=float(w[pick].sum() / len(samples)), mean_z=float(np.average(rows["z"][pick], weights=w[pick])),
                   mean_step=float(np.average(rows["step"][pick], weights=w[pick])), graders_thick=share(rows["graders_thick"], w, pick), rule_thick=share(rows["rule_thick"], w, pick),
                   graders_line=share(rows["graders_line"], w, pick), rule_line=share(rows["rule_line"], w, pick),
                   graders_thick_at_z={f"{a:g} to {b:g}": share(rows["graders_thick"], w, pick & (rows["z"] >= a) & (rows["z"] < b)) for a, b in Z_BANDS},
                   graders_line_at_step={f"{a:g} to {b:g}": share(rows["graders_line"], w, pick & (rows["step"] >= a) & (rows["step"] < b)) for a, b in STEP_BANDS},
                   graders_line_of_the_pieces_the_rule_picks=share(rows["graders_line"], w, pick & rows["rule_line"]),
                   graders_thick_of_the_pieces_the_rule_picks=share(rows["graders_thick"], w, pick & rows["rule_thick"]))
        out["classes"].append(row)
        print(row, flush=True)
    (g.OUT / "border_reading.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

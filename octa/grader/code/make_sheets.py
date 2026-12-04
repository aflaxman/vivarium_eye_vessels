"""Step 5: sheets for people. No ROSE picture or label is read here.

    /opt/vev/bin/python -I -B make_sheets.py      -> sheets/*.png

  simulated_svc_all.png          two simulated superficial pictures: picture | label before (round 2) | label now (rule of Giarratano's graders)
  simulated_svc_thick_thin.png   the same pictures: picture | thick and thin before | now (rule of the ROSE-1 graders, fitted on ROSE-1; no ROSE content)
  simulated_dvc_thin.png         two simulated deep pictures: picture | lines before | now
  simulated_inner_large.png      two simulated pictures of both slabs: picture | large vessels before | now
  giarratano_training_regions.png   two training regions of Giarratano (CC BY 4.0): picture | graders' label | rule's marks | where they differ

Pictures are shown pixel for pixel (nearest neighbour). Colours of the difference panel are the first three slots of the
reference palette on a dark surface (validated: all pairs separate for colour-blind readers); each is named in the legend.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402
import rules as R  # noqa: E402

INK, INK2, SURFACE = "#191919", "#666666", "#ffffff"
BOTH, GRADERS_ONLY, RULE_ONLY = "#338ced", "#e76624", "#00a888"
PICKS = (("units", "e6301_a0"), ("sprouts", "e6312_a0"))


def png(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path))


def rgb(hex_colour: str) -> np.ndarray:
    return np.array([int(hex_colour[i : i + 2], 16) for i in (1, 3, 5)], dtype=np.uint8)


def thick_thin(folder: Path, sid: str) -> np.ndarray:
    thick, thin = png(folder / "labels" / "thick" / f"{sid}.png") > 127, png(folder / "labels" / "thin" / f"{sid}.png") > 127
    out = np.zeros(thick.shape, np.uint8)
    out[thick] = 120
    out[thin] = 255
    return out


def sheet(path: Path, title: str, note: str, columns: list[str], rows: list[tuple[str, list[np.ndarray]]], side_in: float = 4.6, legend: list | None = None) -> None:
    n_rows, n_cols = len(rows), len(columns)
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(side_in * n_cols + 0.5, side_in * n_rows + 1.25), facecolor=SURFACE, squeeze=False)
    for r, (row_name, panels) in enumerate(rows):
        for c, panel in enumerate(panels):
            ax = axes[r][c]
            if panel.ndim == 2:
                ax.imshow(panel, cmap="gray", vmin=0, vmax=255, interpolation="nearest")
            else:
                ax.imshow(panel, interpolation="nearest")
            ax.set_xticks([]), ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_color("#d0d0d0")
            if r == 0:
                ax.set_title(columns[c], fontsize=11, color=INK, pad=6)
            if c == 0:
                ax.set_ylabel(row_name, fontsize=10, color=INK2)
    fig.suptitle(title, fontsize=13, color=INK, x=0.02, ha="left", y=0.995)
    fig.text(0.02, 0.006, note, fontsize=8.5, color=INK2, ha="left", va="bottom", wrap=True)
    if legend:
        fig.legend(handles=[Patch(facecolor=colour, edgecolor="none", label=label) for colour, label in legend], loc="upper right", ncol=len(legend), frameon=False, fontsize=9.5, labelcolor=INK, bbox_to_anchor=(0.995, 0.975))
    fig.tight_layout(rect=(0.0, 0.035, 1.0, 0.955))
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=140, facecolor=SURFACE)
    plt.close(fig)
    print("wrote", path)


def simulated() -> None:
    note = ("Simulated pictures of round 2 (form 'all'), 304 x 304 px of 9.87 um; 'before' is the label of the sets r2_*, made from the network; 'now' is the rule of the grader model applied to this very picture, "
            "with the marks that lie on no vessel taken away. Looked at by an AI model only.")
    specs = [
        ("simulated_svc_all.png", "svc", "Superficial slab, label 'all' (policy of Giarratano's set: every visible vessel as pixels)", ["picture", "label before", "label now (g1)"],
         lambda folder, sid: png(folder / "labels" / "all" / f"{sid}.png")),
        ("simulated_svc_thick_thin.png", "svc", "Superficial slab, labels 'thick' (grey) and 'thin' (white lines) (policy of ROSE-1)", ["picture", "thick and thin before", "thick and thin now (g1)"], thick_thin),
        ("simulated_dvc_thin.png", "dvc", "Deep slab, label 'thin' (policy of ROSE-1 deep: centre lines round the avascular zone)", ["picture", "lines before", "lines now (g1)"],
         lambda folder, sid: png(folder / "labels" / "thin" / f"{sid}.png")),
        ("simulated_inner_large.png", "inner", "Slab of both, label 'large' (policy of OCTA-500: large vessels as strokes)", ["picture", "label before (lumen of 19.8 um, 2.3 px)", "label now (g1: large2 on the picture)"],
         lambda folder, sid: png(folder / "labels" / "large" / f"{sid}.png")),
    ]
    for name, slab, title, columns, label in specs:
        rows = []
        for pattern, sid in PICKS:
            old, new = g.R2SETS / f"r2_{pattern}_all_{slab}", g.SETS / f"g1_{pattern}_{slab}"
            if not (new / "labels").exists():
                print("not there yet:", new)
                continue
            rows.append((f"{pattern}, {sid}", [png(old / "images" / f"{sid}.png"), label(old, sid), label(new, sid)]))
        if rows:
            sheet(g.SHEETS / name, title, note, columns, rows)


def giarratano() -> None:
    ds = g.harness_datasets()
    samples = {s.sid: s for s in ds.load("giarratano", "train")}
    p = R.params()
    rows = []
    for sid in ("2", "1"):
        s = samples[sid]
        img = np.round(255.0 * s.image).astype(np.uint8)
        marks = R.rule_all(img.astype(float), p)
        diff = np.zeros(img.shape + (3,), np.uint8)
        diff[s.target & marks] = rgb(BOTH)
        diff[s.target & ~marks] = rgb(GRADERS_ONLY)
        diff[~s.target & marks] = rgb(RULE_ONLY)
        both = 2.0 * (s.target & marks).sum() / (s.target.sum() + marks.sum())
        rows.append((f"training region {sid} (Dice {both:.3f})", [img, (s.target * 255).astype(np.uint8), (marks * 255).astype(np.uint8), diff]))
    sheet(g.SHEETS / "giarratano_training_regions.png", f"Giarratano et al., training regions: the graders' label and the rule 'all' (grey of {p['T_ALL']:g} or more of 255)",
          "Regions of 91 x 91 px of 9.87 um (superficial slab; data set CC BY 4.0). The rule reads the picture alone; nothing is removed here. Region 2 lies beside the avascular zone, region 1 on it. Looked at by an AI model only.",
          ["picture", "graders' label", "rule's marks", "where they differ"], rows, side_in=3.9, legend=[(BOTH, "both"), (GRADERS_ONLY, "graders only"), (RULE_ONLY, "rule only")])


if __name__ == "__main__":
    giarratano()
    simulated()

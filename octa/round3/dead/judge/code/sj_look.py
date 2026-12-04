"""A drawing of the graph of saved networks about one place, the networks side by side (the second judge of the stage).

    python sj_look.py OUT.png X Y WINDOW_MM [--only-superficial] "TITLE=PREFIX[::MARK]" ...

Every piece is drawn as a line as wide as its lumen (to scale), at its saved course. Colours: drawn arteries red, drawn
veins blue; bed 0 (nerve fibre layer) cyan; superficial bed green; intermediate bed orange; deep bed purple; vessels
between beds black. MARK, if given, puts a magenta halo under some pieces:
    ::not_in=OTHERPREFIX   the pieces that the other network does not hold (two ends to 1 nm: same_tissue.pieces)
    ::mended               the pieces whose column `mended` is 2 (a join of the copy's switch "join") and, thinner, 1
With --only-superficial the intermediate and the deep bed are left out. Nothing is drawn that is not a piece of a file.
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from scipy.spatial import cKDTree

import same_tissue as ST

COLOUR = {0: "#00a8c8", 1: "#1a9a3a", 2: "#e08a00", 3: "#7a3fb0", 4: "#000000"}
KEYS = ["x0", "y0", "z0", "x1", "y1", "z1"]


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only_superficial = "--only-superficial" in sys.argv
    out, x, y, window = args[0], float(args[1]), float(args[2]), float(args[3])
    # a title may hold "=": the prefix is an absolute path, so title and prefix part at the first "=/"
    panels = [(a[: a.index("=/")], a[a.index("=/") + 1 :]) for a in args[4:]]
    size = 6.0
    fig, axes = plt.subplots(1, len(panels), figsize=(size * len(panels), size + 0.4), squeeze=False, dpi=110)
    half = window / 2
    for ax, (title, spec) in zip(axes[0], panels):
        prefix, _, mark = spec.partition("::")
        p, meta = ST.pieces(prefix)
        seg = pd.read_parquet(f"{prefix}_segments.parquet")
        near = ((p.mx > x - half - 0.1) & (p.mx < x + half + 0.1) & (p.my > y - half - 0.1) & (p.my < y + half + 0.1)).to_numpy()
        marked = np.zeros(len(p), bool)
        thin = np.zeros(len(p), bool)
        if mark.startswith("not_in="):
            q, _ = ST.pieces(mark.split("=", 1)[1])
            dist, _ = cKDTree(q[KEYS].to_numpy()).query(p[KEYS].to_numpy(), distance_upper_bound=1e-3)
            marked = ~(dist <= ST.TOLERANCE)
        elif mark == "mended" and "mended" in seg:
            marked = seg["mended"].to_numpy() == 2
            thin = seg["mended"].to_numpy() == 1
        per_mm = size * 72 / window  # points per mm
        role = p.role.to_numpy()
        kind = p.kind.to_numpy()
        bed = p.bed.to_numpy()
        lines = np.stack([p[["x0", "y0"]].to_numpy(), p[["x1", "y1"]].to_numpy()], axis=1)
        width = 2 * p.radius.to_numpy() * per_mm
        for sel, colour, widen, alpha, z in ((near & thin, "#ff9ad5", 3.0, 0.9, 1), (near & marked, "#ff00c8", 5.0, 0.9, 2)):
            if sel.any():
                ax.add_collection(LineCollection(lines[sel], colors=colour, linewidths=width[sel] + widen, alpha=alpha, zorder=z, capstyle="round"))
        drawn = role == 0
        groups = [(near & drawn & (kind == 1), "#d62020", 0.85, 3), (near & drawn & (kind == 2), "#2040d0", 0.85, 3)]
        for b in (3, 2, 0, 1, 4):
            if only_superficial and b in (2, 3):
                continue
            groups.append((near & ~drawn & (bed == b), COLOUR[b], 0.55 if b in (2, 3) else 1.0, 4 + (b in (1, 4, 0))))
        for sel, colour, alpha, z in groups:
            if sel.any():
                ax.add_collection(LineCollection(lines[sel], colors=colour, linewidths=np.maximum(width[sel], 0.6), alpha=alpha, zorder=z, capstyle="round"))
        ax.set_xlim(x - half, x + half)
        ax.set_ylim(y - half, y + half)
        ax.set_aspect("equal")
        ax.set_title(title, fontsize=9)
        ax.tick_params(labelsize=7)
        n_marked = int((near & marked & (np.abs(p.mx - x) <= half) & (np.abs(p.my - y) <= half)).sum())
        if mark:
            ax.text(0.01, 0.01, f"marked pieces in view: {n_marked}", transform=ax.transAxes, fontsize=7)
    fig.tight_layout()
    fig.savefig(out)
    print("written", out)


main()

"""The pictures of the design: slabs of every network, a sheet beside real open slabs, the
wiring and a cross-section.

    python sheets.py            (reads ../networks, writes ../sheets)
"""
from __future__ import annotations

import glob
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from PIL import Image, ImageDraw

import graphplot
import interchange as ix
import layers as layer_model
import slabs as slab_sheets
from grow import grown

HERE = Path(__file__).resolve().parent
NETWORKS = HERE.parent / "networks"
SHEETS = HERE.parent / "sheets"
DATA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data")
ix.SLABS.setdefault("superficial_and_intermediate", (ix.NFL_BED, ix.SUPERFICIAL, ix.INTERMEDIATE))


def tile(image: Image.Image | np.ndarray, size: int) -> Image.Image:
    image = Image.fromarray(image) if isinstance(image, np.ndarray) else image
    return image.convert("L").resize((size, size), Image.NEAREST if image.size[0] * 2 <= size else Image.LANCZOS)


def grid(columns: list[tuple[str, list[tuple[str, Image.Image | None]]]], out: Path, size: int = 608, note: str = "") -> None:
    """Columns of tiles with a heading per column and a caption per tile."""
    rows = max(len(tiles) for _, tiles in columns)
    gap, top, caption = 12, 40, 16
    canvas = Image.new("L", (len(columns) * (size + gap) + gap, top + rows * (size + caption + gap) + (18 if note else 0)), 255)
    draw = ImageDraw.Draw(canvas)
    for c, (heading, tiles) in enumerate(columns):
        x = gap + c * (size + gap)
        for k, line in enumerate(heading.split("\n")):
            draw.text((x, 4 + 12 * k), line, fill=0)
        for r, (text, image) in enumerate(tiles):
            y = top + r * (size + caption + gap)
            draw.text((x, y), text, fill=60)
            if image is not None:
                canvas.paste(image, (x, y + caption))
    if note:
        draw.text((gap, canvas.size[1] - 16), note, fill=60)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out)


def simulated(prefix: Path, slabs: tuple[str, ...], pixels: int = 304):
    nodes, segments, meta = ix.load(prefix)
    centre, side = tuple(meta["field"]["centre"]), meta["field"]["side"]
    return [ix.render(nodes, segments, slab, centre, side, pixels, seed=meta["seed"]) for slab in slabs], meta


def compare_open(out: Path) -> None:
    size = 608
    images, meta = simulated(NETWORKS / "2001_fovea3", ("superficial", "deep", "superficial_and_intermediate", "deep_complex", "all"))
    columns = [
        (
            f"SIMULATED, seed {meta['seed']}, design 'mesh', through the crude instrument of the kit\n(3 x 3 mm on the fovea, 304 pixels, shown at twice the size)",
            [("superficial slab of the kit: beds of the nerve fibre layer and the ganglion cell layer", tile(images[0], size)),
             ("deep slab of the kit: the deep bed alone", tile(images[1], size)),
             ("", None)],
        ),
        (
            "SIMULATED, the same network, the beds grouped as the slabs of the devices group them\n(same instrument)",
            [("superficial and intermediate beds: a slab from the ILM to below the IPL/INL border", tile(images[2], size)),
             ("intermediate and deep beds (slab 'deep_complex' of the kit): a device deep slab", tile(images[3], size)),
             ("all beds", tile(images[4], size))],
        ),
    ]
    octagon = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
    for age, subject, eye in (("20-29", "1", "ojo derecho"), ("30-39", "2", "ojo izquierdo")):
        folder = octagon / age / subject / eye
        columns.append((
            f"REAL: OCTAGON, healthy, {age} y (Topcon Triton, 3 x 3 mm)\nde Moura et al., Zenodo 10.5281/zenodo.24341401, CC BY-NC 4.0",
            [("device superficial slab", tile(Image.open(folder / "angio3superf.tif"), size)), ("device deep slab", tile(Image.open(folder / "angio3prof.tif"), size)), ("", None)],
        ))
    case = DATA / "aroma/unpacked/AROMA_test/<name of a scan removed>"
    find = lambda key: Image.open(glob.glob(str(case / f"*_sn0000_{key}__*.png"))[0])
    columns.append((
        "REAL: AROMA, no macular disease (Zeiss PLEX Elite 9000, 3 x 3 mm)\nSzwarcberg et al., Zenodo 10.5281/zenodo.18258095, CC BY 4.0",
        [("superficial slab (ILM to IPL)", tile(find("SuperficialAngioEnface"), size)), ("deep slab (IPL to OPL), projections removed", tile(find("DeepAngioEnfaceProjectionRemoved"), size)),
         ("whole retina slab", tile(find("RetinaAngioEnface"), size))],
    ))
    grid(columns, out, size, "All tiles 3 x 3 mm at the same scale. The crude instrument is fixed for all designs: it draws every lumen bright and has no projection, motion or slab model.")


def cross_section(prefix: Path, out: Path, y0: float = 0.0, half_width: float = 0.02) -> None:
    """Depth against position along the horizontal line through the fovea: the layer
    boundaries of the eye and every vessel within ``half_width`` mm of the line."""
    nodes, segs, meta = ix.load(prefix)
    state, _ = grown(meta["seed"])
    L = layer_model.Layers(meta["seed"], state["anat"])
    c, half = meta["field"]["centre"], meta["field"]["side"] / 2
    x = np.linspace(c[0] - half, c[0] + half, 1201)
    bounds = L.boundaries(np.column_stack([x, np.full_like(x, y0)]))
    fig, axes = plt.subplots(2, 1, figsize=(18, 11), gridspec_kw={"height_ratios": [1, 1]})
    xyz = nodes[["x", "y", "depth"]].to_numpy()
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    mid = 0.5 * (xyz[a] + xyz[b])
    for ax, (lo, hi, title) in zip(axes, ((c[0] - half, c[0] + half, "whole field"), (-0.9, 0.9, "the foveal pit"))):
        names = ("nfl", "gcl", "ipl", "inl", "opl", "onl", "pr")
        shades = ("#f3e9c6", "#e3ecf7", "#f4f4f4", "#e6e0f2", "#f4f4f4", "#fbe9df", "#eeeeee")
        upper = np.zeros_like(x)
        for name, shade in zip(names, shades):
            ax.fill_between(x, 1000 * upper, 1000 * bounds[name], color=shade, lw=0)
            ax.plot(x, 1000 * bounds[name], color="#999999", lw=0.6)
            upper = bounds[name]
        near = (np.abs(mid[:, 1] - y0) < half_width) & (mid[:, 0] > lo) & (mid[:, 0] < hi)
        kind, bed, radius = segs["kind"].to_numpy()[near], segs["bed"].to_numpy()[near], segs["radius"].to_numpy()[near]
        lines = np.stack([np.column_stack([xyz[a[near], 0], 1000 * xyz[a[near], 2]]), np.column_stack([xyz[b[near], 0], 1000 * xyz[b[near], 2]])], axis=1)
        colour = np.where(kind == ix.ARTERY, "#d62728", np.where(kind == ix.VEIN, "#1f3fbf", "k")).astype(object)
        for code, col in graphplot.BED_COLOUR.items():
            colour[(kind == ix.CAPILLARY) & (bed == code)] = col
        colour[(kind == ix.CAPILLARY) & (bed == ix.CONNECTING)] = "k"
        # the lumen of a vessel that crosses the section, as a disc of its size
        span_um = 1000 * (hi - lo)
        ax.add_collection(LineCollection(lines, colors=list(colour), linewidths=np.maximum(2000 * radius * 18 * 72 * 0.8 / span_um, 1.0), capstyle="round"))
        ax.set_xlim(lo, hi)
        ax.set_ylim(360, -8)
        ax.set_ylabel("depth below the inner limiting membrane, um")
        ax.set_title(f"seed {meta['seed']}: section along y = {y0:g} mm, {title} (vessels within {1000 * half_width:.0f} um of the line; depth is stretched)")
        for name, label in zip(names, ("nerve fibre layer", "ganglion cell layer", "inner plexiform layer", "inner nuclear layer", "outer plexiform layer", "outer nuclear layer", "segments, pigment epithelium")):
            k = int(np.argmin(np.abs(x - (lo + 0.04 * (hi - lo)))))
            prev = 0.0 if name == "nfl" else bounds[names[names.index(name) - 1]][k]
            if bounds[name][k] - prev > 0.006:
                ax.text(x[k], 1000 * 0.5 * (prev + bounds[name][k]), label, fontsize=7, color="#555555", va="center")
    axes[1].set_xlabel("mm from the fovea (nasal to the right)")
    from matplotlib.lines import Line2D
    handles = [Line2D([], [], color="#d62728", lw=3, label="arteriole"), Line2D([], [], color="#1f3fbf", lw=3, label="venule")]
    handles += [Line2D([], [], color=graphplot.BED_COLOUR[c_], lw=3, label=graphplot.BED_NAME[c_]) for c_ in (0, 1, 2, 3)] + [Line2D([], [], color="k", lw=2, label="capillary link between beds")]
    axes[0].legend(handles=handles, loc="lower right", fontsize=8, ncol=4)
    fig.tight_layout()
    fig.savefig(out, dpi=70)
    plt.close(fig)


def main() -> None:
    SHEETS.mkdir(parents=True, exist_ok=True)
    for prefix in sorted(NETWORKS.glob("*_nodes.parquet")):
        name = prefix.name[: -len("_nodes.parquet")]
        slab_sheets.slab_sheet(str(NETWORKS / name), str(SHEETS / f"{name}_slabs.png"))
    compare_open(SHEETS / "compare_open_2001_fovea3.png")
    graphplot.wiring(str(NETWORKS / "2001_fovea3"), str(SHEETS / "wiring_2001_1mm.png"), (0.3, 0.3, 1.3, 1.3), "seed 2001: the graph in a window of 1 x 1 mm (0.3 to 1.3 mm nasal and superior of the fovea); lumens to scale")
    cross_section(NETWORKS / "2001_fovea6", SHEETS / "cross_section_2001.png")


if __name__ == "__main__":
    main()

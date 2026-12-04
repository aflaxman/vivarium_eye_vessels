"""One code for a hand tracing of a real superficial slab and for a drawing of a simulated one.

The real side: the development part (regions 1 to 30 of 55; the rest is the project's test part and is not read) of the regions of Giarratano et al. (Edinburgh DataShare, doi:10.7488/ds/2729, CC BY 4.0;
Optovue superficial slab, 91 x 91 pixels of 9.9 um, every visible vessel traced by hand): five regions
per scan, one on the fovea and four beside it. The simulated side: the drawn vessels, the bed of the
nerve fibre layer and the superficial bed of a network (what an Optovue superficial slab holds), drawn
as a binary picture on the same grid, every vessel as wide as the tracings draw theirs, in five windows
per eye (the fovea and 1 mm nasal, temporal, superior, inferior of it).

    python measure_trace.py real OUT.json
    python measure_trace.py network OUT.json PREFIX [PREFIX ...]
    python measure_trace.py sheet OUT.png PREFIX [loss]     regions of a network beside tracings, same scale

A tracing holds the vessels that a picture showed, and a picture does not show every capillary (see the
text of ``see.py``): the network is therefore measured twice, with every capillary and after the crude
loss of ``see.lose``. The loop areas of the tracings are an upper bound on those of the bed.

Measures of one binary picture (``mask_measures``); lengths in um, the pixel is 9.9 um:

vessel fraction        share of vessel pixels.
skeleton length        length of the one-pixel skeleton over the area (mm per mm2).
stroke width           vessel fraction over skeleton length (um).
loops                  connected background regions that do not touch the border: number per mm2, area
                       (mean, median, quartiles), share of the picture inside them; their elongation
                       (square root of the ratio of the second moments about the long and the short axis;
                       1 a disc, 2 twice as long as wide) and how parallel their long axes are
                       (length of the mean of exp(2 i angle), weighted by area: 0 none, 1 all parallel).
pieces                 runs of the skeleton between two junctions or ends, 30 um or longer: length,
                       length over chord, and how parallel they are (weighted by length).
junctions              skeleton pixels with three or more neighbours, per mm2; at each the angles
                       between the three pieces (taken 30 um out): the smallest angle, and the share of
                       junctions at which two pieces run straight on (an angle over 150 degrees: a T).
density by tile        vessel fraction in the nine tiles of 0.3 mm of a region: SD over mean.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code"))
from measures import skeleton_length_px, trace_paths  # noqa: E402

UM = 9.9
SIZE = 91
GIARRATANO = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
WINDOWS = {"fovea": (0.0, 0.0), "nasal": (1.0, 0.0), "temporal": (-1.0, 0.0), "superior": (0.0, 1.0), "inferior": (0.0, -1.0)}


def _moments(rows: np.ndarray, cols: np.ndarray) -> tuple[float, float]:
    """Elongation and angle of the long axis of a set of pixels."""
    if len(rows) < 3:
        return 1.0, 0.0
    y, x = rows - rows.mean(), cols - cols.mean()
    sxx, syy, sxy = (x * x).mean() + 1 / 12, (y * y).mean() + 1 / 12, (x * y).mean()
    common = np.hypot((sxx - syy) / 2, sxy)
    major, minor = (sxx + syy) / 2 + common, max((sxx + syy) / 2 - common, 1e-9)
    return float(np.sqrt(major / minor)), float(0.5 * np.arctan2(2 * sxy, sxx - syy))


def mask_measures(mask: np.ndarray, um: float = UM) -> dict:
    mask = np.asarray(mask, bool)
    area_mm2 = mask.size * (um * 1e-3) ** 2
    out: dict = {"vessel_fraction": float(mask.mean())}
    skeleton = skeletonize(mask)
    length_um = skeleton_length_px(skeleton) * um
    out["skeleton_mm_per_mm2"] = float(1e-3 * length_um / area_mm2)
    out["stroke_width_um"] = float(mask.sum() * um * um / max(length_um, 1e-9))
    # loops
    labels, count = ndi.label(~mask)
    border = np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]]))
    closed = np.setdiff1d(np.arange(1, count + 1), border)
    areas, longs, angles = [], [], []
    for k in closed:
        rows, cols = np.nonzero(labels == k)
        areas.append(len(rows) * um * um)
        e, a = _moments(rows, cols)
        longs.append(e)
        angles.append(a)
    areas, longs, angles = np.array(areas), np.array(longs), np.array(angles)
    big = areas >= 3 * um * um  # three pixels or more: a shape can be read
    out["loops_per_mm2"] = float(len(areas) / area_mm2)
    out["share_in_closed_loops"] = float(areas.sum() / (mask.size * um * um)) if len(areas) else 0.0
    if len(areas):
        out["loop_area_um2"] = {"mean": float(areas.mean()), "median": float(np.median(areas)), "q25": float(np.quantile(areas, 0.25)), "q75": float(np.quantile(areas, 0.75)),
                                "cv": float(areas.std() / areas.mean())}
    if big.any():
        out["loop_elongation"] = {"median": float(np.median(longs[big])), "mean": float(longs[big].mean()), "share_over_2": float((longs[big] > 2).mean()), "share_over_3": float((longs[big] > 3).mean())}
        out["loops_parallel"] = float(abs((areas[big] * np.exp(2j * angles[big])).sum()) / areas[big].sum())
    # pieces of the skeleton
    paths = [p for p in trace_paths(skeleton, 2)]
    lengths, chords, directions = [], [], []
    for path in paths:
        step = np.hypot(*np.diff(path, axis=0).T)
        length = step.sum() * um
        chord = np.hypot(*(path[-1] - path[0])) * um
        if length >= 30.0 and chord > 0:
            lengths.append(length)
            chords.append(chord)
            directions.append(np.arctan2(*(path[-1] - path[0])))
    lengths, chords, directions = np.array(lengths), np.array(chords), np.array(directions)
    if len(lengths):
        out["piece_length_um"] = {"mean": float(lengths.mean()), "median": float(np.median(lengths)), "q75": float(np.quantile(lengths, 0.75)), "pieces_per_mm2": float(len(lengths) / area_mm2)}
        out["piece_length_over_chord"] = {"mean": float((lengths / chords).mean()), "median": float(np.median(lengths / chords))}
        out["pieces_parallel"] = float(abs((lengths * np.exp(2j * directions)).sum()) / lengths.sum())
    # junctions
    neighbours = ndi.convolve(skeleton.astype(int), np.ones((3, 3), int), mode="constant") - 1
    junction = skeleton & (neighbours >= 3)
    _, n_junctions = ndi.label(junction, structure=np.ones((3, 3), int))
    out["junctions_per_mm2"] = float(n_junctions / area_mm2)
    reach = max(2, int(round(30.0 / um)))
    j_labels, _ = ndi.label(ndi.binary_dilation(junction, np.ones((3, 3), bool)), structure=np.ones((3, 3), int))
    arms: dict[int, list[float]] = {}
    for path in paths:
        if len(path) < reach + 1:
            continue
        for end, inner in ((path[0], path[reach]), (path[-1], path[-1 - reach])):
            touched = set()
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    r, c = end[0] + dr, end[1] + dc
                    if 0 <= r < mask.shape[0] and 0 <= c < mask.shape[1] and j_labels[r, c] > 0:
                        touched.add(int(j_labels[r, c]))
            for k in touched:
                arms.setdefault(k, []).append(float(np.arctan2(inner[0] - end[0], inner[1] - end[1])))
    smallest, straight = [], []
    for directions_ in arms.values():
        if len(directions_) != 3:
            continue
        a = np.sort(np.array(directions_))
        gaps = np.degrees(np.diff(np.r_[a, a[0] + 2 * np.pi]))
        smallest.append(gaps.min())
        straight.append(gaps.max() > 150.0)
    if smallest:
        out["junction_angles"] = {"junctions_measured": len(smallest), "smallest_angle_deg_median": float(np.median(smallest)), "share_with_two_pieces_straight_on": float(np.mean(straight)),
                                  "share_smallest_under_60": float((np.array(smallest) < 60).mean())}
    # density by tile
    third = mask.shape[0] // 3
    tiles = np.array([mask[i * third : (i + 1) * third, j * third : (j + 1) * third].mean() for i in range(3) for j in range(3)])
    out["tile_fraction_sd_over_mean"] = float(tiles.std() / max(tiles.mean(), 1e-9))
    return out


def summarise(rows: list[dict]) -> dict:
    """Median and quartiles over regions of every number."""
    flat: dict[str, list[float]] = {}
    for row in rows:
        for key, value in row.items():
            if isinstance(value, dict):
                for sub, v in value.items():
                    flat.setdefault(f"{key}.{sub}", []).append(v)
            elif isinstance(value, (int, float)) and not isinstance(value, bool):
                flat.setdefault(key, []).append(value)
    return {key: {"median": float(np.median(v)), "q25": float(np.quantile(v, 0.25)), "q75": float(np.quantile(v, 0.75)), "regions": len(v)} for key, v in flat.items()}


def development_regions() -> list[str]:
    """The numbers of the regions that may shape a simulator: the training and the validation part of the
    project's split (octa/eval/splits.json). Regions 31 to 55 are its test part and are never read here."""
    split = json.loads((OCTA / "eval" / "splits.json").read_text())["splits"]["giarratano"]
    return sorted(split["train"] + split["val"], key=int)


def real_regions() -> list[tuple[str, np.ndarray]]:
    out = []
    for number in development_regions():
        with Image.open(GIARRATANO / "segmented_images" / f"{number}.png") as image:
            out.append((number, np.asarray(image.convert("L")) > 127))
    return out


def has_zone(mask: np.ndarray, um: float = UM) -> bool:
    """A region on the fovea: it holds a vessel-free disc of 200 um."""
    return bool((ndi.distance_transform_edt(~mask) * um).max() >= 100.0)


def draw_region(nodes: pd.DataFrame, segments: pd.DataFrame, centre: tuple[float, float], width_um: float, beds=(0, 1), over: int = 6) -> np.ndarray:
    """The drawn vessels and the chosen beds in a window of 91 x 91 pixels of 9.9 um as a binary picture:
    every vessel of the capillary model ``width_um`` wide, a drawn vessel its lumen wider than that by the same amount."""
    side = SIZE * UM * 1e-3
    x, y = nodes["x"].to_numpy(), nodes["y"].to_numpy()
    index = pd.Index(nodes.index)
    a, b = index.get_indexer(segments["a"].to_numpy()), index.get_indexer(segments["b"].to_numpy())
    role, bed, radius = segments["role"].to_numpy(), segments["bed"].to_numpy(), segments["radius"].to_numpy()
    chosen = (role == 0) | np.isin(bed, beds)
    left, top = centre[0] - side / 2, centre[1] + side / 2
    scale = over * SIZE / side
    xa, ya, xb, yb = (x[a] - left) * scale, (top - y[a]) * scale, (x[b] - left) * scale, (top - y[b]) * scale
    n = over * SIZE
    near = chosen & (np.maximum(xa, xb) > -30) & (np.minimum(xa, xb) < n + 30) & (np.maximum(ya, yb) > -30) & (np.minimum(ya, yb) < n + 30)
    canvas = Image.new("L", (n, n), 0)
    pen = ImageDraw.Draw(canvas)
    wide_mm = 1e-3 * width_um + np.where(role == 0, np.maximum(2 * radius - 0.0065, 0.0), 0.0)
    for i in np.flatnonzero(near):
        w = max(1, int(round(wide_mm[i] * scale)))
        pen.line([(xa[i], ya[i]), (xb[i], yb[i])], fill=255, width=w)
        h = w / 2.0
        pen.ellipse((xb[i] - h, yb[i] - h, xb[i] + h, yb[i] + h), fill=255)
    fine = np.asarray(canvas, float) / 255.0
    return fine.reshape(SIZE, over, SIZE, over).mean(axis=(1, 3)) >= 0.5


def network_regions(prefix: str, width_um: float, beds=(0, 1), loss: bool = False) -> list[tuple[str, np.ndarray]]:
    """``loss``: the crude loss of capillaries of ``see.py`` is applied first (a tracing holds what a picture showed)."""
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    segments = pd.read_parquet(f"{prefix}_segments.parquet")
    if loss:
        import see

        segments = see.lose(nodes, segments)
    return [(f"{Path(prefix).name}:{name}", draw_region(nodes, segments, centre, width_um, beds)) for name, centre in WINDOWS.items()]


def report(regions: list[tuple[str, np.ndarray]]) -> dict:
    rows = [dict(mask_measures(mask), region=name, on_fovea=has_zone(mask)) for name, mask in regions]
    beside = [r for r in rows if not r["on_fovea"]]
    fractions = [r["vessel_fraction"] for r in beside]
    return {
        "regions": len(rows),
        "regions_on_the_fovea": len(rows) - len(beside),
        "beside_the_fovea": summarise(beside),
        "on_the_fovea": summarise([r for r in rows if r["on_fovea"]]),
        "vessel_fraction_between_regions_sd_over_mean": float(np.std(fractions) / np.mean(fractions)) if fractions else None,
        "by_region": rows,
    }


def stroke_of_tracings() -> float:
    """Median stroke width of the tracings beside the fovea (um)."""
    widths = [mask_measures(mask)["stroke_width_um"] for _, mask in real_regions() if not has_zone(mask)]
    return float(np.median(widths))


def show(result: dict, title: str) -> None:
    s = result["beside_the_fovea"]
    keys = ("vessel_fraction", "skeleton_mm_per_mm2", "stroke_width_um", "loops_per_mm2", "share_in_closed_loops", "loop_area_um2.mean", "loop_area_um2.median",
            "loop_elongation.median", "loop_elongation.share_over_2", "loops_parallel", "piece_length_um.median", "piece_length_um.mean", "piece_length_over_chord.mean",
            "pieces_parallel", "junctions_per_mm2", "junction_angles.smallest_angle_deg_median", "junction_angles.share_with_two_pieces_straight_on", "tile_fraction_sd_over_mean")
    print(title, f"({result['regions']} regions, {result['regions_on_the_fovea']} on the fovea)")
    for key in keys:
        if key in s:
            print(f"   {key:52s} {s[key]['median']:10.3f}   ({s[key]['q25']:.3f} to {s[key]['q75']:.3f})")
    print(f"   {'vessel fraction between regions, SD over mean':52s} {result['vessel_fraction_between_regions_sd_over_mean']:10.3f}")


if __name__ == "__main__":
    mode, out = sys.argv[1], sys.argv[2]
    if mode == "real":
        result = report(real_regions())
        Path(out).write_text(json.dumps(result, indent=1) + "\n")
        show(result, "tracings (Giarratano)")
    elif mode == "network":
        width = stroke_of_tracings()
        result = {"drawn_width_um": width}
        for name, loss in (("every_capillary", False), ("after_the_crude_loss", True)):
            regions = [r for prefix in sys.argv[3:] for r in network_regions(prefix, width, loss=loss)]
            result[name] = report(regions)
            show(result[name], f"networks drawn {width:.1f} um wide, {name.replace('_', ' ')}")
        Path(out).write_text(json.dumps(result, indent=1) + "\n")
    elif mode == "sheet":
        width = stroke_of_tracings()
        mine = network_regions(sys.argv[3], width, loss=len(sys.argv) > 4 and sys.argv[4] == "loss")
        real = real_regions()
        pick = [real[i] for i in (0, 6, 11, 17, 22)]
        zoom = 5
        sheet = Image.new("L", (5 * (SIZE * zoom + 6), 2 * (SIZE * zoom + 6)), 128)
        for k, (_, mask) in enumerate(mine):
            sheet.paste(Image.fromarray((mask * 255).astype(np.uint8)).resize((SIZE * zoom, SIZE * zoom), Image.NEAREST), (k * (SIZE * zoom + 6), 0))
        for k, (_, mask) in enumerate(pick):
            sheet.paste(Image.fromarray((mask * 255).astype(np.uint8)).resize((SIZE * zoom, SIZE * zoom), Image.NEAREST), (k * (SIZE * zoom + 6), SIZE * zoom + 6))
        sheet.save(out)
    else:
        raise SystemExit(__doc__)

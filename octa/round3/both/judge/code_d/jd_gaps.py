"""The holes of the superficial bed as a picture would show them, on the graph (coordinator's notes of 10:35 and 11:16).

    python jd_gaps.py EYE OUT.json OUT.npz [--draw DIR] NAME=PREFIX [NAME=PREFIX ...]

Up to four networks of one field (6 mm at the fovea, with its saved margin of 0.4 mm), by name:
  delivered  the prototype as it is: round 1's bed of the nerve fibre layer laid and in the graph of the removal, bound 0.5 mm
  bedfirst   ORDER B: the builder's copy with {"bed0": "before"}: round 1's bed laid first and in the graph, bound 1.0 mm
  before     the prototype without a bed of the nerve fibre layer (a probe), bound 0.5 mm: "the order alone"
  after      ORDER A: the builder's mended copy as frozen: no bed of the nerve fibre layer, bound 1.0 mm
The pieces of the bed of the nerve fibre layer (bed 0) are left out of every view, so that the three are compared on
the same beds.

ONE DEFINITION, the judge's own, everything in the plane on a grid of 4 um over what the field saves:
- A vessel of the view "superficial": every piece that is not drawn and is labelled bed 1 (its centre line), and the
  lumen of every drawn vessel. View "all beds": the pieces that are not drawn of beds 1, 2, 3 and between beds (4),
  and the drawn lumens.
- Barred (no capillary is asked there): the inside of the declared outline of the avascular zone (the description of
  the network) and the nerve head (the circle of the disc). THE SLEEVES BESIDE ARTERIES ARE NOT BARRED: a gap that
  lies against an artery holds its capillary-free sleeve. (The builder barred the sleeves, so its gaps are smaller.)
- The gap at a place: the distance to the nearest vessel of the view or barred place. THE LARGEST GAP of a window: the
  largest circle with its centre in the window that holds none of them, given by its diameter.
- A gap is "made by the bound" when its circle holds a place where the network BEFORE has a vessel of the view and the
  network AFTER has none; "made by the order" when not, and its circle holds a place where the DELIVERED network has
  one and BEFORE has none; else it is "the pattern's own".
- Far from a centre line (the measure of Chen, Moult and others 2021 as the coordinator's note gives it, here ON THE
  GRAPH, no instrument): the share of the tissue farther than 30 um from the nearest centre line of the view (pieces
  that are not drawn, and the centre lines of all drawn vessels); the tissue is the region less the avascular zone,
  the nerve head and the lumens of drawn vessels of 25 um and more.
- A closed space of the superficial bed: a 4-connected part of the pixels that hold no vessel of the view and no
  barred place and that does not touch the edge of what is saved. Its area; its smallest width as the diameter of the
  largest circle in it; its minor axis from its second moments (4 x the smaller standard deviation); the distance of
  its centroid from the declared outline of the avascular zone.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import ndimage

H = 0.004  # mm, the grid
LARGE_UM = 25.0


def load(prefix: str) -> dict:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    x, y = nodes["x"].to_numpy(float), nodes["y"].to_numpy(float)
    a, b = seg["a"].to_numpy(), seg["b"].to_numpy()
    return dict(xa=x[a], ya=y[a], xb=x[b], yb=y[b], radius=seg["radius"].to_numpy(float), kind=seg["kind"].to_numpy(int), bed=seg["bed"].to_numpy(int),
                role=seg["role"].to_numpy(int), meta=meta)


class Grid:
    def __init__(self, meta: dict) -> None:
        (cx, cy), side, margin = meta["field"]["centre"], meta["field"]["side"], meta["field"]["margin"]
        self.cx, self.cy, self.side = cx, cy, side
        self.x0, self.y0 = cx - side / 2 - margin, cy - side / 2 - margin
        self.n = int(round((side + 2 * margin) / H))
        centres = (np.arange(self.n) + 0.5) * H
        self.px, self.py = np.meshgrid(self.x0 + centres, self.y0 + centres)

    def mark(self, mask: np.ndarray, x: np.ndarray, y: np.ndarray) -> None:
        j = np.floor((x - self.x0) / H).astype(np.int64)
        i = np.floor((y - self.y0) / H).astype(np.int64)
        ok = (i >= 0) & (i < self.n) & (j >= 0) & (j < self.n)
        mask[i[ok], j[ok]] = True

    def lines(self, net: dict, sel: np.ndarray, step: float = 0.001) -> np.ndarray:
        """The pixels that the centre lines of the pieces ``sel`` pass."""
        mask = np.zeros((self.n, self.n), bool)
        xa, ya, xb, yb = (net[k][sel] for k in ("xa", "ya", "xb", "yb"))
        count = np.maximum(1, np.ceil(np.hypot(xb - xa, yb - ya) / step).astype(np.int64)) + 1
        rep = np.repeat(np.arange(len(xa)), count)
        t = (np.arange(len(rep)) - np.repeat(np.cumsum(count) - count, count)) / np.repeat(count - 1, count)
        self.mark(mask, xa[rep] + t * (xb - xa)[rep], ya[rep] + t * (yb - ya)[rep])
        return mask

    def lumens(self, net: dict, sel: np.ndarray, step: float = 0.0015) -> np.ndarray:
        """The pixels in the lumen of the pieces ``sel`` (points along and across every piece, a disc at its ends)."""
        mask = np.zeros((self.n, self.n), bool)
        xa, ya, xb, yb, r = (net[k][sel] for k in ("xa", "ya", "xb", "yb", "radius"))
        length = np.hypot(xb - xa, yb - ya)
        along = np.maximum(1, np.ceil(length / step).astype(np.int64)) + 1
        across = 2 * np.ceil(r / step).astype(np.int64) + 1
        total = along * across
        rep = np.repeat(np.arange(len(xa)), total)
        k = np.arange(len(rep)) - np.repeat(np.cumsum(total) - total, total)
        ia, ic = k // across[rep], k % across[rep]
        t = ia / (along[rep] - 1)
        s = (ic / np.maximum(across[rep] - 1, 1) * 2.0 - 1.0) * r[rep]
        safe = np.maximum(length[rep], 1e-9)
        ux, uy = (xb - xa)[rep] / safe, (yb - ya)[rep] / safe
        self.mark(mask, xa[rep] + t * (xb - xa)[rep] - s * uy, ya[rep] + t * (yb - ya)[rep] + s * ux)
        # discs at the nodes, so that a bend leaves no notch
        for qx, qy in ((xa, ya), (xb, yb)):
            m = int(np.ceil(r.max() / H)) if len(r) else 0
            for di in range(-m, m + 1):
                for dj in range(-m, m + 1):
                    inside = np.hypot(di * H, dj * H) <= r
                    if inside.any():
                        self.mark(mask, qx[inside] + dj * H, qy[inside] + di * H)
        return mask

    def polygon(self, points: np.ndarray) -> np.ndarray:
        from matplotlib.path import Path as MplPath

        mask = np.zeros((self.n, self.n), bool)
        if len(points) < 3:
            return mask
        x0, y0, x1, y1 = points[:, 0].min(), points[:, 1].min(), points[:, 0].max(), points[:, 1].max()
        box = (self.px >= x0) & (self.px <= x1) & (self.py >= y0) & (self.py <= y1)
        inside = MplPath(points).contains_points(np.column_stack([self.px[box], self.py[box]]))
        mask[box] = inside
        return mask

    def window(self, cx: float, cy: float, side: float) -> np.ndarray:
        return (np.abs(self.px - cx) <= side / 2) & (np.abs(self.py - cy) <= side / 2)


def views(net: dict, grid: Grid) -> dict:
    drawn = net["role"] == 0
    not_drawn = ~drawn
    out = dict(
        s=grid.lines(net, not_drawn & (net["bed"] == 1)),
        a=grid.lines(net, not_drawn & np.isin(net["bed"], (1, 2, 3, 4))),
        lumen=grid.lumens(net, drawn),
        lumen_large=grid.lumens(net, drawn & (2000 * net["radius"] >= LARGE_UM)),
        drawn_lines=grid.lines(net, drawn),
    )
    return out


def largest(dist: np.ndarray, window: np.ndarray, grid: Grid) -> tuple[float, tuple[int, int]]:
    d = np.where(window, dist, -1.0)
    at = np.unravel_index(int(np.argmax(d)), d.shape)
    return float(d[at]), (int(at[0]), int(at[1]))


def spaces(free: np.ndarray, dist: np.ndarray, to_zone: np.ndarray, grid: Grid, field: np.ndarray) -> dict[str, np.ndarray]:
    label, count = ndimage.label(free)
    if count == 0:
        return {k: np.zeros(0) for k in ("area", "width", "minor", "zone", "x", "y")}
    index = np.arange(1, count + 1)
    edge = np.zeros(count + 1, bool)
    for line in (label[0], label[-1], label[:, 0], label[:, -1]):
        edge[np.unique(line)] = True
    size = ndimage.sum_labels(np.ones_like(label, np.float64), label, index)
    sx = ndimage.sum_labels(grid.px, label, index) / size
    sy = ndimage.sum_labels(grid.py, label, index) / size
    sxx = ndimage.sum_labels(grid.px**2, label, index) / size - sx**2
    syy = ndimage.sum_labels(grid.py**2, label, index) / size - sy**2
    sxy = ndimage.sum_labels(grid.px * grid.py, label, index) / size - sx * sy
    # a pixel is a square of H: its own spread is added, so that one pixel has a width
    sxx, syy = sxx + H * H / 12, syy + H * H / 12
    low = 0.5 * (sxx + syy) - np.sqrt(np.maximum(0.25 * (sxx - syy) ** 2 + sxy**2, 0.0))
    width = 2.0 * ndimage.maximum(dist, label, index)
    zone = ndimage.mean(to_zone, label, index)
    in_field = (np.abs(sx - grid.cx) <= grid.side / 2) & (np.abs(sy - grid.cy) <= grid.side / 2)
    keep = ~edge[1:] & in_field
    return dict(area=(size * H * H)[keep], width=width[keep], minor=(4.0 * np.sqrt(np.maximum(low, 0.0)))[keep], zone=zone[keep], x=sx[keep], y=sy[keep])


PAIRS = (("before", "after", "the bound, no bed in the graph"), ("bedfirst", "after", "order A against order B, the bound 1.0 mm in both"), ("delivered", "before", "the order, at the bound 0.5 mm"),
         ("delivered", "bedfirst", "the bound, with the bed in the graph"), ("delivered", "after", "delivered to frozen: order and bound together"))


def draw(path: Path, nets: dict[str, dict], centre: tuple[float, float], radius: float, title: str, half: float = 0.55) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    colours = {0: "#b9b9b9", 1: "#e8590c", 2: "#2f9e44", 3: "#1c7ed6", 4: "#868e96"}
    names = [k for k in ("delivered", "bedfirst", "before", "after") if k in nets]
    if len(names) == 4:
        names.remove("before")
    label = {"delivered": "DELIVERED (bed 0 in the graph, 0.5 mm)", "bedfirst": "ORDER B (bed 0 in the graph, 1.0 mm)", "before": "no bed 0, 0.5 mm", "after": "ORDER A, frozen (no bed 0, 1.0 mm)"}
    fig, axes = plt.subplots(2, len(names), figsize=(4.6 * len(names), 9.4), dpi=80, squeeze=False)
    for col, name in enumerate(names):
        net = nets[name]
        mx, my = 0.5 * (net["xa"] + net["xb"]), 0.5 * (net["ya"] + net["yb"])
        near = (np.abs(mx - centre[0]) <= half + 0.05) & (np.abs(my - centre[1]) <= half + 0.05)
        for row, beds in enumerate(((0, 1), (1, 2, 3, 4))):
            ax = axes[row, col]
            for bed in sorted(beds, key=lambda k: (k == 1, -k)):
                sel = near & (net["role"] != 0) & (net["bed"] == bed)
                segs = np.stack([np.column_stack([net["xa"][sel], net["ya"][sel]]), np.column_stack([net["xb"][sel], net["yb"][sel]])], axis=1)
                ax.add_collection(LineCollection(segs, colors=colours[bed], linewidths=1.1 if bed == 1 else 0.7))
            for kind, colour in ((1, "#a51111"), (2, "#1b2a8a")):
                sel = near & (net["role"] == 0) & (net["kind"] == kind)
                segs = np.stack([np.column_stack([net["xa"][sel], net["ya"][sel]]), np.column_stack([net["xb"][sel], net["yb"][sel]])], axis=1)
                widths = np.maximum(2 * net["radius"][sel] / (2 * half) * 4.6 * 72 * 0.8, 0.8)
                ax.add_collection(LineCollection(segs, colors=colour, linewidths=widths, capstyle="round"))
            ax.add_patch(plt.Circle(centre, radius, fill=False, color="black", lw=1.0, ls="--"))
            ax.set_xlim(centre[0] - half, centre[0] + half)
            ax.set_ylim(centre[1] - half, centre[1] + half)
            ax.set_aspect("equal")
            ax.set_xticks([]), ax.set_yticks([])
            ax.set_title(f"{label[name]}\n{'superficial bed (orange); round 1 bed 0 grey' if row == 0 else 'beds 1 to 3 (orange, green, blue), between beds grey'}", fontsize=7.5)
    fig.suptitle(title + f"\nwindow {2 * half:.1f} mm about ({centre[0]:.2f}, {centre[1]:.2f}); dashed: the circle of {2000 * radius:.0f} um; arteries dark red, veins dark blue", fontsize=8.5)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def three_largest(dist: np.ndarray, window: np.ndarray, grid: Grid) -> list[list[float]]:
    """The three largest circles of a window that hold no vessel, each centre outside twice the radius of those before."""
    d = np.where(window, dist, -1.0)
    out = []
    for _ in range(3):
        at = np.unravel_index(int(np.argmax(d)), d.shape)
        r = float(d[at])
        if r <= 0:
            break
        x, y = float(grid.px[at]), float(grid.py[at])
        out.append([round(2000 * r, 1), round(x, 3), round(y, 3)])
        d[(grid.px - x) ** 2 + (grid.py - y) ** 2 <= (2 * r) ** 2] = -1.0
    return out


def main() -> None:
    eye, out_json, out_npz = sys.argv[1], sys.argv[2], sys.argv[3]
    draw_dir = Path(sys.argv[sys.argv.index("--draw") + 1]) if "--draw" in sys.argv else None
    prefixes = dict(arg.split("=", 1) for arg in sys.argv[4:] if "=" in arg and not arg.startswith("--"))
    order = [k for k in ("delivered", "bedfirst", "before", "after") if k in prefixes]
    nets = {k: load(prefixes[k]) for k in order}
    meta = nets["after"]["meta"]
    grid = Grid(meta)
    outline = np.asarray(meta["avascular_zone_outline_mm"], float)
    zone = grid.polygon(outline)
    disc_xy, disc_r = meta["anat"]["disc"], float(meta["anat"]["disc_radius"])
    disc = np.hypot(grid.px - disc_xy[0], grid.py - disc_xy[1]) <= disc_r
    barred = zone | disc
    to_zone = ndimage.distance_transform_edt(~zone) * H if zone.any() else np.full(zone.shape, np.inf)
    r_fovea = np.hypot(grid.px, grid.py)
    windows = {"6 mm at the fovea": grid.window(0.0, 0.0, 6.0), "4 mm about (0.5, 0)": grid.window(0.5, 0.0, 4.0), "3 mm at the fovea": grid.window(0.0, 0.0, 3.0)}
    regions = {"ring 0.5 to 1.5 mm": (r_fovea >= 0.5) & (r_fovea < 1.5), "ring 1.5 to 3.0 mm": (r_fovea >= 1.5) & (r_fovea < 3.0) & windows["6 mm at the fovea"], "the 6 mm field": windows["6 mm at the fovea"]}
    drawn = views(nets["after"], grid)  # the drawn vessels are the same in every state
    v = {k: (drawn if k == "after" else dict(drawn, s=grid.lines(nets[k], (nets[k]["role"] != 0) & (nets[k]["bed"] == 1)), a=grid.lines(nets[k], (nets[k]["role"] != 0) & np.isin(nets[k]["bed"], (1, 2, 3, 4))))) for k in order}
    result: dict = {"eye": int(eye), "states": order, "grid_um": 1000 * H, "zone_area_mm2": float(zone.sum() * H * H), "zone_equivalent_radius_mm": float(np.sqrt(zone.sum() * H * H / np.pi)), "views": {}}
    tables: dict[str, np.ndarray] = {}
    tissue = ~barred & ~drawn["lumen_large"]
    result["superficial_bed_mm_per_mm2 (rough, from the pixels of its centre lines)"] = None
    for view in ("s", "a"):
        occupied = {k: v[k][view] | drawn["lumen"] | barred for k in order}
        dist = {k: ndimage.distance_transform_edt(~occupied[k]) * H for k in order}
        block: dict = {}
        to_emptied = {}
        for a_, b_, _ in PAIRS:
            if a_ in v and b_ in v:
                emptied = v[a_][view] & ~v[b_][view]
                to_emptied[(a_, b_)] = (emptied, ndimage.distance_transform_edt(~emptied) * H if emptied.any() else np.full(zone.shape, np.inf))
        for wname, window in windows.items():
            row: dict = {}
            for k in order:
                d, at = largest(dist[k], window, grid)
                row[k] = {"largest_gap_um": round(2000 * d, 1), "at_mm": [round(float(grid.px[at]), 3), round(float(grid.py[at]), 3)], "three_largest (um, x, y)": three_largest(dist[k], window, grid)}
            d, at = largest(dist["after"], window, grid)
            made = "the pattern's own"
            for a_, b_, what in (("before", "after", "the bound"), ("bedfirst", "after", "the order: order B holds a vessel there"), ("delivered", "before", "the order: the delivered network holds a vessel there")):
                if (a_, b_) in to_emptied and to_emptied[(a_, b_)][1][at] < d:
                    made = what
                    break
            row["the_largest_gap_after_was_made_by"] = made
            row["gap_at_that_place_um"] = {k: round(2000 * float(dist[k][at]), 1) for k in order}
            if "bedfirst" in v:
                d2, at2 = largest(dist["bedfirst"], window, grid)
                row["the_largest_gap_of_order_B_was_made_by"] = "the bound: the delivered network holds a vessel there" if (("delivered", "bedfirst") in to_emptied and to_emptied[("delivered", "bedfirst")][1][at2] < d2) else "the pattern's own"
            for (a_, b_), (emptied, to) in to_emptied.items():
                holds = window & (to < dist[b_])
                key = f"largest_gap_about_a_place_emptied_from_{a_}_to_{b_}"
                if holds.any():
                    dd, where = largest(np.where(holds, dist[b_], -1.0), window, grid)
                    row[key] = {"um": round(2000 * dd, 1), "at_mm": [round(float(grid.px[where]), 3), round(float(grid.py[where]), 3)], "gap_there_um": {k: round(2000 * float(dist[k][where]), 1) for k in order}}
                else:
                    row[key] = None
            block[wname] = row
        for (a_, b_), (emptied, to) in to_emptied.items():
            lab, cnt = ndimage.label(ndimage.binary_dilation(emptied, iterations=3))
            sizes: list = []
            if cnt:
                reach, index = ndimage.distance_transform_edt(lab == 0, return_distances=True, return_indices=True)
                near_lab = lab[index[0], index[1]]
                holds = windows["6 mm at the fovea"] & (reach * H < dist[b_])
                best = ndimage.maximum(np.where(holds, dist[b_], 0.0), near_lab, np.arange(1, cnt + 1))
                sizes = sorted((2000 * np.asarray(best)).round(1).tolist(), reverse=True)
            block[f"gaps_about_the_parts_emptied_from_{a_}_to_{b_} (6 mm field, one circle per part)"] = {
                "parts": int(cnt), "pixels_emptied_mm_of_centre_line (about)": round(float(emptied.sum() * H), 2), "wider_than_150um": int(sum(s_ > 150 for s_ in sizes)), "wider_than_200um": int(sum(s_ > 200 for s_ in sizes)),
                "wider_than_250um": int(sum(s_ > 250 for s_ in sizes)), "largest_um": sizes[:6]}
        far: dict = {}
        for k in order:
            cl = ndimage.distance_transform_edt(~(v[k][view] | drawn["drawn_lines"])) * H
            far[k] = {rname: {f"farther_than_{um}um": round(float((cl[region & tissue] > um / 1000).mean()), 5) for um in (30, 50, 75)} for rname, region in regions.items()}
        block["share_of_the_tissue_far_from_every_centre_line"] = far
        result["views"]["superficial" if view == "s" else "all beds"] = block
        if view == "s":
            for k in order:
                table = spaces(~occupied[k], dist[k], to_zone, grid, windows["6 mm at the fovea"])
                for column, values in table.items():
                    tables[f"{k}_{column}"] = values.astype(np.float32)
                result.setdefault("closed_spaces_superficial", {})[k] = {"spaces": int(len(table["area"])), "area_mm2_sum": float(table["area"].sum()), "largest_area_mm2": float(table["area"].max()) if len(table["area"]) else 0.0,
                                                                         "median_area_um2": float(1e6 * np.median(table["area"])) if len(table["area"]) else 0.0, "largest_width_um": float(1000 * table["width"].max()) if len(table["width"]) else 0.0}
            if draw_dir is not None:
                six = block["6 mm at the fovea"]
                at = six["after"]["at_mm"]
                draw(draw_dir / f"e{eye}_largest_after.png", nets, (at[0], at[1]), six["after"]["largest_gap_um"] / 2000, f"eye {eye}: the largest gap of the superficial bed in order A (made by: {six['the_largest_gap_after_was_made_by']})")
                for a_, b_, name in (("before", "after", "bound"), ("bedfirst", "after", "orderAB")):
                    made = six.get(f"largest_gap_about_a_place_emptied_from_{a_}_to_{b_}")
                    if made is not None:
                        draw(draw_dir / f"e{eye}_{name}.png", nets, (made["at_mm"][0], made["at_mm"][1]), made["um"] / 2000, f"eye {eye}: the largest gap about a place emptied from '{a_}' to '{b_}'")
    Path(out_json).parent.mkdir(parents=True, exist_ok=True)
    Path(out_json).write_text(json.dumps(result, indent=1) + "\n")
    np.savez_compressed(out_npz, **tables)
    s6 = result["views"]["superficial"]["6 mm at the fovea"]
    a6 = result["views"]["all beds"]["6 mm at the fovea"]
    print("gaps eye", eye, "| superficial 6 mm:", {k: s6[k]["largest_gap_um"] for k in order}, "at", s6["after"]["at_mm"], "by", s6["the_largest_gap_after_was_made_by"], "| B's by", s6.get("the_largest_gap_of_order_B_was_made_by"),
          "| all beds:", {k: a6[k]["largest_gap_um"] for k in order}, a6["the_largest_gap_after_was_made_by"],
          "| far30 ring", {k: result["views"]["superficial"]["share_of_the_tissue_far_from_every_centre_line"][k]["ring 0.5 to 1.5 mm"]["farther_than_30um"] for k in order})


if __name__ == "__main__":
    main()

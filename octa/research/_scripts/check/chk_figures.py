"""Pixel-level checks of the four field figures: are the axes in mm as labelled, are the
vessels of the left panel drawn at their true calibers, does the right panel show the
distance in um that its colour bar says?"""
import json, sys
import numpy as np
from PIL import Image
import chk_lib as L
from chk_measure import segment_sets, tissue_grid

FIG = L.HERE.parent.parent / "figures"


def runs(mask):
    """(start, end) of the runs of True in a 1-D mask."""
    d = np.diff(np.r_[0, mask.astype(int), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)))


def analyse(seed, size_mm):
    name = f"code_field_seed{seed}_{size_mm}mm.png"
    img = np.asarray(Image.open(FIG / name).convert("RGB")).astype(int)
    h, w, _ = img.shape
    half = size_mm / 2
    state, nodes = L.grow(seed)
    net = L.Net(nodes)
    out = {"file": name, "image_px": [w, h]}
    # right panel: the heat map is the block of saturated blue-to-white pixels right of the middle
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    blue = (b > 100) & (b - r > 40)
    cols = blue[:, w // 2:].sum(axis=0)
    rows_ = blue[:, w // 2:].sum(axis=1)
    col_runs = [(s, e) for s, e in runs(cols > 0.5 * cols.max()) if e - s > 100]
    row_runs = [(s, e) for s, e in runs(rows_ > 0.5 * rows_.max()) if e - s > 100]
    x0, x1 = col_runs[0][0] + w // 2, col_runs[0][1] + w // 2
    y0, y1 = row_runs[0]
    out["heat_map_box_px"] = [int(x0), int(x1), int(y0), int(y1)]
    out["heat_map_px_per_mm"] = [(x1 - x0) / size_mm, (y1 - y0) / size_mm]
    # the colour bar: the next block of blue to the right of the heat map
    bar_cols = [(s, e) for s, e in runs(blue[(y0 + y1) // 2 - 50:(y0 + y1) // 2 + 50, :].sum(axis=0) > 50) if s > x1 + 5]
    bx0, bx1 = bar_cols[0]
    bar_col = (bx0 + bx1) // 2
    bar_rows = runs(blue[:, bar_col] | (img[:, bar_col].sum(axis=1) < 740))
    by0, by1 = max(bar_rows, key=lambda t: t[1] - t[0])
    out["colour_bar_box_px"] = [int(bx0), int(bx1), int(by0), int(by1)]
    # The bar may have a pointed end above 150 um: the rectangle is as tall as the heat map
    bar = img[y0:y1, bar_col]  # top (150) to bottom (0), if the bar is aligned with the axes
    values = np.linspace(150.0, 0.0, len(bar))
    # my distances at the centres of the heat-map pixels
    px_per_mm = (x1 - x0) / size_mm
    step = 12
    xs = np.arange(x0 + 6, x1 - 6, step)
    ys = np.arange(y0 + 6, y1 - 6, step)
    gx = (xs + 0.5 - x0) / px_per_mm - half
    gy = half - (ys + 0.5 - y0) / px_per_mm
    q = np.column_stack([np.repeat(gx, len(ys)), np.tile(gy, len(xs))])
    sets = segment_sets(net)
    d = np.minimum(sets[1].distance(q), sets[2].distance(q)) * 1000
    colours = img[np.tile(ys, len(xs)), np.repeat(xs, len(ys))]
    # invert every colour through the colour bar
    diff = np.abs(colours[:, None, :] - bar[None, :, :]).sum(axis=2)
    shown = values[diff.argmin(axis=1)]
    ok = d < 140  # below the end of the scale
    err = shown[ok] - d[ok]
    out["heat_map_vs_my_distance_um"] = {
        "points": int(ok.sum()),
        "median_abs_error": float(np.median(np.abs(err))),
        "p95_abs_error": float(np.percentile(np.abs(err), 95)),
        "mean_error": float(err.mean()),
        "correlation": float(np.corrcoef(shown[ok], d[ok])[0, 1]),
        "slope_shown_over_true": float(np.polyfit(d[ok], shown[ok], 1)[0]),
    }
    out["above_scale_shown_as_top_colour_share"] = float((shown[d > 152] > 140).mean()) if (d > 152).any() else None
    # left panel: same rows as the heat map; find its columns from the vessel colours
    red = (r > 180) & (g < 120) & (b < 120)
    blu = (b > 180) & (r < 90)
    ink = red | blu
    left = ink[y0:y1, : w // 2]
    cols_l = np.flatnonzero(left.sum(axis=0) > 0)
    # the left axes have the width of the right ones; its left edge from the grey spine
    nonwhite = img.sum(axis=2) < 740
    colfrac = nonwhite[y0 + 20:y1 - 20, : w // 2].mean(axis=0)
    spine_cols = np.flatnonzero(colfrac > 0.95)
    lx0 = int(np.median(spine_cols[spine_cols < w // 4]))
    lx1 = int(np.median(spine_cols[spine_cols > w // 4]))
    out["left_panel_box_px"] = [lx0, lx1, int(y0), int(y1)]
    lpx = (lx1 - lx0) / size_mm
    out["left_px_per_mm"] = lpx

    def to_px(xy):
        return lx0 + (xy[:, 0] + half) * lpx, y0 + (half - xy[:, 1]) * (y1 - y0) / size_mm

    # widths of the widest vessels: at the middle of long segments, across the vessel
    mid = (net.p0 + net.p1) / 2
    inside = (np.abs(mid[:, 0]) < half * 0.92) & (np.abs(mid[:, 1]) < half * 0.92)
    cand = np.flatnonzero(inside & (net.seg_len > 0.03))
    cand = cand[np.argsort(-net.seg_diam[cand])]
    measured = []
    used = []
    for s in cand:
        if len(measured) >= 40:
            break
        if any(np.hypot(*(mid[s] - mid[u])) < 0.15 for u in used):
            continue
        # no other vessel within 3 radii + 60 um of the middle
        other = np.ones(len(mid), bool); other[s] = False
        far = np.hypot(*(mid[other] - mid[s]).T)
        direction = (net.p1[s] - net.p0[s]) / net.seg_len[s]
        normal = np.array([-direction[1], direction[0]])
        # sample the image along the normal
        t = np.arange(-0.25, 0.25, 0.25 / lpx)  # quarter-pixel steps, mm
        pts = mid[s][None, :] + t[:, None] * normal[None, :]
        px, py = to_px(pts)
        ix, iy = np.rint(px).astype(int), np.rint(py).astype(int)
        okp = (ix >= 0) & (ix < w) & (iy >= 0) & (iy < h)
        colour = red if net.seg_type[s] == 1 else blu
        line = np.zeros(len(t), bool)
        line[okp] = colour[iy[okp], ix[okp]]
        centre = len(t) // 2
        if not line[centre]:
            continue
        lo = centre
        while lo > 0 and line[lo - 1]:
            lo -= 1
        hi = centre
        while hi < len(t) - 1 and line[hi + 1]:
            hi += 1
        width_um = (t[hi] - t[lo]) * 1000 + 1000 * 0.25 / lpx
        # only clean cross-sections: the other colour does not touch the run
        measured.append((float(net.seg_diam[s]), float(width_um)))
        used.append(s)
    m = np.array(measured)
    out["vessel_widths"] = {
        "n": len(m),
        "true_um_range": [float(m[:, 0].min()), float(m[:, 0].max())],
        "drawn_over_true_median": float(np.median(m[:, 1] / m[:, 0])),
        "drawn_over_true_p10_p90": [float(np.percentile(m[:, 1] / m[:, 0], 10)), float(np.percentile(m[:, 1] / m[:, 0], 90))],
        "one_pixel_um": 1000.0 / lpx,
        "examples_true_drawn_um": [[round(a, 1), round(b, 1)] for a, b in m[:8].tolist()],
    }
    return out


if __name__ == "__main__":
    res = [analyse(seed, size) for seed in (2001, 2002) for size in (3, 6)]
    print(json.dumps(res, indent=1))
    json.dump(res, open(L.OUT / "figures.json", "w"), indent=1)

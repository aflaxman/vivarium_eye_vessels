"""The grader model, part 1: what a picture shows, and the tools every rule shares.

A rule may use only what a grader has: the picture as exported. So everything here starts from a grey
picture (0 to 255) and nothing else.

    front(img, valid)        the centre lines that the picture shows, cut into pieces, each with its look
    component_filter(...)    a person traces lines, not dots: marked centre lines shorter than a length are dropped
    centre_lines(...)        marked pieces as one-pixel lines (junction pixels between marked pieces included)
    draw_strokes(...)        marked pieces as strokes of a width per piece (pixels whose centre lies within half
                             the width of the smoothed course)
    on_vessel(...)           the ONE use of the truth on a simulated picture: which marked centre-line pixels lie
                             on a vessel (within a pixel of a true centre line or lumen); it can only take away
    found_share(...)         how much of a graders' centre line lies within a tolerance of the rule's
    planted(...)             a test picture: lines of known place, width and contrast in noise of known level

The centre lines a picture shows (candidates): the skeleton of everything that is line-like or a wide vessel,
  line-like     Hessian at sigma 1 px: the low eigenvalue below -K0 x SD of the picture (the ribbon about a ridge,
                generous; the rules cut later by the look);
  wide vessels  the measuring judge's wide_vessels (bright against the picture's median and plateau, at least
                35 um wide, 250 um long): their mask, so that a vessel with a flat top has one centre line.
The union is thinned to one pixel. Lines found this way hang together through branchings and crossings, as traced
lines do (a first version took the maxima across each ridge, as the set maker's apparent.candidates does: its lines
came in dashes of a median of 5 px, 1,500 to a picture, where the graders' lines of ROSE-1 are 7 to 30 connected nets).
The look of a piece (about 8 pixels of a path between junctions): mean grey profile across it (raw picture,
bilinear, every quarter pixel), then the measuring judge's line_profile_measures: the grey on the ridge
(peak), the lowest grey beside it within 60 um on each side (gap), the width at half height between the
two (each side its own gap).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g  # noqa: E402

sys.path.insert(0, str(g.OCTA / "design" / "judging_instrument" / "measure_code"))
import measures as ms  # noqa: E402  (the measuring judge's: trace_paths, hessian, wide_vessels, line_profile_measures)

UM = g.UM
EIGHT = np.ones((3, 3), dtype=bool)
K0 = 0.10  # candidates: least curvature across a thin ridge, in SDs of the picture per pixel^2 (generous; the rules cut later)
PIECE_PX = 8  # pixels of a path that share one cross-section
SPUR_PX = 4  # a free-ended path shorter than this is a hair of the thinning, not a line
OFFSETS = np.arange(-9.0, 9.0 + 1e-6, 0.25)  # px across the path
WIDE_SEARCH_PX = 2.5  # a skeleton of a wide vessel may lie this far beside its ridge
LOCAL_BOX = 91  # px: the side of the box of the local mean and SD (the regions of Giarratano are 91 px)


@dataclass
class Front:
    """What a picture shows. Arrays over pieces unless said otherwise."""

    shape: tuple
    mean: float  # of the picture (valid pixels)
    sd: float
    v: float  # plateau of the wide vessels (the judge's V), or the 99.5th percentile where there are none
    skeleton: np.ndarray  # bool picture: every candidate centre-line pixel
    junction: np.ndarray  # bool picture: skeleton pixels that belong to no piece (joined to three or more)
    piece_of: np.ndarray  # int32 picture: index of the piece of a skeleton pixel, -1 elsewhere
    paths: list  # ordered (n, 2) pixel paths (row, column); a piece is a slice of one
    piece_path: np.ndarray  # index of the path
    piece_start: np.ndarray  # first pixel of the piece in its path
    piece_n: np.ndarray  # pixels
    wide: np.ndarray  # bool: a piece of a wide vessel's skeleton
    peak: np.ndarray  # grey on the ridge (NaN where no ridge profile was found)
    gap: np.ndarray  # mean of the two lowest greys beside it
    fwhm_px: np.ndarray  # width at half height, pixels
    smooth: np.ndarray  # grey smoothed with sigma 1 px, mean over the piece's pixels (always there)
    curvature: np.ndarray  # -low eigenvalue of the Hessian at sigma 1, mean over the piece (grey per px^2)
    local_mean: np.ndarray  # mean and SD of the picture in a box of LOCAL_BOX px about the piece
    local_sd: np.ndarray
    path_px: np.ndarray  # pixels of the whole path between junctions
    component_px: np.ndarray  # pixels of the connected candidate skeleton that holds the piece
    row: np.ndarray  # middle pixel
    col: np.ndarray

    @property
    def n(self) -> int:
        return len(self.piece_n)

    def pixels(self, k: int) -> np.ndarray:
        path = self.paths[self.piece_path[k]]
        return path[self.piece_start[k] : self.piece_start[k] + self.piece_n[k]]

    # the looks that the rules are written on -------------------------------------------------
    def z(self) -> np.ndarray:
        """Grey on the ridge in SDs of the picture above its mean (the reading of large2)."""
        return (self.grey() - self.mean) / self.sd

    def z_local(self) -> np.ndarray:
        """The same against the mean and SD of the 91 px box about the piece."""
        return (self.grey() - self.local_mean) / self.local_sd

    def grey(self) -> np.ndarray:
        """Grey on the ridge: the peak of the mean profile; where none was found, the smoothed grey."""
        return np.where(np.isfinite(self.peak), self.peak, self.smooth)

    def contrast(self) -> np.ndarray:
        """(ridge - gap) / ridge: how far the line stands out of what lies beside it; 0 where no profile."""
        with np.errstate(invalid="ignore", divide="ignore"):
            out = (self.peak - self.gap) / np.maximum(self.peak, 1e-9)
        return np.where(np.isfinite(out), out, 0.0)

    def step(self) -> np.ndarray:
        """(ridge - gap) in SDs of the picture; 0 where no profile."""
        out = (self.peak - self.gap) / self.sd
        return np.where(np.isfinite(out), out, 0.0)

    def step_local(self) -> np.ndarray:
        out = (self.peak - self.gap) / self.local_sd
        return np.where(np.isfinite(out), out, 0.0)


def _local_stats(img: np.ndarray, box: int = LOCAL_BOX) -> tuple[np.ndarray, np.ndarray]:
    mean = ndi.uniform_filter(img, box, mode="reflect")
    square = ndi.uniform_filter(img * img, box, mode="reflect")
    return mean, np.sqrt(np.maximum(square - mean * mean, 1e-9))


def _normals(path: np.ndarray, k: int = 3) -> tuple[np.ndarray, np.ndarray]:
    p = path.astype(float)
    index = np.arange(len(p))
    t = p[np.minimum(index + k, len(p) - 1)] - p[np.maximum(index - k, 0)]
    norm = np.maximum(np.hypot(t[:, 0], t[:, 1]), 1e-9)
    return t[:, 1] / norm, -t[:, 0] / norm


def _align(profiles: np.ndarray) -> np.ndarray:
    """Each profile centred on the middle of its part above half its own height (the set maker's apparent():
    the skeleton of a wide vessel lies a pixel or two beside its ridge)."""
    near = np.nonzero(np.abs(OFFSETS) <= WIDE_SEARCH_PX)[0]
    out = []
    for p in profiles:
        top = int(near[np.argmax(p[near])])
        level = 0.5 * (p[top] + np.percentile(p, 10))
        left, right = ms.crossing(p, OFFSETS, top, -1, level), ms.crossing(p, OFFSETS, top, 1, level)
        if np.isfinite(left) and np.isfinite(right):
            out.append(np.interp(OFFSETS + 0.5 * (left + right), OFFSETS, p))
    return np.array(out)


def prune_spurs(skeleton: np.ndarray, least: int = SPUR_PX, rounds: int = 2) -> np.ndarray:
    """A skeleton without its hairs: paths shorter than `least` pixels that end free (no neighbour beyond the path at
    one end) are taken away, twice. A person traces no hairs; the thinning of a ragged ribbon makes them."""
    skeleton = skeleton.copy()
    for _ in range(rounds):
        degree = ndi.convolve(skeleton.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - 1
        removed = False
        for path in ms.trace_paths(skeleton, least=1):
            n = len(path)
            if n >= least:
                continue
            if n == 1:
                free = degree[path[0, 0], path[0, 1]] <= 1
            else:
                free = degree[path[0, 0], path[0, 1]] == 1 or degree[path[-1, 0], path[-1, 1]] == 1
            if free:
                skeleton[path[:, 0], path[:, 1]] = False
                removed = True
        if not removed:
            break
    return skeleton


def front(img: np.ndarray, valid: np.ndarray | None = None, k0: float = K0, with_wide: bool = True) -> Front:
    """The centre lines that a picture shows and the look of each piece. img: grey 0 to 255."""
    img = np.asarray(img, dtype=float)
    valid = np.ones(img.shape, bool) if valid is None else np.asarray(valid, dtype=bool)
    mean, sd = float(img[valid].mean()), float(img[valid].std())
    wide = ms.wide_vessels(img, UM, valid) if with_wide else None
    v = wide["V"] if wide is not None else float(np.percentile(ndi.gaussian_filter(img, 0.7)[valid], 99.5))
    hess = ms.hessian(img, 1.0)
    smooth = ndi.gaussian_filter(img, 1.0)
    ridge = (hess["low"] < -k0 * sd) & valid
    wide_skeleton = np.zeros(img.shape, bool)  # here: the pixels of the wide vessels (their pieces have their profiles centred first)
    if wide is not None:
        ridge |= wide["mask"] & valid
        wide_skeleton = wide["mask"] & valid
    skeleton = prune_spurs(skeletonize(ridge))
    paths = ms.trace_paths(skeleton, least=2)
    in_path = np.zeros(img.shape, bool)
    for path in paths:
        in_path[path[:, 0], path[:, 1]] = True
    junction = skeleton & ~in_path
    # isolated pixels are no candidates: a junction pixel has neighbours, a single pixel has none
    junction &= ndi.convolve(skeleton.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") > 1
    skeleton = in_path | junction
    components, _ = ndi.label(skeleton, structure=EIGHT)
    component_size = np.bincount(components.ravel())
    local_mean, local_sd = _local_stats(img)

    piece_path, piece_start, piece_n = [], [], []
    for index, path in enumerate(paths):
        n = len(path)
        count = max(1, int(round(n / PIECE_PX)))
        edges = np.linspace(0, n, count + 1).astype(int)
        for i in range(count):
            piece_path.append(index)
            piece_start.append(edges[i])
            piece_n.append(edges[i + 1] - edges[i])
    piece_path, piece_start, piece_n = (np.array(a, dtype=np.int64) for a in (piece_path, piece_start, piece_n))
    count = len(piece_n)
    piece_of = np.full(img.shape, -1, dtype=np.int32)
    is_wide = np.zeros(count, bool)
    peak, gap, fwhm = (np.full(count, np.nan) for _ in range(3))
    smooth_mean, curvature, loc_mean, loc_sd = (np.zeros(count) for _ in range(4))
    path_px, component_px, row, col = (np.zeros(count) for _ in range(4))

    # profiles of every path at once: normals from the path where it is long enough, else from the Hessian
    all_rows, all_cols, all_nr, all_nc, path_offset = [], [], [], [], np.zeros(len(paths) + 1, dtype=np.int64)
    for index, path in enumerate(paths):
        if len(path) >= 7:
            nr, nc = _normals(path)
        else:
            nr, nc = hess["across_r"][path[:, 0], path[:, 1]], hess["across_c"][path[:, 0], path[:, 1]]
        all_rows.append(path[:, 0]), all_cols.append(path[:, 1]), all_nr.append(nr), all_nc.append(nc)
        path_offset[index + 1] = path_offset[index] + len(path)
    if paths:
        profiles = ms.sample_profiles(img, np.concatenate(all_rows).astype(float), np.concatenate(all_cols).astype(float), np.concatenate(all_nr), np.concatenate(all_nc), OFFSETS)
    for k in range(count):
        path = paths[piece_path[k]]
        sl = slice(piece_start[k], piece_start[k] + piece_n[k])
        pix = path[sl]
        piece_of[pix[:, 0], pix[:, 1]] = k
        is_wide[k] = wide_skeleton[pix[:, 0], pix[:, 1]].mean() >= 0.5
        smooth_mean[k] = smooth[pix[:, 0], pix[:, 1]].mean()
        curvature[k] = -hess["low"][pix[:, 0], pix[:, 1]].mean()
        middle = pix[len(pix) // 2]
        row[k], col[k] = middle
        loc_mean[k], loc_sd[k] = local_mean[middle[0], middle[1]], local_sd[middle[0], middle[1]]
        path_px[k] = len(path)
        component_px[k] = component_size[components[middle[0], middle[1]]]
        block = profiles[path_offset[piece_path[k]] + piece_start[k] : path_offset[piece_path[k]] + piece_start[k] + piece_n[k]]
        if is_wide[k]:
            block = _align(block)
            if len(block) < max(2, piece_n[k] // 2):
                continue
        m = ms.line_profile_measures(block.mean(axis=0), OFFSETS, UM)
        if m and np.isfinite(m["fwhm_um"]):
            peak[k], gap[k], fwhm[k] = m["peak"], m["gap"], m["fwhm_um"] / UM
    return Front(img.shape, mean, sd, float(v), skeleton, junction, piece_of, paths, piece_path, piece_start, piece_n, is_wide, peak, gap, fwhm,
                 smooth_mean, curvature, loc_mean, loc_sd, path_px, component_px, row, col)


# ----------------------------------------------------------------------------- marking and drawing


def marked_pixels(f: Front, pick: np.ndarray) -> np.ndarray:
    """Centre-line pixels of the picked pieces, with the junction pixels that touch one of them."""
    mask = np.zeros(f.shape, bool)
    inside = f.piece_of >= 0
    mask[inside] = pick[f.piece_of[inside]]
    return mask | (f.junction & ndi.binary_dilation(mask, structure=EIGHT))


def component_filter(f: Front, pick: np.ndarray, least_px: float) -> np.ndarray:
    """A person traces lines, not dots: of the picked pieces, those in a connected marked centre line of at
    least `least_px` pixels (pieces and the junction pixels between them)."""
    if least_px <= 1 or not pick.any():
        return pick.copy()
    mask = marked_pixels(f, pick)
    components, _ = ndi.label(mask, structure=EIGHT)
    size = np.bincount(components.ravel())
    keep_pixel = (size >= least_px)[components] & mask
    out = np.zeros(f.n, bool)
    inside = f.piece_of >= 0
    out[np.unique(f.piece_of[inside & keep_pixel])] = True
    return out & pick


def hysteresis(f: Front, strong: np.ndarray, weak: np.ndarray) -> np.ndarray:
    """Pieces that are `weak` and hang together, along marked centre lines, with a `strong` piece."""
    weak = weak | strong
    mask = marked_pixels(f, weak)
    components, _ = ndi.label(mask, structure=EIGHT)
    seeds = np.zeros(f.shape, bool)
    inside = f.piece_of >= 0
    seeds[inside] = strong[f.piece_of[inside]]
    has = np.zeros(components.max() + 1, bool)
    has[np.unique(components[seeds])] = True
    has[0] = False
    out = np.zeros(f.n, bool)
    out[np.unique(f.piece_of[inside & has[components]])] = True
    return out & weak


def centre_lines(f: Front, pick: np.ndarray, keep: np.ndarray | None = None) -> np.ndarray:
    """One-pixel lines of the picked pieces. `keep` (bool picture) takes centre-line pixels away (the truth
    of a simulated picture); it never adds one."""
    mask = marked_pixels(f, pick)
    if keep is not None:
        mask &= keep
    return skeletonize(mask) if mask.any() else mask


def _strokes(ax: np.ndarray, ay: np.ndarray, bx: np.ndarray, by: np.ndarray, half_width: np.ndarray, shape: tuple) -> np.ndarray:
    """Pixels whose centre lies within half_width (pixels) of a straight piece from (ax, ay) to (bx, by);
    pixel (row r, column c) has its centre at x = c + 0.5, y = r + 0.5. After the renderer's _strokes."""
    out = np.zeros(shape, dtype=bool)
    if len(ax) == 0:
        return out
    reach = int(np.ceil(half_width.max() + np.hypot(bx - ax, by - ay).max() / 2.0)) + 1
    offsets = np.arange(-reach, reach + 1)
    chunk = max(1000, int(4e6 / (2 * reach + 1) ** 2))
    for start in range(0, len(ax), chunk):
        sl = slice(start, start + chunk)
        mx, my = 0.5 * (ax[sl] + bx[sl]), 0.5 * (ay[sl] + by[sl])
        col = np.floor(mx).astype(int)[:, None, None] + offsets[None, None, :]
        row = np.floor(my).astype(int)[:, None, None] + offsets[None, :, None]
        qx, qy = col + 0.5 - ax[sl][:, None, None], row + 0.5 - ay[sl][:, None, None]
        dx, dy = (bx[sl] - ax[sl])[:, None, None], (by[sl] - ay[sl])[:, None, None]
        l2 = dx * dx + dy * dy
        t = np.clip((qx * dx + qy * dy) / np.maximum(l2, 1e-12), 0.0, 1.0)
        near = np.hypot(qx - t * dx, qy - t * dy) <= half_width[sl][:, None, None]
        near &= (row >= 0) & (row < shape[0]) & (col >= 0) & (col < shape[1])
        out[np.broadcast_to(row, near.shape)[near], np.broadcast_to(col, near.shape)[near]] = True
    return out


def _smooth(values: np.ndarray, window: int = 5) -> np.ndarray:
    """Moving mean over `window` along a path, fewer at the ends (which stay where they are): the course of
    a pixel path without its staircase (the set maker's smooth_path; a stroke drawn round the staircase itself
    comes out 0.4 px too wide)."""
    n = len(values)
    out = values.astype(float).copy()
    half = window // 2
    for i in range(n):
        reach = min(half, i, n - 1 - i)
        out[i] = values[i - reach : i + reach + 1].mean()
    return out


def draw_strokes(f: Front, pick: np.ndarray, width_px: np.ndarray, keep: np.ndarray | None = None, bridge_px: float = 1.5) -> np.ndarray:
    """The picked pieces as strokes: every pixel whose centre lies within half the width of its piece of the
    smoothed course of the path. `width_px`: per piece. `keep` (bool picture): centre-line pixels that may
    be drawn (the truth of a simulated picture); a stretch of a path that is not kept is not drawn.
    Junction pixels between drawn pieces are marked themselves, so that a stroke does not break there."""
    ax, ay, bx, by, hw = [], [], [], [], []
    drawn = np.zeros(f.shape, bool)
    for index, path in enumerate(f.paths):
        pieces = np.nonzero(f.piece_path == index)[0]
        if not pick[pieces].any():
            continue
        n = len(path)
        ok = np.zeros(n, bool)
        width = np.zeros(n)
        for k in pieces:
            sl = slice(f.piece_start[k], f.piece_start[k] + f.piece_n[k])
            ok[sl] = pick[k]
            width[sl] = width_px[k]
        if keep is not None:
            ok &= keep[path[:, 0], path[:, 1]]
        if not ok.any():
            continue
        drawn[path[ok, 0], path[ok, 1]] = True
        x, y = _smooth(path[:, 1]) + 0.5, _smooth(path[:, 0]) + 0.5
        if n == 1:
            ax.append(x), ay.append(y), bx.append(x), by.append(y), hw.append(0.5 * width)
            continue
        seg = ok[:-1] & ok[1:]
        ax.append(x[:-1][seg]), ay.append(y[:-1][seg]), bx.append(x[1:][seg]), by.append(y[1:][seg])
        hw.append(0.5 * np.minimum(width[:-1], width[1:])[seg])
        single = ok & ~np.r_[seg, False] & ~np.r_[False, seg]  # a kept pixel between two that are not
        if single.any():
            ax.append(x[single]), ay.append(y[single]), bx.append(x[single]), by.append(y[single]), hw.append(0.5 * width[single])
    if not ax:
        return drawn
    mask = _strokes(*(np.concatenate(a) for a in (ax, ay, bx, by, hw)), f.shape)
    mask |= drawn
    return mask | (f.junction & ndi.binary_dilation(drawn, structure=EIGHT))


# ----------------------------------------------------------------------------- truth, agreement


def on_vessel(truth_centre: np.ndarray, truth_lumen: np.ndarray | None = None, reach: int = 1) -> np.ndarray:
    """Where a mark of a rule lies on a vessel of a simulated picture: within `reach` pixels (3 x 3 for 1) of
    a true centre line, or of a pixel whose centre lies in a lumen. This map only takes marks away."""
    truth = np.asarray(truth_centre, dtype=bool)
    if truth_lumen is not None:
        truth = truth | np.asarray(truth_lumen, dtype=bool)
    return ndi.binary_dilation(truth, structure=EIGHT, iterations=reach) if reach > 0 else truth


def found_share(reference_lines: np.ndarray, marks: np.ndarray, tolerance: int = 2, valid: np.ndarray | None = None) -> float:
    """Share of the pixels of a reference centre line that have a mark within `tolerance` pixels."""
    reference = np.asarray(reference_lines, dtype=bool)
    if valid is not None:
        reference = reference & valid
    if not reference.any():
        return float("nan")
    near = ndi.binary_dilation(marks, structure=EIGHT, iterations=tolerance) if tolerance > 0 else marks
    return float((reference & near).sum() / reference.sum())


def piece_share(f: Front, mask: np.ndarray) -> np.ndarray:
    """Per piece: the share of its pixels that lie in `mask`."""
    inside = f.piece_of >= 0
    total = np.bincount(f.piece_of[inside], minlength=f.n).astype(float)
    hit = np.bincount(f.piece_of[inside & mask], minlength=f.n).astype(float)
    return hit / np.maximum(total, 1.0)


def stroke_across(label: np.ndarray, f: Front, k: int) -> float:
    """Width of a label's stroke across piece k: the run of labelled samples along the normal that holds the
    path or begins within a pixel of it, median over the piece (px). NaN where the piece is not in the label."""
    pix = f.pixels(k)
    path = f.paths[f.piece_path[k]]
    if len(path) >= 5:
        nr, nc = _normals(path)
        nr, nc = nr[f.piece_start[k] : f.piece_start[k] + f.piece_n[k]], nc[f.piece_start[k] : f.piece_start[k] + f.piece_n[k]]
    else:
        return float("nan")
    offsets = np.arange(-8.0, 8.0 + 1e-6, 0.125)
    inside = ms.sample_profiles(label.astype(float), pix[:, 0].astype(float), pix[:, 1].astype(float), nr, nc, offsets) >= 0.5
    mid = len(offsets) // 2
    widths = []
    for run in inside:
        start = mid
        if not run[mid]:
            near = np.nonzero(run[mid - 8 : mid + 9])[0]
            if len(near) == 0:
                continue
            start = mid - 8 + int(near[np.argmin(np.abs(near - 8))])
        left = start
        while left > 0 and run[left - 1]:
            left -= 1
        right = start
        while right < len(run) - 1 and run[right + 1]:
            right += 1
        widths.append((right - left + 1) * 0.125)
    return float(np.median(widths)) if len(widths) >= max(2, len(pix) // 2) else float("nan")


# ----------------------------------------------------------------------------- planted pictures


def planted(lines: list[dict], shape: tuple = (304, 304), ground: float = 40.0, noise_sd: float = 0.0, speckle_cv: float = 0.0, seed: int = 0) -> tuple[np.ndarray, list[np.ndarray]]:
    """A test picture of known content. Each line: dict(points=[(row, col), ...] a polyline through pixel
    centres, fwhm_px=..., height=... grey levels above the ground). A line has a Gaussian profile across it of
    that width at half height. Noise: additive Gaussian of noise_sd, and multiplicative (speckle-like, gamma)
    with coefficient of variation speckle_cv. Returns the picture (float, 0 to 255, clipped) and, per line,
    its true centre line as a bool picture (the pixels that hold the polyline)."""
    rng = np.random.default_rng(seed)
    rr, cc = np.indices(shape, dtype=float)
    signal = np.zeros(shape)
    truths = []
    for line in lines:
        pts = np.asarray(line["points"], dtype=float)
        best = np.full(shape, np.inf)
        truth = np.zeros(shape, bool)
        for (r0, c0), (r1, c1) in zip(pts[:-1], pts[1:]):
            dr, dc = r1 - r0, c1 - c0
            t = np.clip(((rr - r0) * dr + (cc - c0) * dc) / max(dr * dr + dc * dc, 1e-12), 0.0, 1.0)
            best = np.minimum(best, np.hypot(rr - r0 - t * dr, cc - c0 - t * dc))
            steps = int(np.ceil(4 * np.hypot(dr, dc))) + 1
            s = np.linspace(0.0, 1.0, steps)
            pr, pc = np.round(r0 + s * dr).astype(int), np.round(c0 + s * dc).astype(int)
            ok = (pr >= 0) & (pr < shape[0]) & (pc >= 0) & (pc < shape[1])
            truth[pr[ok], pc[ok]] = True
        sigma = line["fwhm_px"] / 2.3548
        signal = np.maximum(signal, line["height"] * np.exp(-0.5 * (best / sigma) ** 2))
        truths.append(truth)
    img = ground + signal
    if speckle_cv > 0:
        shape_k = 1.0 / speckle_cv**2
        img = img * rng.gamma(shape_k, 1.0 / shape_k, size=shape)
    if noise_sd > 0:
        img = img + rng.normal(0.0, noise_sd, size=shape)
    return np.clip(img, 0.0, 255.0), truths

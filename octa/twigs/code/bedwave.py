"""How the capillaries of the superficial bed of a network wave: what rule T2 takes its numbers from.

    measure(net) -> dict

strand        the capillary pieces of bed 1 between two junctions (nodes where the number of pieces of the
              network that meet is not two), as one polyline.
waviness of   for strands of at least LEAST_UM: the root mean square distance of its nodes from its chord
a strand      (um), its length over its chord, and its wavelength: twice its length over the number of
              times its distance from the chord (signed) changes sign plus one.
path          from the middle of a strand, 100 um each way through the bed: at a junction the capillary
              that turns least is taken; given only if 200 um could be walked. Its length over chord
              (200 um over the distance of its ends) and the root mean square distance from the straight
              line fitted to it: what a straight twig of 200 um would have to be like to run as the bed runs.
"""
from __future__ import annotations

import numpy as np

import twigs as T

LEAST_UM = 60.0


def _strands(net: T.Network) -> tuple[list[np.ndarray], np.ndarray]:
    seg = net.segments
    a, b = seg["a"].to_numpy().astype(np.int64), seg["b"].to_numpy().astype(np.int64)
    n = len(net.nodes)
    degree = np.bincount(a, minlength=n) + np.bincount(b, minlength=n)
    cap = np.nonzero((seg["bed"].to_numpy() == 1) & (seg["kind"].to_numpy() == 3))[0]
    cap_degree = np.bincount(a[cap], minlength=n) + np.bincount(b[cap], minlength=n)
    inner = (degree == 2) & (cap_degree == 2)  # a node inside a strand
    # adjacency of capillary pieces by node
    order = np.argsort(np.r_[a[cap], b[cap]], kind="stable")
    ends = np.r_[a[cap], b[cap]][order]
    piece = np.r_[cap, cap][order]
    start = np.searchsorted(ends, np.arange(n + 1))
    other = {}
    used = np.zeros(len(seg), dtype=bool)
    strands = []
    for p in cap:
        if used[p]:
            continue
        chain = [a[p], b[p]]
        used[p] = True
        for side in (0, 1):
            here = chain[-1] if side == 0 else chain[0]
            prev = p
            while inner[here]:
                nxt = [q for q in piece[start[here] : start[here + 1]] if q != prev]
                if len(nxt) != 1 or used[nxt[0]]:
                    break
                q = nxt[0]
                used[q] = True
                here = b[q] if a[q] == here else a[q]
                prev = q
                if side == 0:
                    chain.append(here)
                else:
                    chain.insert(0, here)
        strands.append(np.array(chain))
    return strands, cap


def measure(net: T.Network, paths: int = 2000) -> dict:
    x, y = net.nodes["x"].to_numpy(float), net.nodes["y"].to_numpy(float)
    strands, cap = _strands(net)
    rms, loc, wave, length_all = [], [], [], []
    for chain in strands:
        px, py = 1000.0 * x[chain], 1000.0 * y[chain]
        step = np.hypot(np.diff(px), np.diff(py))
        length = float(step.sum())
        length_all.append(length)
        chord = float(np.hypot(px[-1] - px[0], py[-1] - py[0]))
        if length < LEAST_UM or chord < 1e-6 or len(chain) < 5:
            continue
        ux, uy = (px[-1] - px[0]) / chord, (py[-1] - py[0]) / chord
        off = (px - px[0]) * (-uy) + (py - py[0]) * ux
        rms.append(float(np.sqrt(np.mean(off[1:-1] ** 2))))
        loc.append(length / chord)
        signs = np.sign(off[1:-1])
        signs = signs[signs != 0]
        changes = int((np.diff(signs) != 0).sum()) if len(signs) > 1 else 0
        wave.append(2.0 * length / (changes + 1))
    # paths of 200 um through the bed
    seg = net.segments
    a, b = seg["a"].to_numpy().astype(np.int64), seg["b"].to_numpy().astype(np.int64)
    n = len(net.nodes)
    order = np.argsort(np.r_[a[cap], b[cap]], kind="stable")
    ends = np.r_[a[cap], b[cap]][order]
    far = np.r_[b[cap], a[cap]][order]
    start = np.searchsorted(ends, np.arange(n + 1))
    seed = int(net.meta["seed"])
    pick = np.argsort(T.hash_of(seed, 7201, np.arange(len(cap))))[: min(paths, len(cap))]
    path_loc, path_rms = [], []
    for p in cap[pick]:
        halves = []
        for first, second in ((a[p], b[p]), (b[p], a[p])):
            pts = [np.array([0.5 * (x[first] + x[second]), 0.5 * (y[first] + y[second])]), np.array([x[second], y[second]])]
            prev, here, done = first, second, float(np.hypot(*(pts[1] - pts[0])))
            while done < 0.1:
                nxt = far[start[here] : start[here + 1]]
                nxt = nxt[nxt != prev]
                if len(nxt) == 0:
                    break
                d0 = np.array([x[here] - x[prev], y[here] - y[prev]])
                d1 = np.stack([x[nxt] - x[here], y[nxt] - y[here]], axis=1)
                cos = (d1 @ d0) / np.maximum(np.hypot(*d1.T) * np.hypot(*d0), 1e-15)
                k = int(np.argmax(cos))
                prev, here = here, int(nxt[k])
                pts.append(np.array([x[here], y[here]]))
                done += float(np.hypot(*(pts[-1] - pts[-2])))
            if done < 0.1:
                halves = []
                break
            # cut to 100 um exactly
            over = done - 0.1
            last = pts[-1] - pts[-2]
            pts[-1] = pts[-1] - last / max(np.hypot(*last), 1e-15) * over
            halves.append(np.array(pts))
        if len(halves) < 2:
            continue
        line = np.concatenate([halves[0][::-1], halves[1][1:]])
        chord = float(np.hypot(*(line[-1] - line[0])))
        path_loc.append(0.2 / max(chord, 1e-9))
        centred = line - line.mean(axis=0)
        _, _, vt = np.linalg.svd(centred, full_matrices=False)
        path_rms.append(float(1000.0 * np.sqrt(np.mean((centred @ vt[1]) ** 2))))
    q = lambda v, p: float(np.percentile(v, p)) if len(v) else float("nan")
    return {
        "strands": len(strands), "strand_length_um_median": q(length_all, 50), "strands_measured": len(rms),
        "strand_rms_um_median": q(rms, 50), "strand_rms_um_quartiles": [q(rms, 25), q(rms, 75)],
        "strand_length_over_chord_median": q(loc, 50), "strand_wavelength_um_median": q(wave, 50), "strand_wavelength_um_quartiles": [q(wave, 25), q(wave, 75)],
        "paths_of_200um": len(path_loc), "path_length_over_chord_median": q(path_loc, 50), "path_length_over_chord_quartiles": [q(path_loc, 25), q(path_loc, 75)],
        "path_share_straight_1.03": float(np.mean(np.array(path_loc) <= 1.03)) if path_loc else float("nan"),
        "path_rms_um_median": q(path_rms, 50), "path_rms_um_quartiles": [q(path_rms, 25), q(path_rms, 75)],
    }  # fmt: skip


if __name__ == "__main__":
    import json
    import sys

    for prefix in sys.argv[1:]:
        print(prefix.split("/")[-3:], json.dumps(measure(T.load(prefix)), indent=1))

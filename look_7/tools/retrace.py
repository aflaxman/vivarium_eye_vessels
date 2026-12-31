"""retrace.py OUT_FOLDER DENSITY SPREAD MEDIAN HOST=DEEP_PICTURE ... : the small vessels of the deep slab of a network of the model
(HOST: an eye of /dev/shm/d/unseen7/OUT/networks) are taken out, and the lines that a program finds in the deep picture of
another scan are laid in their place, at the depth of the deep bed: a test of the camera on vessels that the model has not made.
Lines: ridges of the picture down to a threshold that gives DENSITY mm a mm2 in the outer field, moved to the crest by a
parabola, smoothed over 10 um. Lumens (um): by the rank of the brightness of a line, smoothed over 80 um along it:
exp(normal) of the standard deviation SPREAD about MEDIAN. Writes OUT_FOLDER/tr_HOST.pkl (nodes, segments, meta, grid)."""
import os, pickle, sys
S = "SCRATCH"; sys.path[:0] = [S + "/wt/src", S + "/tools_real"]
import numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import NearestNDInterpolator
from scipy.special import ndtri
import shape as Z
from vivarium_eye_vessels.retina import interchange as ix
from skimage.morphology import remove_small_objects
from vivarium_eye_vessels.vnv.octa_measures import trace_paths

FAINT = float(os.environ.get("FAINT", "0"))  # mm a mm2 of faint lines in the gaps


def lines(path, density):
    a = np.asarray(Image.open(path).convert("L"), float); b = nd.zoom(a, 2, order=3, mode="nearest"); g = nd.gaussian_filter(b, 1.0)
    k, t = Z.ridges(nd.gaussian_filter(b, 0.6)); dark = Z.middle_of(k); away = nd.distance_transform_edt(~dark) * 5.0
    edge = np.zeros_like(dark); edge[24:-24, 24:-24] = True; Z.LENGTH = density
    sk, q = Z.lines_of(k, t, ~dark & (away > 450) & edge)
    deep_in = dark & (nd.distance_transform_edt(dark) * 5.0 > 60); sk = sk & ~deep_in  # the grain well inside the dark middle is no vessel
    cross = sk & (nd.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1 >= 3); knots, n = nd.label(nd.binary_dilation(cross, np.ones((3, 3))) & sk, np.ones((3, 3)))
    centres = np.array(nd.center_of_mass(knots > 0, knots, np.arange(1, n + 1))) if n else np.zeros((0, 2))
    out = []
    if FAINT:  # a second pass for the faint lines in the gaps: ridges of a finer scale, more than 20 um from a line of the first pass
        rr, rc, cc = (nd.gaussian_filter(nd.gaussian_filter(b, 0.6), 1.2, order=o) for o in ((2, 0), (1, 1), (0, 2))); mean, half = (rr + cc) / 2, np.hypot((rr - cc) / 2, rc)
        k2, t2 = np.maximum(half - mean, 0.0), 0.5 * np.arctan2(2 * rc, cc - rr); room = (nd.distance_transform_edt(~sk) * 5.0 > 20) & ~deep_in; lo, hi, area = 0.0, float(np.percentile(k2, 99.9)), (~dark & edge).sum() * 25e-6
        for _ in range(16):
            q2 = (lo + hi) / 2; more = remove_small_objects(Z.skeleton(Z.thin(k2, t2) & room, k2, q2) & room, 8, connectivity=2); lo, hi = (q2, hi) if Z.length(more & ~dark & edge) / 1000 / area > FAINT else (lo, q2)
        t = np.where(more, t2, t); joined = sk | more
    for p in list(trace_paths(sk, 2)) + (list(trace_paths(more, 2)) if FAINT else []):
        p = np.asarray(p, float); r, c = p[:, 0], p[:, 1]; i, j = np.round(r).astype(int), np.round(c).astype(int)
        dr, dc = np.cos(t[i, j]), -np.sin(t[i, j]); steps = np.linspace(-1.5, 1.5, 13)
        v = np.stack([nd.map_coordinates(g, [r + s * dr, c + s * dc], order=1, mode="nearest") for s in steps], 1); s = steps[np.argmax(v, 1)]
        r, c = r + s * dr, c + s * dc
        ends = []
        for e in (0, -1):  # an end at a knot goes on to its middle
            i, j = int(round(p[e, 0])), int(round(p[e, 1])); w = knots[max(i - 2, 0):i + 3, max(j - 2, 0):j + 3]; m = w[w > 0]
            ends.append(centres[int(np.bincount(m).argmax()) - 1] if len(m) else None)
        if ends[0] is not None: r, c = np.r_[ends[0][0], r], np.r_[ends[0][1], c]
        if ends[1] is not None: r, c = np.r_[r, ends[1][0]], np.r_[c, ends[1][1]]
        if len(r) > 4:
            a0, a1 = (r[0], c[0]), (r[-1], c[-1]); r, c = (nd.gaussian_filter1d(x, 2.0, mode="nearest") for x in (r, c)); r[0], c[0] = a0; r[-1], c[-1] = a1
        bright = nd.map_coordinates(g, [r, c], order=1, mode="nearest"); bright = nd.gaussian_filter1d(bright, 80 / 5.0 / 2.355 * 1.0, mode="nearest")
        keep = np.unique(np.r_[np.arange(0, len(r), 2), len(r) - 1]); out.append((r[keep], c[keep], bright[keep]))
    return out, a


def main():
    out, density, spread, median = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]); os.makedirs(out, exist_ok=True)
    for a in sys.argv[5:]:
        host, _, path = a.partition("="); nodes, segs, meta, grid = ix.load(f"/dev/shm/d/unseen7/OUT/networks/e{int(host):05d}_ffovea_p7")
        paths, im = lines(path, density); bright = np.concatenate([p[2] for p in paths]); order = np.argsort(np.argsort(bright)); lumen = median * np.exp(spread * ndtri((order + 0.5) / len(order)))
        role, bed = segs["role"].to_numpy(), segs["bed"].to_numpy(); small = np.isin(bed, (2, 3)) | np.isin(role, (4, 5, 6, 11)); own = segs[(bed == 3) & (role == 7)]; used = np.unique(own[["a", "b"]].to_numpy())
        depth = NearestNDInterpolator(nodes.loc[used, ["x", "y"]].to_numpy(), nodes.loc[used, "depth"].to_numpy())
        keep = segs[~small]; x, y, d, A, B, rad = [], [], [], [], [], []; n0, k = len(nodes), 0
        for r, c, b in paths:
            m = len(r); x += list(-1.5 + (c + 0.5) * 0.005); y += list(1.5 - (r + 0.5) * 0.005); l = lumen[k:k + m]; A += list(range(n0 + k, n0 + k + m - 1)); B += list(range(n0 + k + 1, n0 + k + m)); rad += list((l[1:] + l[:-1]) / 4000.0); k += m
        cx, cy = (float(v) for v in meta["field"]["centre"]); x, y = np.array(x) + cx, np.array(y) + cy; z = nd.gaussian_filter1d(depth(np.c_[x, y]), 3.0)
        more = pd.DataFrame({"x": x, "y": y, "depth": z, "pressure": np.nan, "tree_node": -1}, index=np.arange(n0, n0 + len(x))); more.index.name = nodes.index.name
        piece = {c: segs[c].iloc[0] for c in segs.columns}; new = pd.DataFrame({"a": A, "b": B, "radius": rad}); new["kind"], new["bed"], new["role"] = 3, 3, 7; new["flow"], new["speed"] = np.nan, np.nan; new["strand"] = np.arange(len(new)) + 10**12; new["pathway"], new["tree_segment"] = -1, -1
        new = new[segs.columns].astype(segs.dtypes.to_dict()); long = np.hypot(np.diff(x), np.diff(y)); sg = pd.concat([keep, new], ignore_index=True); ndn = pd.concat([nodes, more]).astype(nodes.dtypes.to_dict())
        pickle.dump((ndn, sg, meta, grid), open(f"{out}/tr_{host}.pkl", "wb")); mm = sum(np.hypot(np.diff(r), np.diff(c)).sum() * 0.005 for r, c, _ in paths)
        print(host, "from", os.path.basename(path)[:7], "paths", len(paths), "mm a mm2 of the picture %.1f" % (mm / 9.0), "lumens 5, 50, 95: %.1f %.1f %.1f" % tuple(np.percentile(lumen, (5, 50, 95))), "depth um %.0f to %.0f" % (1000 * z.min(), 1000 * z.max()), flush=True)


if __name__ == "__main__": main()

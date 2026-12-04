"""The judge's loop over 100 um pieces of wide vessels (measures.wide_vessel_measures, copied up to
profile_measures), with the mean place of every piece added. Used by a3_plateau_place.py (real pictures)
and by the rendering scripts, so that real and rendered pictures are read by the same lines."""
import sys
from pathlib import Path

import numpy as np

CODE = Path(__file__).resolve().parent.parent.parent / "measure_code"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))
import measures as ms  # noqa: E402


def pieces(img, um, valid):
    """(width at half height um, plateau over V, distance from the picture centre mm) of every 100 um piece."""
    wide = ms.wide_vessels(img, um, valid)
    if wide is None:
        return []
    img = img.astype(float)
    hess = ms.hessian(img, max(2.0, wide["radius_px"]))
    reach_px = 200.0 / um
    offsets = np.arange(-reach_px, reach_px + 1e-6, 0.25)
    t_um = offsets * um
    piece = max(6, int(round(100.0 / um)))
    h, w = img.shape
    border = max(4, int(round(40.0 / um)))
    out = []
    for path in ms.trace_paths(wide["skeleton"], least=piece):
        rows, cols = path[:, 0], path[:, 1]
        ok = (rows >= border) & (rows < h - border) & (cols >= border) & (cols < w - border) & valid[rows, cols]
        ok &= wide["inside_px"][rows, cols] > wide["radius_px"]
        ok[:3] = False
        ok[-3:] = False
        index = np.nonzero(ok)[0]
        if len(index) < piece:
            continue
        for run in np.split(index, np.nonzero(np.diff(index) > 1)[0] + 1):
            for start in range(0, len(run) - piece + 1, piece):
                part = run[start : start + piece]
                r, c = rows[part].astype(float), cols[part].astype(float)
                nr, nc = hess["across_r"][rows[part], cols[part]], hess["across_c"][rows[part], cols[part]]
                flip = np.sign(nr * nr[0] + nc * nc[0])
                profiles = ms.sample_profiles(img, r, c, nr * flip, nc * flip, offsets)
                aligned = []
                for p in profiles:
                    mid = len(p) // 2
                    level = 0.5 * (p[max(mid - 2, 0) : mid + 3].max() + np.percentile(p, 10))
                    left, right = ms.crossing(p, offsets, mid, -1, level), ms.crossing(p, offsets, mid, 1, level)
                    if np.isfinite(left) and np.isfinite(right):
                        aligned.append(np.interp(offsets + 0.5 * (left + right), offsets, p))
                if len(aligned) < piece - 2:
                    continue
                m = ms.profile_measures(np.mean(aligned, axis=0), t_um)
                if m and np.isfinite(m["fwhm_um"]) and m["fwhm_um"] >= wide["wide_um"] and np.isfinite(m["plateau"]):
                    place = np.hypot(r.mean() - (h - 1) / 2, c.mean() - (w - 1) / 2) * um / 1000.0
                    out.append((m["fwhm_um"], m["plateau"] / wide["V"], place))
    return out



def width_slope(items):
    """Slope of plateau over V per 10 um of width at half height, with a bootstrap standard error."""
    if len(items) < 30:
        return None
    w, q, _ = (np.array(v) for v in zip(*items))
    slope = np.polyfit(w, q, 1)[0]
    rng = np.random.default_rng(0)
    boot = [np.polyfit(w[i], q[i], 1)[0] for i in (rng.integers(0, len(w), len(w)) for _ in range(200))]
    return {"pieces": int(len(w)), "slope_per_10um": float(10 * slope), "se": float(10 * np.std(boot)), "median_width_um": float(np.median(w))}

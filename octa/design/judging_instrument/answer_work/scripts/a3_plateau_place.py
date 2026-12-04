"""A3: is the real fall of the plateau with the width of a vessel a fall with the place in the picture? (HA2)

The attacker's X11 found, with the judge's `wide_vessel_measures`, that the plateau of a wide vessel over V
falls with its width at half height in real exports (-0.015 to -0.030 V per 10 um). Wide vessels lie at the
rim of a field, where a real picture may be dimmer for other reasons. Here every piece of 100 um also gets
its distance from the centre of the picture, and the plateau is regressed on width and distance together.

The loop over pieces is the judge's (measures.wide_vessel_measures, copied up to profile_measures), with
the mean place of the piece added. Open sets by default; `angiovue_3mm` as an argument reads the ROSE-1 training folder (restricted: numbers
only, nothing is written but statistics of the set). Run with python -I -B (downloaded pictures).

    python -I -B a3_plateau_place.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CODE = HERE.parent.parent / "measure_code"
sys.path.insert(0, str(CODE))
import measures as ms  # noqa: E402
import realdata as rd  # noqa: E402

OUT = HERE.parent / "out" / "a3_plateau_place.json"
CLASSES = [(35, 50), (50, 65), (65, 80), (80, 100), (100, 140)]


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


def fit(x, y):
    """Least squares y = a + b . x with bootstrap standard errors of b."""
    X = np.column_stack([np.ones(len(y))] + list(x))
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    rng = np.random.default_rng(0)
    boot = []
    for _ in range(200):
        i = rng.integers(0, len(y), len(y))
        boot.append(np.linalg.lstsq(X[i], y[i], rcond=None)[0])
    return beta[1:], np.std(boot, axis=0)[1:]


result = {}
DEVICES = sys.argv[1:] or ["angiovue_6mm_hd", "plex_6mm", "plex_3mm", "triton_6mm", "triton_3mm"]
if sys.argv[1:]:
    OUT = OUT.with_name("a3_plateau_place_" + "_".join(sys.argv[1:]) + ".json")
for device in DEVICES:
    um = rd.UM[device]
    items, count = [], 0
    for item in rd.scans(device):
        if item.get("quality", "Good") != "Good":
            continue
        if device == "angiovue_3mm" and not item["key"].startswith("train_"):
            continue  # ROSE-1: the development part only (the test folder is a test part of the harness)
        img = rd.read_grey(item["slabs"]["superficial"])
        items += pieces(img, um, rd.valid_mask(device, img.shape))
        count += 1
    wdt, q, place = (np.array(v) for v in zip(*items))
    half = 0.5 * um * img.shape[0] / 1000.0
    e = {"pictures": count, "pieces": int(len(q)), "half_field_mm": half, "correlation_width_place": float(np.corrcoef(wdt, place)[0, 1])}
    b, se = fit([wdt / 10.0], q)
    e["slope_width_alone_per_10um"] = [float(b[0]), float(se[0])]
    b, se = fit([place], q)
    e["slope_place_alone_per_mm"] = [float(b[0]), float(se[0])]
    b, se = fit([wdt / 10.0, place], q)
    e["slope_width_given_place_per_10um"] = [float(b[0]), float(se[0])]
    e["slope_place_given_width_per_mm"] = [float(b[1]), float(se[1])]
    # the width slope inside rings of the picture
    rings = []
    edges = np.quantile(place, [0, 1 / 3, 2 / 3, 1])
    for lo, hi in zip(edges[:-1], edges[1:]):
        pick = (place >= lo) & (place <= hi)
        bb, ss = fit([wdt[pick] / 10.0], q[pick])
        rings.append({"place_mm": [float(lo), float(hi)], "pieces": int(pick.sum()), "median_width_um": float(np.median(wdt[pick])), "median_plateau": float(np.median(q[pick])), "slope_width_per_10um": [float(bb[0]), float(ss[0])]})
    e["rings"] = rings
    e["classes"] = [{"width_um": [lo, hi], "pieces": int(((wdt >= lo) & (wdt < hi)).sum()), "plateau_over_V_median": float(np.median(q[(wdt >= lo) & (wdt < hi)])) if ((wdt >= lo) & (wdt < hi)).sum() >= 8 else None, "median_place_mm": float(np.median(place[(wdt >= lo) & (wdt < hi)])) if ((wdt >= lo) & (wdt < hi)).sum() >= 8 else None} for lo, hi in CLASSES]
    result[device] = e
    print(f"{device}: {count} pictures, {len(q)} pieces; width and place correlate {e['correlation_width_place']:+.2f}")
    print(f"   plateau over V per 10 um of width: alone {e['slope_width_alone_per_10um'][0]:+.4f} +- {e['slope_width_alone_per_10um'][1]:.4f}; with the place held {e['slope_width_given_place_per_10um'][0]:+.4f} +- {e['slope_width_given_place_per_10um'][1]:.4f}")
    print(f"   plateau over V per mm from the centre: alone {e['slope_place_alone_per_mm'][0]:+.4f} +- {e['slope_place_alone_per_mm'][1]:.4f}; with the width held {e['slope_place_given_width_per_mm'][0]:+.4f} +- {e['slope_place_given_width_per_mm'][1]:.4f}")
    for ring in rings:
        print(f"   ring {ring['place_mm'][0]:.2f} to {ring['place_mm'][1]:.2f} mm: {ring['pieces']} pieces, median width {ring['median_width_um']:.0f} um, median plateau {ring['median_plateau']:.3f}, width slope {ring['slope_width_per_10um'][0]:+.4f} +- {ring['slope_width_per_10um'][1]:.4f}")
    print("   classes: " + "; ".join(f"{c['width_um'][0]}-{c['width_um'][1]}: {c['plateau_over_V_median']:.3f} at {c['median_place_mm']:.2f} mm (n {c['pieces']})" for c in e["classes"] if c["plateau_over_V_median"] is not None), flush=True)
OUT.write_text(json.dumps(result, indent=1) + "\n")

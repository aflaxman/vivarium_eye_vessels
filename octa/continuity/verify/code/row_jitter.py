"""Is what a smooth registration leaves between two real acquisitions a jitter of single B-scans (rows or columns
displaced as wholes)? For bands of 4 rows the shift along the row between A and the registered, locally refined B
(1-D normalised cross-correlation of the band, parabola at the peak); the same for bands of 4 columns along the
column. A device that scans row by row and jitters shows a scatter of the row shifts above that of the column
shifts and above what the same estimate scatters on two acquisitions that need no registration.

    python row_jitter.py -> out/row_jitter.json
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(OCTA / "design" / "judging_instrument" / "measure_code")); sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import reg, pairs_v
import pictures as pc

def band_shifts(a, b, axis, band=4, reach=4):
    """Shift along `axis`=1 (within rows) of bands of rows; axis=0: transpose first."""
    if axis == 0:
        a, b = a.T, b.T
    sa, sb = ndi.gaussian_filter(a, 1.0), ndi.gaussian_filter(b, 1.0)
    out = []
    for r0 in range(24, a.shape[0] - 24 - band + 1, band):
        x, y = sa[r0:r0 + band, 24:-24], sb[r0:r0 + band, 24:-24]
        best = []
        for d in range(-reach, reach + 1):
            yy = sb[r0:r0 + band, 24 + d: a.shape[1] - 24 + d]
            xc, yc = x - x.mean(), yy - yy.mean()
            best.append((xc * yc).sum() / np.sqrt((xc**2).sum() * (yc**2).sum()))
        best = np.array(best); i = int(np.argmax(best))
        sub = 0.0
        if 0 < i < 2 * reach:
            den = best[i - 1] - 2 * best[i] + best[i + 1]
            sub = 0.0 if den >= 0 else float(np.clip(0.5 * (best[i - 1] - best[i + 1]) / den, -0.5, 0.5))
        out.append((i - reach + sub, best[i]))
    s = np.array(out)
    d = s[:, 0] - ndi.median_filter(s[:, 0], size=9, mode="nearest")  # what is left after a slow trend
    return {"sd_of_band_shifts_px": float(1.4826 * np.median(np.abs(d - np.median(d)))), "p95_abs_px": float(np.percentile(np.abs(d), 95)), "share_over_1px": float(np.mean(np.abs(d) > 1.0)), "median_peak": float(np.median(s[:, 1]))}

rows = []
eyes = pc.cardiff_eyes(); names = sorted(eyes)
pairs = [(f"Cardiff pair {n + 1}", pairs_v.read(eyes[e][0]), pairs_v.read(eyes[e][1])) for n, e in enumerate((names[0], names[len(names) // 3], names[2 * len(names) // 3]))]
R = OCTA / "continuity" / "model" / "work" / "renders" / "triton_3mm"
for variant in ("A0", "VLB"):
    pairs.append((f"rendered {variant}, nothing displaced", np.asarray(Image.open(R / variant / "lobules_6001_3__s1__superficial.png"), float), np.asarray(Image.open(R / variant / "lobules_6001_3__s2__superficial.png"), float)))
for name, a, b in pairs:
    got = reg.register(a, b)
    lr, lc = reg.local_refine(a, b, got["dr"], got["dc"])
    bb = reg.warp(b, lr, lc); bb = np.nan_to_num(bb, nan=float(np.nanmedian(bb)))
    row = {"pair": name, "along rows (bands of 4 rows)": band_shifts(a, bb, 1), "along columns (bands of 4 columns)": band_shifts(a, bb, 0)}
    rows.append(row); print(json.dumps(row, default=float))
(HERE.parent / "out" / "row_jitter.json").write_text(json.dumps(rows, indent=1))

"""Is the tail of a narrow vessel weak, or spread sideways? For wide vessels that cross the B-scans (so that the fast
axis runs across them): the tail on the bright outer band as a share of the lumen's excess, by the distance from the
ridge along the fast axis; its width at half height; and its integral across the vessel over the calibre (a tail that
is a copy of weight w, however blurred, has integral = w x calibre).
Planted: a top-hat of 7 A-lines and weight 0.6, blurred by a Gaussian of 6 A-lines FWHM, returns 0.6 (its axis value falls to 0.50).
    python -I vq6.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
res = {}
# planted
x = np.arange(-40, 41); hat = (np.abs(x) <= 3).astype(float) * 0.6          # 7 A-lines wide
blur = ndi.gaussian_filter1d(hat, 6 / 2.3548)
res["planted"] = {"weight": 0.6, "returned": round(float(blur.sum() / 7.0), 3), "axis_value_after_blur": round(float(blur[40]), 3)}
print("planted (a top-hat of 7 A-lines and weight 0.6 blurred by 6 A-lines FWHM):", res["planted"])
assert abs(res["planted"]["returned"] - 0.6) < 0.01
sel = np.load(out + "/sel.npz")
T, cw, cridge, ccal, r_um, foot = sel["T"], sel["col_wide"], sel["col_ridge"], sel["col_calibre"], sel["r_um"], sel["foot"]
NP, NX = T.shape
far = ndi.distance_transform_edt(~(cw | foot), sampling=(v.UM_Y, v.UM_X))
base = float(T[(far > 40) & (r_um > 320)].mean()); lum = 0.2012
def run_len(mask_line, i):
    a = i
    while a > 0 and mask_line[a - 1]: a -= 1
    b = i
    while b < len(mask_line) - 1 and mask_line[b + 1]: b += 1
    return b - a + 1
D = np.arange(-12, 13)
rows = {}
for lo, hi in ((15, 25), (25, 35), (35, 45), (45, 60)):
    prof, widths, n = [], [], 0
    for y, xx in zip(*np.nonzero(cridge & (ccal >= lo) & (ccal < hi))):
        lx, ly = run_len(cw[y], xx), run_len(cw[:, xx], y)
        if ly * v.UM_Y < 3.0 * lx * v.UM_X or xx < 14 or xx > NX - 15:
            continue                                            # keep vessels that run across the B-scans
        prof.append(T[y, xx + D]); widths.append(lx * v.UM_X); n += 1
    if n < 15:
        continue
    p = (np.mean(prof, axis=0) - base) / (lum - base)
    cal = float(np.median(ccal[cridge & (ccal >= lo) & (ccal < hi)]))
    half = 0.5 * p.max(); above = np.nonzero(p >= half)[0]
    # linear interpolation of the two half-height crossings
    def cross(i0, i1):
        return D[i0] + (half - p[i0]) / (p[i1] - p[i0]) * (D[i1] - D[i0])
    left = cross(above[0] - 1, above[0]) if above[0] > 0 else D[0]
    right = cross(above[-1] + 1, above[-1]) if above[-1] < len(D) - 1 else D[-1]
    integral = float(np.clip(p, 0, None)[np.abs(D) <= 10].sum() * v.UM_X)
    wings = float(p[np.abs(D) >= 11].mean())
    rows[f"{lo}-{hi}um"] = {"ridge_pixels_crossing_the_B_scans": n, "median_calibre_um": round(cal, 1), "mask_width_um": round(float(np.mean(widths)), 1), "share_on_ridge": round(float(p[12]), 3),
                            "share_by_A_line_-6_to_6": [round(float(q), 2) for q in p[6:19]], "tail_width_at_half_height_um": round(float((right - left) * v.UM_X), 1),
                            "integral_um": round(integral, 1), "integral_over_calibre": round(integral / cal, 2), "share_at_11_to_12_A_lines": round(wings, 3)}
    print(f"bin {lo}-{hi} um:", rows[f"{lo}-{hi}um"])
res["by_calibre"] = rows; res["baseline"] = round(base, 4)
json.dump(res, open(out_json, "w"), indent=1)

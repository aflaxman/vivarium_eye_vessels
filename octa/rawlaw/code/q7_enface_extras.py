"""Extras from the single-pair en face pictures of q5: (A) the plateau over wide vessels by calibre and the level
of capillary pixels against it; (B) the correlation of the grain along the fast axis and along the slow axis (the
change between two independent pairs, so that the vessel itself drops out); (C) the grain of wide vessels.
    python -I q7_enface_extras.py Q5_ENFACE.npz VESSELS.npz OUT.json
"""
import sys, json
import numpy as np
from scipy.ndimage import binary_erosion

en = np.load(sys.argv[1]); vs = np.load(sys.argv[2]); out = sys.argv[3]
wide, ridge, calibre, dist_out, r_um, En = vs["wide"], vs["ridge"], vs["calibre"], vs["dist_out"], vs["r_um"], vs["en_neighbour"]
region = (dist_out >= 25) & (r_um > 260); region[[0, -1]] = False
cap = region & (En >= np.percentile(En[region], 80)); btw = region & (En <= np.percentile(En[region], 20))
res = {}
print("A. level of the largest-value projection of one pair over the inner slab, by calibre (wide mask, eroded by one A-line)")
core = binary_erosion(wide, structure=np.ones((1, 3), bool))
for key, lab in (("d4_max", "4 bands, largest"), ("d4_mean", "4 bands, mean"), ("d1_max", "full spectrum, largest")):
    a = (en[f"{key}_0"] + en[f"{key}_2"]) / 2; row = {}
    floor = float(a[btw].mean())
    for lo, hi in ((15, 25), (25, 35), (35, 45), (45, 60)):
        m = core & (calibre >= lo) & (calibre < hi)
        row[f"{lo}-{hi}um"] = [int(m.sum()), round(float(a[m].mean()), 4)]
    row["capillary pixels"] = round(float(a[cap].mean()), 4); row["between capillaries"] = round(floor, 4)
    plateau = np.mean([row[k][1] for k in ("35-45um", "45-60um")])
    row["capillary_over_plateau_above_the_floor"] = round((row["capillary pixels"] - floor) / (plateau - floor), 3)
    res["A " + lab] = row; print(f"  {lab}: {row}")
print("B. correlation of the change between pairs (0,1) and (2,3) at neighbouring pixels: along the fast axis at 1, 2, 3 A-lines (5.35, 10.7, 16 um), along the slow axis at 1 place (11.4 um)")
for key, lab in (("d4_max", "4 bands, largest"), ("d4_mean", "4 bands, mean"), ("d1_max", "full spectrum, largest")):
    dlt = en[f"{key}_0"] - en[f"{key}_2"]; row = {}
    for cn, m in (("wide vessel", core & (calibre >= 30)), ("capillary pixels", cap), ("between capillaries", btw)):
        v = (dlt[m] ** 2).mean()
        fx = [round(float((dlt[:, :-k] * dlt[:, k:])[m[:, :-k] & m[:, k:]].mean() / v), 3) for k in (1, 2, 3)]
        fy = round(float((dlt[:-1] * dlt[1:])[m[:-1] & m[1:]].mean() / v), 3)
        row[cn] = {"fast_axis_lags_1_2_3": fx, "slow_axis_lag_1": fy}
    res["B " + lab] = row; print(f"  {lab}: {row}")
print("C. grain of wide vessels (calibre >= 30 um, eroded mask): CV over pixels of one pair; of the mean of the two independent pairs")
for key, lab in (("d4_max", "4 bands, largest"), ("d4_mean", "4 bands, mean"), ("d1_max", "full spectrum, largest")):
    m = core & (calibre >= 30)
    a, b = en[f"{key}_0"][m], en[f"{key}_2"][m]
    res["C " + lab] = {"one_pair": round(float(a.std() / a.mean()), 3), "mean_of_two_independent_pairs": round(float(((a + b) / 2).std() / ((a + b) / 2).mean()), 3), "between_pairs_only": round(float(np.sqrt(0.5 * ((a - b) ** 2).mean()) / a.mean()), 3)}
    print(f"  {lab}: {res['C ' + lab]}")
json.dump(res, open(out, "w"), indent=1)

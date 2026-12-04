"""Two short checks.
(1) Is the tail the lumen's fluctuation seen again? Change from pair (0,1) to pair (2,3) of the mean over the lumen
    (rows 3 to 14 under the top) against the same change 20 to 40, 45 to 85 and (outer band) rows under it.
    Planted: a copy gives 1, an independent series 0.
(2) The bright outer band in the avascular core and under the capillary bed, at the SAME signal: four-band
    decorrelation of the pair (0,1) by the signal of repeats 2 and 3 (independent of that pair), lifted lines left out.
    python -I vq4.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
import vlib as v
out, out_json = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(3)
res = {}
a = rng.standard_normal(5000); b = rng.standard_normal(5000)
res["planted"] = {"copy": round(float(np.corrcoef(a, a + 0.0)[0, 1]), 3), "independent": round(float(np.corrcoef(a, b)[0, 1]), 3), "half_copied": round(float(np.corrcoef(a, 0.5 * a + np.sqrt(0.75) * b)[0, 1]), 3)}
print("planted correlations (1, 0, 0.5):", res["planted"])
idx = np.load(out + "/ascans_index.npz"); sel = np.load(out + "/sel.npz"); A = np.load(out + "/ascans_wc.npy", mmap_mode="r")
ys, xs, kind = idx["y"], idx["x"], idx["kind"]
c1 = np.ascontiguousarray(A[:, 1])
foot = sel["foot"][ys, xs]; top = sel["top_n"][ys, xs].astype(int); ln = sel["len_n"][ys, xs].astype(int); zez = sel["zez"][ys, xs].astype(int)
ccal = sel["col_calibre"][ys, xs]
wn = np.nonzero((kind == 1) & foot & (top >= 0) & (ln >= 10) & (zez + 24 < v.NZ) & (ccal >= 35))[0]
res["tail_own_grain"] = {"a_scans": int(len(wn))}
for lay in ("full", "g4"):
    w = None if lay == "full" else v.band_windows(lay)
    am = v.band_amps(c1[wn], w)
    d01, d23 = v.decor(am[:, :, 0], am[:, :, 1]), v.decor(am[:, :, 2], am[:, :, 3])
    dd = d01 - d23
    r = np.arange(len(wn))
    seg = lambda lo, hi: np.mean([dd[r, top[wn] + o] for o in range(lo, hi)], axis=0)
    lum = seg(3, 15)
    ob = np.mean([dd[r, zez[wn] + o] for o in range(0, 22)], axis=0)
    e = {"lumen_upper_with_lower_half": round(float(np.corrcoef(seg(3, 9), seg(9, 15))[0, 1]), 3), "lumen_with_30_to_45_rows_under_the_top": round(float(np.corrcoef(lum, seg(30, 45))[0, 1]), 3),
         "lumen_with_45_to_85_rows_under_the_top": round(float(np.corrcoef(lum, seg(45, 85))[0, 1]), 3), "lumen_with_the_outer_band": round(float(np.corrcoef(lum, ob)[0, 1]), 3), "se": round(1 / np.sqrt(len(wn)), 3)}
    res["tail_own_grain"][lay] = e
    print(f"tail against lumen, {lay} ({len(wn)} A-scans of vessels of 35 um and more):", e)

lin = lambda code: 10 ** ((code.astype(np.float32) / 4 - 5) / 10)
dec = lambda code: (code.astype(np.float32) / 255) ** 2
S23 = lin(np.load(out + "/S23.npy")); Da = dec(np.load(out + "/D4a.npy"))
NP, NX, NZ = Da.shape
ilm, zezm, r_um, footm, cw, lift = sel["ilm"].astype(int), sel["zez"].astype(int), sel["r_um"], sel["foot"], sel["col_wide"], sel["lift"]
far = ndi.distance_transform_edt(~(cw | footm), sampling=(v.UM_Y, v.UM_X))
okline = (lift[0] < np.median(lift[0]) + 0.01)[:, None]
zz = np.arange(NZ)[None, None, :]
band = (zz >= zezm[..., None]) & (zz < zezm[..., None] + 22)
Ss = ndi.uniform_filter(S23, (1, 3, 3), mode="nearest")
core = ((r_um <= 150) & ~footm & ~cw & okline)[..., None] & band
bed = ((far > 40) & (r_um > 320) & okline)[..., None] & band
res["outer_band_by_signal"] = {}
print("outer band, four bands, pair (0,1), by the signal of repeats 2 and 3 (dB): core / under the bed / difference as a share of full flow (0.2146)")
for lo in (13.5, 16.5, 19.5, 22.5, 25.5, 28.5):
    sb = (Ss >= 10 ** ((lo - 1.5) / 10)) & (Ss < 10 ** ((lo + 1.5) / 10))
    c_, b_ = Da[core & sb], Da[bed & sb]
    if c_.size < 300 or b_.size < 300:
        continue
    e = {"core": round(float(c_.mean()), 4), "core_voxels": int(c_.size), "under_the_bed": round(float(b_.mean()), 4), "bed_voxels": int(b_.size), "difference_over_full_flow": round(float((b_.mean() - c_.mean()) / v.FULL_FLOW), 3)}
    res["outer_band_by_signal"][f"{lo}dB"] = e
    print(f"   {lo} dB: {e}")
json.dump(res, open(out_json, "w"), indent=1)

"""Two checks from the compact volumes of pass 1 (four-band decorrelation of the pairs (0,1) and (2,3), structure of
repeats 2 and 3).
  I  the tail of wide vessels on the bright outer band by calibre: with the colleague's calibre and ridge, and with a
     mask and a width of my own from the inner slab (other voxels than the outer band)
  K  the capillary class: how its look (pair (0,1)) depends on the threshold by which the neighbouring places and the
     other pair (2,3) choose it
    python -I vq3.py OUTDIR OUT.json
"""
import json, sys
import numpy as np
from scipy import ndimage as ndi
import vlib as v

out, out_json = sys.argv[1], sys.argv[2]
lin = lambda code: 10 ** ((code.astype(np.float32) / 4 - 5) / 10)
dec = lambda code: (code.astype(np.float32) / 255) ** 2
S23 = lin(np.load(out + "/S23.npy")); Da, Db = dec(np.load(out + "/D4a.npy")), dec(np.load(out + "/D4b.npy"))
sel = np.load(out + "/sel.npz"); en = np.load(out + "/enface.npz")
NP, NX, NZ = Da.shape
ilm, zez, r_um, foot, T = sel["ilm"].astype(int), sel["zez"].astype(int), sel["r_um"], sel["foot"], sel["T"]
cw, ccal, cridge = sel["col_wide"], sel["col_calibre"], sel["col_ridge"]
top_n, len_n = sel["top_n"].astype(int), sel["len_n"].astype(int)
res = {}
zz = np.arange(NZ)[None, None, :]

# the wide lumen from the same coded volume (reference for K and for the tail's share)
wy, wx = np.nonzero(foot & (top_n >= 0) & (len_n >= 10) & (top_n + 10 < NZ))
lum = np.concatenate([Da[wy, wx, top_n[wy, wx] + o] for o in range(3, 9)])
lum_mean, lum_cv = float(lum.mean()), float(lum.std() / lum.mean())
print(f"wide lumen from the coded volume: mean {lum_mean:.4f}, CV {lum_cv:.3f} ({lum.size} voxels)")

print("== I. the tail on the bright outer band (four bands, mean of the pairs (0,1) and (2,3), lines lifted by bulk motion put back)")
far_c = ndi.distance_transform_edt(~(cw | foot), sampling=(v.UM_Y, v.UM_X))
base_bed = float(T[(far_c > 40) & (r_um > 320)].mean()); base_core = float(T[(r_um <= 150) & ~foot & ~cw].mean())
print(f"   outer band away from wide vessels (40 um and more, under the bed): {base_bed:.4f}; in the avascular core: {base_core:.4f}")
BINS = ((15, 25), (25, 35), (35, 45), (45, 60))
res["I"] = {"baseline_under_the_bed": round(base_bed, 4), "baseline_core": round(base_core, 4), "lumen": round(lum_mean, 4), "colleague_calibre": {}, "my_mask_and_width": {}}
share = lambda t: round(float((t - base_bed) / (lum_mean - base_bed)), 3)
for lo, hi in BINS:
    r_ = cridge & (ccal >= lo) & (ccal < hi); m_ = cw & (ccal >= lo) & (ccal < hi)
    e = {"ridge_pixels": int(r_.sum()), "tail_on_ridge": round(float(T[r_].mean()), 4), "share_on_ridge": share(T[r_].mean()), "share_whole_mask": share(T[m_].mean()),
         "share_on_ridge_only_inside_my_tail_footprint": share(T[r_ & foot].mean()), "ridge_pixels_inside_my_footprint": round(float((r_ & foot).sum() / max(r_.sum(), 1)), 2)}
    # standard error from places (ridge pixels of one vessel are not independent): spread over 6 blocks of places
    blocks = [T[r_ & (np.arange(NP)[:, None] % 6 == b)].mean() for b in range(6) if (r_ & (np.arange(NP)[:, None] % 6 == b)).sum() > 3]
    e["share_on_ridge_se"] = round(float(np.std([(b - base_bed) / (lum_mean - base_bed) for b in blocks]) / np.sqrt(max(len(blocks), 1))), 3)
    res["I"]["colleague_calibre"][f"{lo}-{hi}um"] = e
    print(f"   colleague's bin {lo}-{hi} um: {e}")
# my own mask and width from the inner slab (mean four-band decorrelation; other voxels than the outer band)
E = en["mean_d4"].astype(np.float64)
E = E - np.median(E, axis=1, keepdims=True) + np.median(E)
sm = ndi.gaussian_filter(E, (0.4, 0.8), mode="nearest")
B, V = np.median(sm), np.percentile(sm, 98.5)
mask = sm > B + 0.5 * (V - B)
lab, n = ndi.label(mask, structure=np.ones((3, 3)))
keep = np.isin(lab, 1 + np.nonzero(ndi.sum(mask, lab, range(1, n + 1)) >= 60)[0])
edt = ndi.distance_transform_edt(keep, sampling=(v.UM_Y, v.UM_X))
ridge = keep & (edt >= ndi.maximum_filter(edt, size=(3, 5)) - 1e-9) & (edt >= 6.0)
cal = np.sqrt(np.maximum((2 * edt) ** 2 - 12.0 ** 2, 0))
print(f"   my inner-slab mask: {int(keep.sum())} A-scans, ridge {int(ridge.sum())}; of my ridge pixels in the colleague's wide mask: {(ridge & cw).sum() / max(ridge.sum(), 1):.2f}")
for lo, hi in BINS:
    r_ = ridge & (cal >= lo) & (cal < hi)
    if r_.sum() < 10:
        continue
    e = {"ridge_pixels": int(r_.sum()), "median_width_um": round(float(np.median(cal[r_])), 1), "share_on_ridge": share(T[r_].mean())}
    res["I"]["my_mask_and_width"][f"{lo}-{hi}um"] = e
    print(f"   my bin {lo}-{hi} um: {e}")
# does the trend come from where the ridge is put? the tail one and two A-lines beside the ridge, by the colleague's bins
res["I"]["beside_the_ridge"] = {}
for lo, hi in BINS:
    r_ = cridge & (ccal >= lo) & (ccal < hi)
    yy, xx = np.nonzero(r_)
    prof = [share(T[yy, np.clip(xx + d, 0, NX - 1)].mean()) for d in (-3, -2, -1, 0, 1, 2, 3)]
    res["I"]["beside_the_ridge"][f"{lo}-{hi}um"] = prof
    print(f"   colleague's bin {lo}-{hi} um, share at A-lines -3..+3 from the ridge: {prof}")

print("== K. capillary voxels: the look of the pair (0,1) by the threshold of the choice (neighbouring places and the other pair, each smoothed 3 A-lines x 3 rows)")
def nb_mean(a):
    o_ = a.copy(); o_[1:-1] = 0.5 * (a[:-2] + a[2:]); o_[0] = a[1]; o_[-1] = a[-2]
    return o_
Fn = ndi.uniform_filter(nb_mean(0.5 * (Da + Db)), (1, 3, 3), mode="nearest")
Fb = ndi.uniform_filter(Db, (1, 3, 3), mode="nearest")
Ss = ndi.uniform_filter(S23, (1, 3, 3), mode="nearest")
slab = (zz > ilm[..., None] + 3) & (zz < (ilm + 0.6 * (zez - ilm))[..., None]) & (Ss >= 10.0)
bed = ((far_c > 40) & (r_um > 320))[..., None] & slab
core = ((r_um <= 150) & ~foot & ~cw)[..., None] & slab
res["K"] = {}
for thr in (0.0, 0.08, 0.12, 0.16, 0.20, 0.24, 0.28):
    c_ = bed & (Fn >= thr) & (Fb >= thr); k_ = core & (Fn >= thr) & (Fb >= thr)
    x = Da[c_]
    e = {"voxels": int(x.size), "share_of_bed_voxels": round(float(c_.sum() / bed.sum()), 4), "share_of_core_voxels_that_pass": round(float(k_.sum() / core.sum()), 4), "mean": round(float(x.mean()), 4), "mean_over_wide_lumen": round(float(x.mean() / lum_mean), 3),
         "cv": round(float(x.std() / x.mean()), 3), "under_quarter": round(float((x < 0.25 * x.mean()).mean()), 3)}
    res["K"][f"{thr:.2f}"] = e
    print(f"   threshold {thr:.2f}: {e}")
json.dump(res, open(out_json, "w"), indent=1)

"""Choice of the classes from the compact volumes of pass 1 (my own rules; nothing of the look that is later described).

Wide vessels: the footprint is taken from the TAIL, the four-band decorrelation on the bright outer band (ellipsoid
zone to pigment epithelium), 150 um and more under the lumen: other voxels than the lumen's. The top of the lumen in
an A-scan of the footprint is found twice, from independent data each time:
  top_n : from the two neighbouring places alone (both pairs), smoothed over 3 A-lines x 3 rows
  top_b : from the other pair (2,3) of the same place alone, smoothed over 3 A-lines x 5 rows
a row is a candidate where that decorrelation is >= 0.15 and that structure >= 13 dB; the top is the first of four
candidate rows in a row between the inner limiting membrane and 25 rows above the outer band.
Static tissue: the avascular core by anatomy (150 um about the thinnest point, no footprint).
Bed: A-scans 40 um or more from a footprint and 320 um or more from the centre (a sample).
    python -I vsel.py OUTDIR COLLEAGUE_VESSELS.npz
"""
import sys
import numpy as np
from scipy import ndimage as ndi
import vlib as v

out, colleague = sys.argv[1], sys.argv[2]
lin = lambda code: 10 ** ((code.astype(np.float32) / 4 - 5) / 10)
dec = lambda code: (code.astype(np.float32) / 255) ** 2
S01, S23 = lin(np.load(out + "/S01.npy")), lin(np.load(out + "/S23.npy"))
Da, Db = dec(np.load(out + "/D4a.npy")), dec(np.load(out + "/D4b.npy"))
NP, NX, NZ = S01.shape
rec = np.load(out + "/pass1_record.npz")

# ---- repeats, spectrum (Q0 checks)
bc = rec["bcorr"]
print("amplitude correlation of neighbouring B-scans: across places %.3f (median); within a place %.3f, %.3f, %.3f" % (np.median(bc[1:, 0]), *np.median(bc[:, 1:], axis=0)))
sp = rec["spec"]; q = np.fft.fftfreq(NZ) * NZ; o = np.argsort(q); qs, ps = q[o], sp[o] / sp.max()
cen = float((qs * ps).sum() / ps.sum()); half = qs[ps >= 0.5]; quarter = qs[ps >= 0.25]
print(f"spectrum along depth: centroid {cen:.1f} bins, width at half power {half.max() - half.min() + 1:.0f} bins, at a quarter {quarter.max() - quarter.min() + 1:.0f} bins (amplitude FWHM); share of the transform filled {(half.max() - half.min() + 1) / NZ:.2f}")
dz = rec["dz"]; step = np.abs(np.diff(dz, axis=1))
print(f"axial step between neighbouring repeats, samples: median {np.median(step):.2f}, 90th percentile {np.percentile(step, 90):.2f}, largest {step.max():.2f}")

# ---- surfaces
S = 0.5 * (S01 + S23)
Sm = ndi.uniform_filter(S, (3, 5, 3), mode="nearest")
SdB = 10 * np.log10(np.maximum(Sm, 1e-3))
def first_run(cond, n, start):
    """First index along the last axis from which cond holds n times in a row (searched from `start` per A-scan)."""
    run = ndi.uniform_filter1d(cond.astype(np.float32), n, axis=-1, origin=-(n // 2), mode="constant") > 1 - 1e-4
    zz = np.arange(cond.shape[-1])
    run &= zz[None, None, :] >= start[..., None]
    idx = np.argmax(run, axis=-1)
    return np.where(run.any(axis=-1), idx, -1)
ilm = first_run(SdB >= 7.0, 4, np.full((NP, NX), 26))
ilm = ndi.median_filter(ilm, (3, 7))
zez = first_run(SdB >= 18.0, 4, ilm + 45)
zez = ndi.median_filter(zez, (3, 9))
big = ndi.median_filter(zez, (15, 41))
bad = np.abs(zez - big) > 15                       # a bright vessel or fibre layer taken for the outer band
print(f"outer band replaced by its wide median in {bad.mean():.4f} of the A-scans")
zez = np.where(bad, big, zez)
thick = (zez - ilm).astype(np.float32)
thm = ndi.gaussian_filter(ndi.median_filter(thick, 9), 3)
interior = np.zeros_like(thm, bool); interior[15:225, 30:418] = True
low = interior & (thm <= thm[interior].min() + 6)
cy, cx = [int(round(c)) for c in ndi.center_of_mass(low)]
yy, xx = np.mgrid[:NP, :NX]
r_um = np.hypot((yy - cy) * v.UM_Y, (xx - cx) * v.UM_X)
print(f"surfaces: inner limiting membrane rows {np.percentile(ilm, [1, 50, 99])}, top of the outer band rows {np.percentile(zez, [1, 50, 99])}; thinnest point at place {cy}, A-line {cx}: {thick[cy, cx] * v.UM_Z:.0f} um; median thickness {np.median(thick) * v.UM_Z:.0f} um")

# ---- the tail map on the bright outer band
zz = np.arange(NZ)[None, None, :]
band = (zz >= zez[..., None]) & (zz < zez[..., None] + 22) & (SdB >= 18.0)
nb = np.maximum(band.sum(axis=-1), 1)
Ta, Tb = (Da * band).sum(axis=-1) / nb, (Db * band).sum(axis=-1) / nb
lift = np.stack([np.median(Ta, axis=1), np.median(Tb, axis=1)])
g = float(np.median(lift))
print(f"tail map: outer band level per pair and place: median {g:.4f}; places lifted by more than 0.02 in one of the two pairs: {int((lift > g + 0.02).any(axis=0).sum())} of {NP}")
T = 0.5 * ((Ta - lift[0][:, None]) + (Tb - lift[1][:, None])) + g
Tm = ndi.gaussian_filter(T, (0.5, 1.0), mode="nearest")
thr = 0.105
mask = Tm >= thr
lab, n = ndi.label(mask, structure=np.ones((3, 3)))
size = ndi.sum(mask, lab, range(1, n + 1))
foot = np.isin(lab, 1 + np.nonzero(size >= 25)[0])
edt = ndi.distance_transform_edt(foot, sampling=(v.UM_Y, v.UM_X))
my_width = 2 * ndi.maximum_filter(edt, size=(5, 9)) * foot
dist_out = ndi.distance_transform_edt(~foot, sampling=(v.UM_Y, v.UM_X))
col = np.load(colleague)
cw, ccal, cridge = col["wide"], col["calibre"], col["ridge"]
print(f"footprint from the tail: {int(foot.sum())} A-scans ({foot.mean():.3f} of the field), background {np.median(Tm):.3f}, threshold {thr}; the colleague's wide mask: {int(cw.sum())}; in both: {int((foot & cw).sum())}; "
      f"of the colleague's ridge pixels inside my footprint: {(foot & cridge).sum() / max(cridge.sum(), 1):.2f}")

# ---- tops of the lumen, from independent data
inner = (zz > ilm[..., None]) & (zz < zez[..., None] - 25)
def nb_mean(a):
    o_ = a.copy(); o_[1:-1] = 0.5 * (a[:-2] + a[2:]); o_[0] = a[1]; o_[-1] = a[-2]
    return o_
Fn = ndi.uniform_filter(nb_mean(0.5 * (Da + Db)), (1, 3, 3), mode="nearest")
Sn = ndi.uniform_filter(nb_mean(S), (1, 3, 3), mode="nearest")
cand_n = (Fn >= 0.15) & (Sn >= 20.0) & inner
Fb = ndi.uniform_filter(Db, (1, 3, 5), mode="nearest")
Sb = ndi.uniform_filter(S23, (1, 3, 5), mode="nearest")
cand_b = (Fb >= 0.15) & (Sb >= 20.0) & inner
def tops(cand):
    top = first_run(cand, 4, ilm + 1)
    # length of the candidate run from the top
    c = cand.astype(np.int16)
    length = np.zeros(top.shape, np.int32)
    for yv, xv in zip(*np.nonzero(top >= 0)):
        t = top[yv, xv]; col_ = c[yv, xv, t:]
        stop = np.argmin(col_) if (col_ == 0).any() else len(col_)
        length[yv, xv] = stop
    return top, length
top_n, len_n = tops(cand_n & foot[..., None])
top_b, len_b = tops(cand_b & foot[..., None])
ok_n, ok_b = (top_n >= 0) & foot, (top_b >= 0) & foot
print(f"A-scans of the footprint with a lumen top: from the neighbouring places {int(ok_n.sum())}, from the other pair {int(ok_b.sum())}, both {int((ok_n & ok_b).sum())}; "
      f"difference of the two tops where both exist: median {np.median((top_b - top_n)[ok_n & ok_b]):.1f} rows, median absolute {np.median(np.abs(top_b - top_n)[ok_n & ok_b]):.1f}")
print("length of the candidate run from the top (rows; it runs on into the tail where the tissue under the vessel is bright enough), percentiles 10, 50, 90:", np.percentile(len_n[ok_n], [10, 50, 90]))
# false tops: the same rule in the avascular core (no footprint needed there), share of A-scans with a top
core = (r_um <= 150.0) & ~foot & (dist_out > 30)
tc, _ = tops(cand_n & core[..., None])
print(f"control: the same rule in the avascular core gives a top in {int((tc >= 0).sum())} of {int(core.sum())} A-scans")

# ---- A-scans to extract
rng = np.random.default_rng(5)
wide = ndi.binary_dilation(foot, structure=np.ones((1, 3)))
bed_all = np.nonzero((dist_out > 40) & (r_um > 320) & (ilm > 0) & (zez > 0))
pick = rng.choice(len(bed_all[0]), 3000, replace=False)
bed = np.zeros_like(foot); bed[bed_all[0][pick], bed_all[1][pick]] = True
kind = np.zeros((NP, NX), np.uint8); kind[bed] = 3; kind[core] = 2; kind[wide] = 1
print(f"to extract: wide (footprint and one A-line beside) {int((kind == 1).sum())}, core {int((kind == 2).sum())}, bed {int((kind == 3).sum())}")
np.savez(out + "/sel.npz", ilm=ilm.astype(np.int16), zez=zez.astype(np.int16), centre=np.array([cy, cx]), r_um=r_um.astype(np.float32), T=T.astype(np.float32), Tm=Tm.astype(np.float32),
         foot=foot, my_width=my_width.astype(np.float32), dist_out=dist_out.astype(np.float32), top_n=top_n.astype(np.int16), top_b=top_b.astype(np.int16), len_n=len_n.astype(np.int16), len_b=len_b.astype(np.int16),
         kind=kind, col_wide=cw, col_calibre=ccal, col_ridge=cridge, lift=lift)
# small en face pictures for a sheet
inner_slab = (zz > ilm[..., None] + 3) & (zz < (ilm + 0.6 * (zez - ilm))[..., None])
ni = np.maximum(inner_slab.sum(axis=-1), 1)
np.savez(out + "/enface.npz", struct=(S * inner_slab).sum(axis=-1) / ni, mean_d4=(0.5 * (Da + Db) * inner_slab).sum(axis=-1) / ni, max_d4a=np.where(inner_slab, Da, 0).max(axis=-1), tail=T, foot=foot, kind=kind)

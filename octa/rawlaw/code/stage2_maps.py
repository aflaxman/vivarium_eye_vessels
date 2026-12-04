"""Stage 2 (from the compact volumes of stage 1; reads no raw data): surfaces (inner limiting membrane, the
bright band of the pigment epithelium), the mean decorrelation by depth between them, en face pictures.
    python -I stage2_maps.py VOLDIR OUT.npz SHEETDIR
"""
import sys, json
import numpy as np
from scipy.ndimage import uniform_filter, median_filter, uniform_filter1d
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

voldir, out, sheets = sys.argv[1:4]
L = lambda n: np.load(f"{voldir}/{n}.npy", mmap_mode="r")
st = np.load(f"{voldir}/stage1.npz")
noise = st["noise"]                                        # (240, 2)
NP, NX, NZ = L("s1").shape
inten = 10 ** ((L("s0")[...].astype(np.float32) / 4 + 60) / 10) + 10 ** ((L("s1")[...].astype(np.float32) / 4 + 60) / 10)
ntot = noise.sum(axis=1)[:, None, None]
snr = inten / ntot - 1.0                                   # signal over noise, both channels

# surfaces on profiles smoothed over 3 places x 9 A-lines x 3 samples
sm = uniform_filter(inten, (3, 9, 3), mode="nearest") / ntot
z = np.arange(NZ)
low = uniform_filter1d(sm, 7, axis=2, mode="nearest")
low[:, :, :110] = 0
zmax = np.argmax(low, axis=2)
peak = low.max(axis=2)
# top of the bright outer complex (ellipsoid zone and pigment epithelium): walking up from the brightest row, the
# last row above it that is under a tenth of the peak, plus one. The step from the dark outer nuclear layer to the
# ellipsoid zone is the sharpest edge of the tomogram; the brightest row itself hops between the two bands.
dark_above = (low < 0.1 * peak[:, :, None]) & (z[None, None, :] < zmax[:, :, None])
ez = (dark_above * z[None, None, :]).max(axis=2).astype(np.float32) + 1
ez = median_filter(ez, (5, 21), mode="nearest")
rpe = ez
above = (sm > 10 ** 0.45)                                  # 4.5 dB over the noise, both channels
run = uniform_filter1d(above.astype(np.float32), 9, axis=2, mode="nearest", origin=-4) > 0.99   # 9 rows in a row from z on
run[:, :, :12] = False
ilm = np.argmax(run, axis=2).astype(np.float32)
ilm = median_filter(ilm, (3, 9), mode="nearest")
thick = rpe - ilm

# decorrelation (4 bands, mean of the 3 pairs) and structure by relative depth between the surfaces
d4 = np.zeros((NP, NX, NZ), np.float32)
for p in range(3):
    d4 += (L(f"d4_{p}")[...].astype(np.float32) / 255.0) ** 2 / 3.0
rel = (z[None, None, :] - ilm[:, :, None]) / np.maximum(thick[:, :, None], 1)
edges = np.linspace(-0.2, 1.5, 86)
which = np.digitize(rel, edges) - 1
ok = (which >= 0) & (which < 85) & (snr > 2)
prof_d = np.bincount(which[ok], weights=d4[ok], minlength=85) / np.maximum(np.bincount(which[ok], minlength=85), 1)
okall = (which >= 0) & (which < 85)
prof_s = np.bincount(which[okall], weights=snr[okall], minlength=85) / np.maximum(np.bincount(which[okall], minlength=85), 1)
centres = 0.5 * (edges[1:] + edges[:-1])

def project(v, lo, hi, how):
    m = (rel >= lo) & (rel < hi)
    if how == "mean":
        return (v * m).sum(axis=2) / np.maximum(m.sum(axis=2), 1)
    return np.where(m, v, 0).max(axis=2)

INNER = (0.0, 0.68)
en_mean = project(d4, *INNER, "mean"); en_max = project(d4, *INNER, "max")
d4s = uniform_filter(d4, (1, 3, 3), mode="nearest")
en_max_s = project(d4s, *INNER, "max")
en_struct = project(10 * np.log10(np.maximum(snr, 0.1)), 0.0, 1.0, "mean")
cd = L("cd")[...].astype(np.float32) / 255.0 * 1.5
valid = L("cd")[...] > 0
okc = okall & valid
prof_c = np.bincount(which[okc], weights=cd[okc], minlength=85) / np.maximum(np.bincount(which[okc], minlength=85), 1)
en_cd_mean = project(cd, *INNER, "mean"); en_cd_max = project(cd, *INNER, "max")
en_cd_sup = project(cd, 0.0, 0.36, "mean"); en_cd_deep = project(cd, 0.36, 0.68, "mean"); en_cd_outer = project(cd, 0.72, 0.95, "mean")
en_pair = np.stack([project((L(f"d4_{p}")[...].astype(np.float32) / 255.0) ** 2, *INNER, "mean") for p in range(3)])
np.savez(out, ilm=ilm, rpe=rpe, en_mean=en_mean, en_max=en_max, en_max_s=en_max_s, en_struct=en_struct, en_pair=en_pair, prof_d=prof_d, prof_s=prof_s, prof_c=prof_c, en_cd_mean=en_cd_mean, en_cd_max=en_cd_max, en_cd_sup=en_cd_sup, en_cd_deep=en_cd_deep, en_cd_outer=en_cd_outer, prof_rel=centres, inner=np.array(INNER))

np.set_printoptions(linewidth=220, precision=3, suppress=True)
print("thickness ILM to pigment epithelium, samples: median %.1f, 5th %.1f, 95th %.1f, min %.1f at place %d A-line %d" % (np.median(thick), *np.percentile(thick, [5, 95]), thick.min(), *np.unravel_index(np.argmin(median_filter(thick, 9)), thick.shape)))
print("relative depth, amplitude decorrelation (4 bands), complex decorrelation without noise (box), SNR dB:")
for c, d, cc, s_ in zip(centres, prof_d, prof_c, prof_s):
    print(f"  {c:5.2f}  {d:.4f}  {cc:.4f}  {10 * np.log10(max(s_, 1e-3)):6.2f}")

# sheets
fig, ax = plt.subplots(3, 1, figsize=(15, 12))
for a, y in zip(ax, (40, 95, 200)):
    a.imshow(10 * np.log10(np.maximum(inten[y] / ntot[y, 0, 0], 0.5)).T, cmap="gray", aspect="auto", vmin=0, vmax=30)
    a.plot(ilm[y], "c-", lw=0.7); a.plot(rpe[y], "y-", lw=0.7); a.plot(ilm[y] + INNER[1] * thick[y], "r--", lw=0.7)
    a.set_title(f"place {y}: structure (dB over the noise, both channels, mean of 4 repeats); cyan: inner limiting membrane, yellow: top of the ellipsoid zone, red: bottom of the inner slab")
    a.set_xlabel("A-line"); a.set_ylabel("depth sample")
plt.tight_layout(); plt.savefig(f"{sheets}/q0_structure_bscans.png", dpi=75); plt.close()

PX, PY = 5.35, 11.4      # um per A-line and per place (q0: 9.2 degrees over 512 A-lines and 240 places, 0.2975 mm per degree)
for name, im, vmax, title in (("q0_enface_structure", en_struct, None, "structure: mean dB over the noise between the inner limiting membrane and the ellipsoid zone"),
                              ("q0_enface_angiogram_plain", en_mean, np.percentile(en_mean, 99.5), "plain angiogram: amplitude decorrelation, 4 bands, 3 pairs, channel 1, no noise handling; mean over the inner slab"),
                              ("q0_enface_angiogram", en_cd_mean, np.percentile(en_cd_mean, 99.7), "angiogram: complex decorrelation with the noise taken off (box 3 x 3, 3 pairs, both channels); mean over the inner slab (ILM to 0.68 of the way to the ellipsoid zone)"),
                              ("q0_enface_angiogram_max", en_cd_max, np.percentile(en_cd_max, 99.7), "the same, largest value over the inner slab"),
                              ("q0_enface_angiogram_superficial", en_cd_sup, np.percentile(en_cd_sup, 99.7), "the same, mean over 0 to 0.36 (nerve fibre, ganglion cell, inner plexiform layer)"),
                              ("q0_enface_angiogram_deep", en_cd_deep, np.percentile(en_cd_deep, 99.7), "the same, mean over 0.36 to 0.68 (inner nuclear and outer plexiform layer)"),
                              ("q0_enface_outer_tails", en_cd_outer, np.percentile(en_cd_outer, 99.7), "the same, mean over 0.72 to 0.95 (outer nuclear layer: no vessels; what shows is the tail of the vessels above)")):
    fig, a = plt.subplots(1, 1, figsize=(13, 13 * (NP * PY) / (NX * PX) + 0.6))
    a.imshow(im, cmap="gray", aspect="equal", interpolation="nearest", vmin=np.percentile(im, 1), vmax=vmax, extent=(0, NX * PX / 1000, NP * PY / 1000, 0))
    a.set_title(title + "\nMGH FC-OCTA mini-dataset (Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo; figshare 10.6084/m9.figshare.30334420; no licence stated)", fontsize=8)
    a.set_xlabel("fast axis, mm (5.35 um per A-line)"); a.set_ylabel("slow axis, mm (11.4 um per place)")
    plt.tight_layout(); plt.savefig(f"{sheets}/{name}.png", dpi=80); plt.close()
fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ax[0].plot(centres, prof_d, label="amplitude, 4 bands, plain"); ax[0].plot(centres, prof_c, label="complex, noise taken off"); ax[0].legend(); ax[0].set_xlabel("depth, 0 = inner limiting membrane, 1 = top of the ellipsoid zone"); ax[0].set_ylabel("mean decorrelation"); ax[0].axvline(INNER[1], color="r", ls="--")
ax[1].plot(centres, 10 * np.log10(np.maximum(prof_s, 1e-3))); ax[1].set_xlabel("relative depth"); ax[1].set_ylabel("mean signal over noise, dB (both channels)")
plt.tight_layout(); plt.savefig(f"{sheets}/q0_depth_profiles.png", dpi=80)

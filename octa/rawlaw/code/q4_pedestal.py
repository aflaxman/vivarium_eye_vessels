"""Is the noise inside the retina the noise of the top rows? Mean intensity by depth in the vitreous over the pit
(no tissue down to the inner limiting membrane), and the amplitude decorrelation of static tissue of the avascular
core by its own signal level, against the value that noise of the top rows alone would give.
    python -I q4_pedestal.py VOLDIR MAPS.npz VESSELS.npz
"""
import sys
import numpy as np
import octlib as o

voldir, maps, vessels = sys.argv[1:4]
s1 = np.load(f"{voldir}/s1.npy", mmap_mode="r"); st = np.load(f"{voldir}/stage1.npz"); noise = st["noise"]
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]
vs = np.load(vessels); faz = vs["faz"]
np.set_printoptions(linewidth=220, precision=2, suppress=True)
ys, xs = np.nonzero((ilm >= 118))
print("A-scans with the inner limiting membrane at row 118 or deeper:", len(ys), "; places", ys.min(), "to", ys.max())
prof = np.zeros(300); n = 0
for y, x in zip(ys, xs):
    prof += 10 ** ((s1[y, x].astype(np.float64) / 4 + 60) / 10) / noise[y, 1]; n += 1
prof /= n
print("mean intensity of channel 1 over the noise of rows 0-24, by row (every 8th), in those A-scans (ILM at 118 or deeper):")
print(np.arange(0, 300, 8)); print(prof[::8])
# static tissue of the core: D1 by the voxel's own signal (mean of the 4 repeats), against independent draws with noise 1
u = [np.load(f"{voldir}/u1_{p}.npy", mmap_mode="r") for p in range(3)]
d4 = [np.load(f"{voldir}/d4_{p}.npy", mmap_mode="r") for p in range(3)]
z = np.arange(300)[None, :]
bins = np.arange(-2, 36, 3.0)
acc = np.zeros((len(bins) - 1, 4))
yy = np.nonzero(faz.any(axis=1))[0]
for y in yy:
    rel = (z - ilm[y][:, None]) / np.maximum((ez[y] - ilm[y])[:, None], 1)
    m = faz[y][:, None] & (rel >= 0.05) & (rel <= 1.12)
    snr = 10 ** ((s1[y].astype(np.float64) / 4 + 60) / 10) / noise[y, 1] - 1
    sdb = 10 * np.log10(np.maximum(snr, 1e-3))
    k = np.digitize(sdb, bins) - 1
    for p in range(3):
        d1 = o.d_from_u(u[p][y].astype(np.float64) / 255)
        dd4 = (d4[p][y].astype(np.float64) / 255) ** 2
        ok = m & (k >= 0) & (k < len(bins) - 1)
        acc[:, 0] += np.bincount(k[ok], weights=d1[ok], minlength=len(bins) - 1)
        acc[:, 1] += np.bincount(k[ok], weights=dd4[ok], minlength=len(bins) - 1)
        acc[:, 2] += np.bincount(k[ok], minlength=len(bins) - 1)
rng = np.random.default_rng(5)
print("avascular core, static tissue: by the voxel's own signal over noise (mean of 4 repeats, dB): n, mean D1, mean D4; D1 of a fixed signal of that level with noise 1 (independent draws)")
for i in range(len(bins) - 1):
    s = 10 ** ((bins[i] + 1.5) / 10)
    a1 = np.abs(np.sqrt(s) + o.white(rng, 200000)); a2 = np.abs(np.sqrt(s) + o.white(rng, 200000))
    ref = (1 - 2 * a1 * a2 / (a1 ** 2 + a2 ** 2)).mean()
    if acc[i, 2] > 0:
        print(f"  {bins[i]:5.1f} to {bins[i + 1]:5.1f} dB: n {int(acc[i, 2]):8d}  D1 {acc[i, 0] / acc[i, 2]:.4f}  D4 {acc[i, 1] / acc[i, 2]:.4f}   fixed signal + noise: {ref:.4f}")

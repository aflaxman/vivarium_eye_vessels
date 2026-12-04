"""Pass 3 over the raw volume, for Q5: en face projections of single pairs over the inner slab (from 3 rows under the
inner limiting membrane to 0.6 of the way to the outer band; voxels whose four-repeat signal is under 3 dB left out),
largest value and mean, four bands (pairs (0,1), (1,2), (2,3)) and full spectrum (pairs (0,1), (2,3)); and the level
of the bright static outer band per pair (lines lifted by bulk motion). Channel 1, repeats aligned along depth.
    python -I vpass3.py TOMRAW OUTDIR
"""
import sys, time
import h5py
import numpy as np
import vlib as v

raw, out = sys.argv[1], sys.argv[2]
sel = np.load(out + "/sel.npz")
ilm, zez = sel["ilm"].astype(int), sel["zez"].astype(int)
W4 = v.band_windows("g4")
P3 = ((0, 1), (1, 2), (2, 3))
mx4 = np.zeros((3, v.NPLACE, v.NX), np.float32); mn4 = np.zeros_like(mx4)
mx1 = np.zeros((2, v.NPLACE, v.NX), np.float32); mn1 = np.zeros_like(mx1)
band = np.zeros((v.NPLACE, 3)); dzs = np.zeros((v.NPLACE, 4))
zz = np.arange(v.NZ)[None, :]
t0 = time.time()
with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    for y in range(v.NPLACE):
        c = v.read_place(ds, y)
        noise = (np.abs(c[1, :, :, 2:23]) ** 2).mean()
        cr, dz = v.register(c)
        dzs[y] = dz
        c1 = cr[1]
        snr = (np.abs(c1) ** 2).mean(axis=0) / noise
        slab = (zz > ilm[y][:, None] + 3) & (zz < (ilm[y] + 0.6 * (zez[y] - ilm[y]))[:, None]) & (snr >= 2.0)
        n = np.maximum(slab.sum(axis=1), 1)
        ob = (zz >= zez[y][:, None]) & (zz < zez[y][:, None] + 22) & (snr >= 100.0)
        fz = np.fft.fft(c1, axis=-1)
        a4 = np.stack([np.abs(np.fft.ifft(fz * w, axis=-1)) for w in W4]).astype(np.float32)
        a1 = np.abs(c1)[None]
        for k, (p, q) in enumerate(P3):
            d = v.decor(a4[:, p], a4[:, q])
            mx4[k, y] = np.where(slab, d, 0).max(axis=1); mn4[k, y] = (d * slab).sum(axis=1) / n
            band[y, k] = d[ob].mean() if ob.sum() > 50 else np.nan
        for k, (p, q) in enumerate(((0, 1), (2, 3))):
            d = v.decor(a1[:, p], a1[:, q])
            mx1[k, y] = np.where(slab, d, 0).max(axis=1); mn1[k, y] = (d * slab).sum(axis=1) / n
        if y % 60 == 0:
            print(f"place {y}: {time.time() - t0:.0f} s", flush=True)
np.savez(out + "/enface_pairs.npz", max4=mx4, mean4=mn4, max1=mx1, mean1=mn1, band=band, dz=dzs)
print(f"done in {time.time() - t0:.0f} s")

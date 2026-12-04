"""Pass 2 over the raw volume: the complex A-scans (four repeats, aligned along depth as in pass 1) of the chosen
classes, so that every estimator, band layout, channel and correction can be changed afterwards without the file.
  wide and core: both channels, complex64 (N, 2, 4, NZ);  bed: channel 1 only (N, 4, NZ)
    python -I vpass2.py TOMRAW OUTDIR
"""
import sys, time
import h5py
import numpy as np
import vlib as v

raw, out = sys.argv[1], sys.argv[2]
kind = np.load(out + "/sel.npz")["kind"]
ys, xs = np.nonzero((kind == 1) | (kind == 2))
A = np.zeros((len(ys), 2, 4, v.NZ), np.complex64)
yb, xb = np.nonzero(kind == 3)
B = np.zeros((len(yb), 4, v.NZ), np.complex64)
noise = np.zeros((v.NPLACE, 2)); dzs = np.zeros((v.NPLACE, 4))
t0 = time.time()
with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    for y in range(v.NPLACE):
        c = v.read_place(ds, y)
        noise[y] = (np.abs(c[:, :, :, 2:23]) ** 2).mean(axis=(1, 2, 3))
        cr, dz = v.register(c)
        dzs[y] = dz
        i = np.nonzero(ys == y)[0]
        if len(i):
            A[i] = np.transpose(cr[:, :, xs[i], :], (2, 0, 1, 3))
        j = np.nonzero(yb == y)[0]
        if len(j):
            B[j] = np.transpose(cr[1][:, xb[j], :], (1, 0, 2))
        if y % 60 == 0:
            print(f"place {y}: {time.time() - t0:.0f} s", flush=True)
np.save(out + "/ascans_wc.npy", A); np.save(out + "/ascans_bed.npy", B)
np.savez(out + "/ascans_index.npz", y=ys, x=xs, kind=kind[ys, xs], yb=yb, xb=xb, noise=noise, dz=dzs)
print(f"done in {time.time() - t0:.0f} s; {len(ys)} + {len(yb)} A-scans")

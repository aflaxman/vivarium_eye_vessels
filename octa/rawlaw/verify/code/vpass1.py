"""Pass 1 over the raw volume: compact volumes for maps and for the choice of classes (never read as looks of the
class that they choose). Channel 1; repeats aligned along depth on repeat 0.
  S23  : intensity of repeats 2 and 3 over the noise, dB, uint8 in steps of 0.25 dB from -5 dB
  S01  : the same of repeats 0 and 1
  D4a  : four-band (layout g4) amplitude decorrelation of the pair (0,1), uint8 = round(255 sqrt(D))
  D4b  : the same of the pair (2,3)
and a record: shifts, noise, mean power spectrum along depth, correlation of neighbouring B-scans.
    python -I vpass1.py TOMRAW OUTDIR
"""
import sys, time
import h5py
import numpy as np
import vlib as v

raw, out = sys.argv[1], sys.argv[2]
W4 = v.band_windows("g4")
shape = (v.NPLACE, v.NX, v.NZ)
S23 = np.zeros(shape, np.uint8); S01 = np.zeros(shape, np.uint8); D4a = np.zeros(shape, np.uint8); D4b = np.zeros(shape, np.uint8)
dzs = np.zeros((v.NPLACE, 4)); noise = np.zeros((v.NPLACE, 2)); spec = np.zeros(v.NZ); bcorr = np.zeros((v.NPLACE, 4))
code_db = lambda x: np.clip(np.round(4 * (10 * np.log10(np.maximum(x, 1e-6)) + 5)), 0, 255).astype(np.uint8)
t0 = time.time()
prev_last = None
with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    for y in range(v.NPLACE):
        c = v.read_place(ds, y)
        noise[y] = (np.abs(c[:, :, :, 2:23]) ** 2).mean(axis=(1, 2, 3))
        # complex correlation of neighbouring B-scans (channel 1, rows 40..280), before any alignment: the repeat structure
        def cc(a, b):
            return float(np.abs((a * np.conj(b)).sum()) / np.sqrt((np.abs(a) ** 2).sum() * (np.abs(b) ** 2).sum()))
        amp = np.abs(c[1, :, :, 40:280])
        def ac(a, b):
            a = a - a.mean(); b = b - b.mean()
            return float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum()))
        bcorr[y, 1:] = [ac(amp[r], amp[r + 1]) for r in range(3)]
        if prev_last is not None:
            bcorr[y, 0] = ac(prev_last, amp[0])
        prev_last = amp[3].copy()
        cr, dz = v.register(c)
        dzs[y] = dz
        c1 = cr[1]
        inten = np.abs(c1) ** 2 / noise[y, 1]
        S01[y] = code_db(0.5 * (inten[0] + inten[1])); S23[y] = code_db(0.5 * (inten[2] + inten[3]))
        fz = np.fft.fft(c1, axis=-1)
        spec += (np.abs(fz) ** 2).mean(axis=(0, 1))
        a = np.stack([np.abs(np.fft.ifft(fz * w, axis=-1)) for w in W4]).astype(np.float32)     # (4 bands, 4 repeats, NX, NZ)
        D4a[y] = np.round(255 * np.sqrt(np.clip(v.decor(a[:, 0], a[:, 1]), 0, 1))).astype(np.uint8)
        D4b[y] = np.round(255 * np.sqrt(np.clip(v.decor(a[:, 2], a[:, 3]), 0, 1))).astype(np.uint8)
        if y % 40 == 0:
            print(f"place {y}: {time.time() - t0:.0f} s; dz {np.round(dz, 2)}; noise dB {np.round(10 * np.log10(noise[y]), 2)}; amplitude correlation of neighbouring B-scans (previous place, then within) {np.round(bcorr[y], 3)}", flush=True)
np.save(out + "/S23.npy", S23); np.save(out + "/S01.npy", S01); np.save(out + "/D4a.npy", D4a); np.save(out + "/D4b.npy", D4b)
np.savez(out + "/pass1_record.npz", dz=dzs, noise=noise, spec=spec / v.NPLACE, bcorr=bcorr)
print(f"done in {time.time() - t0:.0f} s")

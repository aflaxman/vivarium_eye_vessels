"""Stage 1: one pass over the raw volume. Per place: register the four repeats, remove the bulk phase, and
write compact volumes (uint8, shape (240 places, 448 A-lines, 300 depth samples)) that the later scripts read:

  s0.u8, s1.u8      structure of channel 0 and 1: 10 log10 of the intensity (mean of the 4 repeats), code = (dB - 60) * 4
  u1_P.u8           channel 1, pair P = 0, 1, 2 (repeats P, P+1): u = min(A1, A2) / max(A1, A2), full spectrum, code = u * 255
  d4_P.u8           channel 1, pair P: split-spectrum amplitude decorrelation with 4 bands, code = sqrt(D) * 255
  dc_P.u8           channel 1, pair P: |C2 - C1| after bulk-phase removal, dB above the noise amplitude, code = (dB + 20) * 4
  cd.u8             both channels, 3 pairs, box 3 x 3 in the B-scan: complex decorrelation with the noise taken off,
                    code = clip(value, 0, 1.5) / 1.5 * 255; 0 where the summed signal is under half the noise
  stage1.npz        per place: shifts, phase fits, noise, bulk levels, spectra, correlations of speckle

    python -I stage1_reduce.py TOMRAW OUTDIR [MAPS.npz of stage 2, from a first run without it]
"""
import sys, time
import h5py
import numpy as np
from scipy.ndimage import uniform_filter
import octlib as o

raw, outdir = sys.argv[1:3]
first, last = (0, o.NPLACE)
# the top of the ellipsoid zone from stage 2 (a surface of the structure; it does not depend on the phase): the phase
# fit leaves out what lies more than 28 samples below it (the choroid)
ez_surface = np.load(sys.argv[3])["rpe"] if len(sys.argv) > 3 else None
shape = (o.NPLACE, o.NX, o.NZ)
names = ["s0", "s1", "cd"] + [f"{k}_{p}" for k in ("u1", "d4", "dc") for p in range(3)]
import os
vol = {n: (np.lib.format.open_memmap(f"{outdir}/{n}.npy", mode="r+") if os.path.exists(f"{outdir}/{n}.npy") and first > 0
           else np.lib.format.open_memmap(f"{outdir}/{n}.npy", mode="w+", dtype=np.uint8, shape=shape)) for n in names}
f4 = o.band_filters(4)

shifts = np.zeros((o.NPLACE, 3, 4)); phase = np.zeros((o.NPLACE, 3, 2, o.NX), np.float32)
noise = np.zeros((o.NPLACE, 2)); bulk_d4 = np.zeros((o.NPLACE, 3)); bulk_d1 = np.zeros((o.NPLACE, 3)); bulk_dcn = np.zeros((o.NPLACE, 3))
bulk_dcn_raw = np.zeros((o.NPLACE, 3)); between = np.zeros((o.NPLACE, 4)); nbright = np.zeros(o.NPLACE)
spec_tissue = np.zeros((2, o.NZ)); spec_noise = np.zeros((2, o.NZ))
gz_num = np.zeros(12, complex); gz_den = np.zeros((12, 2)); gx_num = np.zeros(5, complex); gx_den = np.zeros((5, 2))
gc_num = 0j; gc_den = np.zeros(2)                          # correlation of the two channels
fl = {"x1": np.zeros(4), "z1": np.zeros(4), "z3": np.zeros(4), "y1": np.zeros(4), "y2": np.zeros(4), "rep": np.zeros(4)}
prev_f, prev2_f, prev_struct = None, None, None


def acc(key, a, b, m):
    fl[key] += [(a * b)[m].sum(), (a * a)[m].sum(), (b * b)[m].sum(), m.sum()]


def smooth_log(t):
    im = uniform_filter(np.log((np.abs(t) ** 2).sum(axis=0)), (9, 3), mode="nearest")
    return im


t0 = time.time()
with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    for y in range(first, last):
        t = o.read_place(ds, y)
        noise[y] = (np.abs(t[..., o.NOISE_ROWS]) ** 2).mean(axis=(1, 2, 3))
        # between places: axial shift of repeat 0 against the last repeat of the place before, from the layers
        st = smooth_log(t[:, 0])
        if prev_struct is not None:
            w = np.hanning(o.NZ)[None, :]
            between[y] = o.shift_estimate((prev_struct - prev_struct.mean()) * w, (st - st.mean()) * w, zmax=20, xmax=2)
        prev_struct = smooth_log(t[:, 3])
        reg, sh = o.register_place(t)
        shifts[y] = sh
        al, par = o.phase_align(reg, noise=float(noise[y].sum()), zmax=None if ez_surface is None else ez_surface[y] + 28)
        phase[y] = par
        inten = np.abs(reg) ** 2                                # (2, 4, NX, NZ)
        mean_i = inten.mean(axis=1)
        for c in (0, 1):
            vol[f"s{c}"][y] = np.clip(np.round((10 * np.log10(mean_i[c]) - 60) * 4), 0, 255)
        snr1 = mean_i[1] / noise[y, 1]
        bright = (snr1 > 10)
        bright[:, :30] = False
        nbright[y] = bright.sum()
        amp = np.sqrt(inten[1])
        bands = [o.split(reg[1, r], f4) for r in range(4)]
        sig_n = np.sqrt(noise[y, 1])
        for p in range(3):
            u = o.amp_ratio(amp[p], amp[p + 1])
            vol[f"u1_{p}"][y] = np.round(u * 255)
            d4 = np.clip(o.amp_decorrelation(bands[p], bands[p + 1]), 0, 1)
            vol[f"d4_{p}"][y] = np.round(np.sqrt(d4) * 255)
            dc = o.complex_difference(al[1, p], al[1, p + 1])
            vol[f"dc_{p}"][y] = np.clip(np.round((20 * np.log10(dc / sig_n + 1e-9) + 20) * 4), 0, 255)
            bulk_d4[y, p] = np.median(d4[bright]); bulk_d1[y, p] = np.median(o.d_from_u(u)[bright])
            bulk_dcn[y, p] = (dc ** 2)[bright].sum() / (inten[1, p] + inten[1, p + 1])[bright].sum()
            bulk_dcn_raw[y, p] = (np.abs(reg[1, p + 1] - reg[1, p]) ** 2)[bright].sum() / (inten[1, p] + inten[1, p + 1])[bright].sum()
        # complex decorrelation with the noise taken off, both channels, 3 pairs, box of 3 A-lines x 3 samples:
        # (sum |C2 - C1|^2 - 2 N n) / (sum (|C1|^2 + |C2|^2) - 2 N n); code = clip(value, 0, 1.5) / 1.5 * 255
        num = np.zeros((o.NX, o.NZ), np.float32); den = np.zeros((o.NX, o.NZ), np.float32)
        for c in (0, 1):
            for p in range(3):
                num += np.abs(al[c, p + 1] - al[c, p]) ** 2 - 2 * noise[y, c]
                den += inten[c, p] + inten[c, p + 1] - 2 * noise[y, c]
        num = uniform_filter(num, 3, mode="nearest"); den = uniform_filter(den, 3, mode="nearest")
        vol["cd"][y] = np.round(np.clip(num / np.maximum(den, 1e-6), 0, 1.5) / 1.5 * 255) * (den > 6 * 0.5 * noise[y].sum())
        # spectra along depth: A-lines of repeat 0, rows of tissue against rows of noise (window of 25 rows, zero padded)
        for c in (0, 1):
            spec_tissue[c] += (np.abs(np.fft.fft(reg[c, 0], axis=-1)) ** 2).mean(axis=0)
            pad = np.zeros((o.NX, o.NZ), np.complex64); pad[:, :25] = t[c, 0][:, o.NOISE_ROWS]
            spec_noise[c] += (np.abs(np.fft.fft(pad, axis=-1)) ** 2).mean(axis=0) * (o.NZ / 25.0)
        # speckle: complex correlation along depth and across, channel 1, repeat 0, bright voxels
        c1 = reg[1, 0]
        for k in range(1, 13):
            m = bright[:, :-k] & bright[:, k:]
            gz_num[k - 1] += (c1[:, :-k] * np.conj(c1[:, k:]))[m].sum()
            gz_den[k - 1] += [(np.abs(c1[:, :-k]) ** 2)[m].sum() - noise[y, 1] * m.sum(), (np.abs(c1[:, k:]) ** 2)[m].sum() - noise[y, 1] * m.sum()]
        for k in range(1, 6):
            m = bright[:-k] & bright[k:]
            gx_num[k - 1] += (c1[:-k] * np.conj(c1[k:]))[m].sum()
            gx_den[k - 1] += [(np.abs(c1[:-k]) ** 2)[m].sum() - noise[y, 1] * m.sum(), (np.abs(c1[k:]) ** 2)[m].sum() - noise[y, 1] * m.sum()]
        # the two channels: magnitude of the correlation of their fields per A-line (a common phase per A-line is allowed)
        m = bright
        gc_num += np.abs(np.where(m, reg[0, 0] * np.conj(reg[1, 0]), 0).sum(axis=1)).sum()
        gc_den += [(inten[0, 0])[m].sum() - noise[y, 0] * m.sum(), (inten[1, 0])[m].sum() - noise[y, 1] * m.sum()]
        # speckle between places: fluctuation of the intensity about its local mean (box 9 x 9), very bright voxels only
        i0 = inten[1, 0]; loc = uniform_filter(i0, 9, mode="nearest")
        fluc = i0 / loc - 1.0; vb = (loc > 100 * noise[y, 1]); vb[:, :30] = False
        acc("x1", fluc[:-1], fluc[1:], vb[:-1] & vb[1:]); acc("z1", fluc[:, :-1], fluc[:, 1:], vb[:, :-1] & vb[:, 1:]); acc("z3", fluc[:, :-3], fluc[:, 3:], vb[:, :-3] & vb[:, 3:])
        i1 = inten[1, 1]; fl1 = i1 / uniform_filter(i1, 9, mode="nearest") - 1.0
        acc("rep", fluc, fl1, vb)
        # for the place before, align by the whole-sample shift of the layers
        dzb = int(np.round(between[y, 0] + 0.0))
        cur = (fluc, vb)
        if prev_f is not None and abs(dzb) < 15:
            pf, pm = prev_f
            a = np.roll(fluc, -dzb, axis=1) if False else fluc
            # shift the present place back by the shift between the places (whole samples)
            a, am = np.roll(fluc, dzb * -1, axis=1), np.roll(vb, dzb * -1, axis=1)
            acc("y1", pf, a, pm & am)
        prev2_f, prev_f = prev_f, cur
        if (y - first) % 20 == 0:
            print(f"place {y}: {time.time() - t0:.0f} s; shifts dz {np.round(sh[:, 0], 2)} dx {sh[:, 1]}; bulk D4 {np.round(bulk_d4[y], 3)}; complex decorrelation of bright voxels after / before phase removal {np.round(bulk_dcn[y], 3)} / {np.round(bulk_dcn_raw[y], 2)}; between {np.round(between[y][:2], 2)}", flush=True)
for v in vol.values():
    v.flush()
np.savez(f"{outdir}/stage1.npz", shifts=shifts, phase=phase, noise=noise, bulk_d4=bulk_d4, bulk_d1=bulk_d1, bulk_dcn=bulk_dcn, bulk_dcn_raw=bulk_dcn_raw,
         between=between, nbright=nbright, spec_tissue=spec_tissue, spec_noise=spec_noise, gz_num=gz_num, gz_den=gz_den, gx_num=gx_num, gx_den=gx_den,
         gc_num=gc_num, gc_den=gc_den, **{"fl_" + k: v for k, v in fl.items()}, first=first, last=last)
print("done in", round(time.time() - t0), "s")

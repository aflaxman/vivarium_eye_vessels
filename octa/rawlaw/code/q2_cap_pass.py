"""Q2/Q3/Q6: depth profiles through capillaries, one pass over the raw volume.

A capillary A-scan and its depth are chosen from the two neighbouring places only: at (A-line, row) both
neighbours have a noise-corrected complex decorrelation >= 0.45 (stage 1 volume), their mean is the largest within
6 rows, the neighbour SNR is >= 10 dB, the A-scan is >= 25 um from a wide vessel and > 260 um from the centre, the
row lies in the inner slab. Control ("static"): the same but the mean of the neighbours <= 0.08 and each <= 0.12.
Recorded: rows -25 .. +45 about that row of every estimate of this place (which had no part in the choice).
    python -I q2_cap_pass.py TOMRAW VOLDIR MAPS.npz VESSELS.npz OUT.npz
"""
import sys, time
import h5py
import numpy as np
from scipy.ndimage import uniform_filter, maximum_filter1d
import octlib as o

raw, voldir, maps, vessels, out = sys.argv[1:6]
rng = np.random.default_rng(1204)
st = np.load(f"{voldir}/stage1.npz"); noise = st["noise"]
cdv = np.load(f"{voldir}/cd.npy", mmap_mode="r"); s1v = np.load(f"{voldir}/s1.npy", mmap_mode="r")
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]
vs = np.load(vessels); dist_out, faz, r_um = vs["dist_out"], vs["faz"], vs["r_um"]
f4, f11 = o.band_filters(4), o.band_filters(11)
zz = np.arange(o.NZ)[None, :]
ALLPAIRS = ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3))
LO, HI = -25, 46
prof = {"cap": [], "static": []}; meta = {"cap": [], "static": []}
KEEPP = {"cap": 0.35, "static": 0.02}
t0 = time.time()
with h5py.File(raw, "r") as f:
    ds = f["tomRaw"]
    for y in range(1, o.NPLACE - 1):
        t = o.read_place(ds, y)
        reg, _ = o.register_place(t)
        n = noise[y]
        al, _ = o.phase_align(reg, noise=float(n.sum()), zmax=ez[y] + 28)
        inten = np.abs(reg) ** 2
        amp1 = np.sqrt(inten[1])
        b4 = [o.split(reg[1, r], f4) for r in range(4)]
        d1 = [o.d_from_u(o.amp_ratio(amp1[a], amp1[b])) for a, b in ALLPAIRS]
        d4 = [o.amp_decorrelation(b4[a], b4[b]) for a, b in ALLPAIRS]
        cdf = [np.abs(al[1, b] - al[1, a]) / np.sqrt(n[1]) for a, b in ALLPAIRS[:3]]
        own = [10 * np.log10((inten[1, a] + inten[1, b]) / (2 * n[1])) for a, b in ALLPAIRS[:3]]
        cdn_a = cdv[y - 1].astype(np.float32) / 255 * 1.5; cdn_b = cdv[y + 1].astype(np.float32) / 255 * 1.5
        validn = (cdv[y - 1] > 0) & (cdv[y + 1] > 0)
        cdn = 0.5 * (cdn_a + cdn_b)
        snr_n = uniform_filter(0.5 * (10 ** ((s1v[y - 1].astype(np.float32) / 4 + 60) / 10) + 10 ** ((s1v[y + 1].astype(np.float32) / 4 + 60) / 10)), 3, mode="nearest") / n[1] - 1
        rel = (zz - ilm[y][:, None]) / np.maximum((ez[y] - ilm[y])[:, None], 1)
        region = (dist_out[y] >= 25)[:, None] & (~faz[y])[:, None] & (r_um[y] > 260)[:, None] & (rel >= 0.05) & (rel < 0.68) & validn & (snr_n >= 10)
        peak = (cdn >= maximum_filter1d(cdn, 13, axis=1, mode="nearest") - 1e-6)
        pick = {"cap": region & peak & (cdn_a >= 0.45) & (cdn_b >= 0.45), "static": region & (cdn <= 0.08) & (cdn_a <= 0.12) & (cdn_b <= 0.12)}
        for k, msk in pick.items():
            xs, zs = np.nonzero(msk)
            sel = rng.random(len(xs)) < KEEPP[k]
            for x, z in zip(xs[sel], zs[sel]):
                lo, hi = z + LO, z + HI
                if lo < 0 or hi > o.NZ:
                    continue
                arr = [d[x, lo:hi] for d in d1] + [d[x, lo:hi] for d in d4] + [d[x, lo:hi] for d in cdf] + [d[x, lo:hi] for d in own] + [cdn[x, lo:hi], rel[x, lo:hi]]
                prof[k].append(np.stack(arr).astype(np.float32)); meta[k].append((y, x, z, rel[x, z], 10 * np.log10(snr_n[x, z]), cdn[x, z]))
        if y % 40 == 0:
            print(f"place {y}: {time.time() - t0:.0f} s; profiles {len(prof['cap'])} capillary, {len(prof['static'])} static", flush=True)
P6 = [f"{a}{b}" for a, b in ALLPAIRS]
rows = [f"d1_{p}" for p in P6] + [f"d4_{p}" for p in P6] + [f"cdiff_{p}" for p in P6[:3]] + [f"own_db_{p}" for p in P6[:3]] + ["cdn", "rel"]
np.savez(out, rows=np.array(rows), offsets=np.arange(LO, HI), cap=np.stack(prof["cap"]), static=np.stack(prof["static"]), cap_meta=np.array(meta["cap"], np.float32), static_meta=np.array(meta["static"], np.float32),
         meta_cols=np.array(["place", "x", "z", "rel", "snr_n_db", "cdn"]))
print("done", round(time.time() - t0), "s;", len(prof["cap"]), "capillary and", len(prof["static"]), "static profiles")

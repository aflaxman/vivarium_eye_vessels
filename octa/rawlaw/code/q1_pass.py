"""Q1 to Q5, one pass over the raw volume: samples of single-voxel estimates ("looks") for classes of voxels that
are chosen from data independent of the looks, and depth profiles through the wide vessels.

What a class is chosen from (never from the look itself):
  * the en face position: wide-vessel mask, calibre, avascular core (stage 3: rows before and after only);
  * the neighbour data: the noise-corrected complex decorrelation (stage 1: box 3 x 3, 3 pairs, both channels) of
    the place before (cdn_a) and after (cdn_b), at the same A-line and depth; the structure of those places;
  * for class C only: the same box estimate from the other outer pair of this place ((2,3) for a look from (0,1)
    and the reverse), which shares no scan with the look.
Classes without any look of the place (all six pairs of repeats are kept):
  Wn  lumen of a wide vessel: A-scan in the wide mask eroded by one A-line; the top of the lumen z_top is the first
      row from the inner limiting membrane down where the neighbour mean is >= 0.45 for 4 rows; the class is rows
      z_top + 2 .. z_top + 0.6 calibre (round lumen assumed), calibre from the en face width
  Tn  under a wide vessel, outer nuclear layer (relative depth 0.74 to 0.93)
  Cn  capillary: >= 25 um from a wide vessel, > 260 um from the centre, inner slab, neighbour SNR >= 10 dB,
      cdn_a >= 0.45 and cdn_b >= 0.45
  Kn  control of Cn: the same rule inside the avascular core (relative depth 0.05 to 0.95); every member is static
  Fn  avascular core, relative depth 0.05 to 0.95, no condition on any decorrelation
  En  ellipsoid band (relative depth 1.0 to 1.12), >= 25 um from a wide vessel, no condition on decorrelation
  Nn  noise: rows 2 to 24
Classes with the other pair (looks of the pairs (0,1) and (2,3) only):
  C   as Cn with cdn_a, cdn_b >= 0.35 and other pair >= 0.5;   K: its control inside the core
Profiles: for every Wn A-scan, rows z_top - 12 .. z_top + 170 of every estimate.

    python -I q1_pass.py TOMRAW VOLDIR MAPS.npz VESSELS.npz OUT.npz
"""
import sys, time
import h5py
import numpy as np
from scipy.ndimage import uniform_filter, binary_erosion, uniform_filter1d
import octlib as o

raw, voldir, maps, vessels, out = sys.argv[1:6]
rng = np.random.default_rng(1203)
st = np.load(f"{voldir}/stage1.npz"); noise = st["noise"]
cdv = np.load(f"{voldir}/cd.npy", mmap_mode="r"); s1v = np.load(f"{voldir}/s1.npy", mmap_mode="r")
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]
vs = np.load(vessels); wide, calibre, dist_out, faz, ridge, r_um = vs["wide"], vs["calibre"], vs["dist_out"], vs["faz"], vs["ridge"], vs["r_um"]
core = binary_erosion(wide, structure=np.ones((1, 3), bool))
f4, f11 = o.band_filters(4), o.band_filters(11)
zz = np.arange(o.NZ)[None, :]
WINDOWS = ((2, 1), (3, 1), (5, 1), (1, 2), (1, 3), (3, 2), (3, 3), (5, 3))      # (depth samples, A-lines)
ALLPAIRS = ((0, 1), (1, 2), (2, 3), (0, 2), (1, 3), (0, 3))
KEEP = {"Wn": 1.0, "Tn": 0.25, "Cn": 0.5, "Kn": 1.0, "Fn": 0.3, "En": 0.03, "Nn": 0.012, "C": 0.5, "K": 1.0}
S = {k: [] for k in KEEP}; counts = {k: 0 for k in KEEP}
PROF_LO, PROF_HI = -12, 171
profiles, prof_meta = [], []
ybetween = np.zeros(3)
prev = None
t0 = time.time()


def box_cd(al, inten, n, pairs):
    num = np.zeros((o.NX, o.NZ), np.float32); den = np.zeros((o.NX, o.NZ), np.float32)
    for c in (0, 1):
        for p in pairs:
            num += np.abs(al[c, p + 1] - al[c, p]) ** 2 - 2 * n[c]
            den += inten[c, p] + inten[c, p + 1] - 2 * n[c]
    num = uniform_filter(num, 3, mode="nearest"); den = uniform_filter(den, 3, mode="nearest")
    return np.where(den > len(pairs) * 2 * 0.5 * n.sum(), np.clip(num / np.maximum(den, 1e-6), 0, 1.5), np.nan)


def take(name, msk, cols_fn, look=None):
    idx = np.nonzero(msk)
    counts[name] += len(idx[0])
    if KEEP[name] < 1:
        sel = rng.random(len(idx[0])) < KEEP[name]; idx = (idx[0][sel], idx[1][sel])
    if len(idx[0]):
        S[name].append(np.stack(cols_fn(idx, look), axis=1).astype(np.float32))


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
        b11 = [o.split(reg[1, r], f11) for r in range(4)]
        d1 = [o.d_from_u(o.amp_ratio(amp1[a], amp1[b])) for a, b in ALLPAIRS]
        d4 = [o.amp_decorrelation(b4[a], b4[b]) for a, b in ALLPAIRS]
        d11 = [o.amp_decorrelation(b11[a], b11[b]) for a, b in ALLPAIRS[:3]]
        cdf = [np.abs(al[1, b] - al[1, a]) / np.sqrt(n[1]) for a, b in ALLPAIRS[:3]]
        own = [10 * np.log10((inten[1, a] + inten[1, b]) / (2 * n[1])) for a, b in ALLPAIRS[:3]]
        cdn_a = cdv[y - 1].astype(np.float32) / 255 * 1.5; cdn_b = cdv[y + 1].astype(np.float32) / 255 * 1.5
        validn = (cdv[y - 1] > 0) & (cdv[y + 1] > 0)
        cdn = 0.5 * (cdn_a + cdn_b)
        snr_n = uniform_filter(0.5 * (10 ** ((s1v[y - 1].astype(np.float32) / 4 + 60) / 10) + 10 ** ((s1v[y + 1].astype(np.float32) / 4 + 60) / 10)), 3, mode="nearest") / n[1] - 1
        snr_db = 10 * np.log10(np.maximum(snr_n, 0.01))
        rel = (zz - ilm[y][:, None]) / np.maximum((ez[y] - ilm[y])[:, None], 1)
        inner = (rel >= 0.05) & (rel < 0.68)
        far = (dist_out[y] >= 25)[:, None]
        outside = (~faz[y])[:, None] & (r_um[y] > 260)[:, None]
        cal2 = np.broadcast_to(calibre[y][:, None], rel.shape)
        cdp = {0: box_cd(al, inten, n, (0,)), 2: box_cd(al, inten, n, (2,))}
        win = {L: ([uniform_filter(d1[L], (nx, nz), mode="nearest") for nz, nx in WINDOWS], [uniform_filter(d4[L], (nx, nz), mode="nearest") for nz, nx in WINDOWS]) for L in (0, 2)}
        # the top of the lumen of wide vessels, from the neighbours
        run = uniform_filter1d(((cdn >= 0.45) & validn).astype(np.float32), 4, axis=1, mode="constant", origin=-2) > 0.99
        run &= (zz >= ilm[y][:, None] - 5) & (rel < 0.6)
        has = run.any(axis=1) & core[y]
        ztop = np.where(has, np.argmax(run, axis=1), -1)
        ztop2 = np.broadcast_to(ztop[:, None], rel.shape)
        below = zz - ztop2

        def cols(idx, look):
            base = [np.full(len(idx[0]), y), idx[0], idx[1], rel[idx], snr_db[idx], cal2[idx], below[idx], cdn_a[idx], cdn_b[idx],
                    np.full(len(idx[0]), -1 if look is None else look), np.zeros(len(idx[0])) if look is None else np.nan_to_num(cdp[2 - look][idx], nan=-1)]
            est = [d[idx] for d in d1] + [d[idx] for d in d4] + [d[idx] for d in d11] + [d[idx] for d in cdf] + [d[idx] for d in own]
            w = []
            for L in (0, 2):
                w += [a[idx] for a in win[L][0]] + [a[idx] for a in win[L][1]]
            return base + est + w

        lumen = has[:, None] & (below >= 2) & (below <= np.maximum(2, 0.6 * cal2 / 1.74))
        take("Wn", lumen, cols)
        take("Tn", core[y][:, None] & (rel >= 0.74) & (rel <= 0.93), cols)
        capn = far & outside & inner & validn & (snr_db >= 10)
        take("Cn", capn & (cdn_a >= 0.45) & (cdn_b >= 0.45), cols)
        fz = faz[y][:, None] & (rel >= 0.05) & (rel <= 0.95)
        take("Kn", fz & validn & (snr_db >= 10) & (cdn_a >= 0.45) & (cdn_b >= 0.45), cols)
        take("Fn", fz, cols)
        take("En", far & (rel >= 1.0) & (rel <= 1.12), cols)
        take("Nn", np.broadcast_to((zz >= 2) & (zz < 25), rel.shape), cols)
        for L in (0, 2):
            oth = np.nan_to_num(cdp[2 - L], nan=-1)
            take("C", capn & (cdn_a >= 0.35) & (cdn_b >= 0.35) & (oth >= 0.5), cols, L)
            take("K", fz & validn & (snr_db >= 10) & (cdn_a >= 0.35) & (cdn_b >= 0.35) & (oth >= 0.5), cols, L)
        # profiles through the wide vessels
        for x in np.nonzero(has)[0]:
            lo, hi = ztop[x] + PROF_LO, ztop[x] + PROF_HI
            if lo < 0 or hi > o.NZ:
                continue
            arr = [d[x, lo:hi] for d in d1] + [d[x, lo:hi] for d in d4] + [d[x, lo:hi] for d in d11] + [d[x, lo:hi] for d in cdf] + [d[x, lo:hi] for d in own] + \
                  [cdn[x, lo:hi], np.nan_to_num(cdp[0][x, lo:hi], nan=-1), np.nan_to_num(cdp[2][x, lo:hi], nan=-1), rel[x, lo:hi]]
            profiles.append(np.stack(arr).astype(np.float32))
            prof_meta.append((y, x, ztop[x], calibre[y, x], ridge[y, x], vs["width"][y, x], ilm[y, x], ez[y, x]))
        # are neighbouring places independent speckle? D1 of repeat 3 of the place before against repeat 0, bright ellipsoid band
        if prev is not None:
            cur = o.shift_apply(reg[1, 0], st["between"][y, 0], 0)
            m = far & (rel >= 1.0) & (rel <= 1.12) & (snr_n > 100)
            if m.sum() > 100:
                ybetween += [o.d_from_u(o.amp_ratio(np.abs(prev), np.abs(cur)))[m].sum(), d1[0][m].sum(), m.sum()]
        prev = reg[1, 3]
        if y % 30 == 0:
            print(f"place {y}: {time.time() - t0:.0f} s; counts {counts}; profiles {len(profiles)}", flush=True)
P6 = [f"{a}{b}" for a, b in ALLPAIRS]; P3 = P6[:3]
COLS = ["place", "x", "z", "rel", "snr_n_db", "calibre", "below_top", "cdn_a", "cdn_b", "look_pair", "other_pair"] + [f"d1_{p}" for p in P6] + [f"d4_{p}" for p in P6] + [f"d11_{p}" for p in P3] + \
       [f"cdiff_{p}" for p in P3] + [f"own_db_{p}" for p in P3] + [f"{e}_w{nz}x{nx}_L{L}" for L in (0, 2) for e in ("d1", "d4") for nz, nx in WINDOWS]
PROF_ROWS = [f"d1_{p}" for p in P6] + [f"d4_{p}" for p in P6] + [f"d11_{p}" for p in P3] + [f"cdiff_{p}" for p in P3] + [f"own_db_{p}" for p in P3] + ["cdn", "cdp0", "cdp2", "rel"]
np.savez(out, cols=np.array(COLS), prof_rows=np.array(PROF_ROWS), prof_meta=np.array(prof_meta, np.float32), prof_meta_cols=np.array(["place", "x", "z_top", "calibre", "ridge", "width", "ilm", "ez"]),
         profiles=np.stack(profiles) if profiles else np.zeros((0, len(PROF_ROWS), PROF_HI - PROF_LO), np.float32), prof_offsets=np.arange(PROF_LO, PROF_HI),
         counts=np.array([f"{k}:{v}" for k, v in counts.items()]), keep=np.array([f"{k}:{v}" for k, v in KEEP.items()]), ybetween=ybetween,
         **{"S_" + k: (np.concatenate(v) if v else np.zeros((0, len(COLS)), np.float32)) for k, v in S.items()})
print("done", round(time.time() - t0), "s", counts, "profiles", len(profiles))
print("D1 between a place and the one before (repeat 3 against repeat 0, bright ellipsoid band): %.4f; between repeats 0 and 1 there: %.4f; independent speckle gives 0.2146" % (ybetween[0] / ybetween[2], ybetween[1] / ybetween[2]))

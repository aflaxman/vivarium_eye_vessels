"""Q4: static tissue and noise. (1) The estimate of one pair in static voxels by the voxel's own signal, measured
from the other outer pair of the place (the same speckle, other noise), for the avascular core, the ellipsoid band
and the noise rows; the same on synthetic static tissue with and without a change of the speckle between repeats.
(2) The largest and the mean of the estimate over a slab of static tissue (avascular core) by the slab's thickness.
    python -I q4_static.py Q1_SAMPLES.npz VOLDIR MAPS.npz VESSELS.npz OUT.json SHEET.png
"""
import sys, json
import numpy as np
import octlib as o
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, voldir, maps, vessels, out, sheet = sys.argv[1:7]
UM = 1.74
rng = np.random.default_rng(21)
d = np.load(src); cols = list(d["cols"]); ci = {c: i for i, c in enumerate(cols)}
res = {}
BINS = np.arange(-3, 36, 3.0)


def u_from_d(dd):
    dd = np.clip(dd, 0, 1 - 1e-9)
    return (1 - np.sqrt(np.maximum(1 - (1 - dd) ** 2, 0))) / (1 - dd)


def by_snr(d1, d4, d11, cdiff, own_look, own_other):
    """Rows per bin of the signal over noise (dB) of the other pair: n, D1, D4, D11, ratio estimate, |dC| in noise
    amplitudes, complex decorrelation of the bin plain and with the noise taken off, A1C and A1CSNR of the bin."""
    s_db = 10 * np.log10(np.maximum(10 ** (own_other / 10) - 1, 1e-3))          # signal over noise of the other pair
    k = np.digitize(s_db, BINS) - 1
    rows = []
    for i in range(len(BINS) - 1):
        m = k == i
        if m.sum() < 300:
            rows.append(None); continue
        tot = 10 ** (own_look[m] / 10)                                          # (I1 + I2) / 2N of the look's pair
        num = (cdiff[m] ** 2).mean() / 2                                        # mean |dC|^2 / 2N
        g_plain = 1 - num / tot.mean()
        snr = max(tot.mean() - 1, 1e-6)
        g_corr = g_plain * (1 + 1 / snr)                                        # the authors' correction, on the bin as the ensemble
        rows.append({"snr_db": float(BINS[i] + 1.5), "n": int(m.sum()), "d1": float(d1[m].mean()), "d4": float(d4[m].mean()), "d11": float(d11[m].mean()) if d11 is not None else None,
                     "ratio": float((1 - u_from_d(d1[m]) ** 2).mean()), "cdiff_noise_amplitudes": float(cdiff[m].mean()),
                     "complex_decorrelation_plain": float(1 - g_plain), "complex_decorrelation_noise_taken_off": float((num - 1) / snr),
                     "a1c": float(np.sqrt(max(1 - abs(g_plain), 0))), "a1c_snr": float(np.sqrt(max(1 - min(abs(g_corr), 1), 0)))})
    return rows


real = {}
for cls in ("Fn", "En", "Nn"):
    t = d["S_" + cls]; c = lambda n: t[:, ci[n]].astype(np.float64)
    # the look of pair 01 by the signal of pair 23, and the reverse
    r = by_snr(np.concatenate([c("d1_01"), c("d1_23")]), np.concatenate([c("d4_01"), c("d4_23")]), np.concatenate([c("d11_01"), c("d11_23")]),
               np.concatenate([c("cdiff_01"), c("cdiff_23")]), np.concatenate([c("own_db_01"), c("own_db_23")]), np.concatenate([c("own_db_23"), c("own_db_01")]))
    real[cls] = r
t = d["S_Nn"]; c = lambda n: t[:, ci[n]].astype(np.float64)
res["noise_rows"] = {"d1": round(float(c("d1_01").mean()), 4), "d4": round(float(c("d4_01").mean()), 4), "d11": round(float(c("d11_01").mean()), 4), "cv_d1": round(float(c("d1_01").std() / c("d1_01").mean()), 3),
                     "cv_d4": round(float(c("d4_01").std() / c("d4_01").mean()), 3), "cdiff_noise_amplitudes": round(float(c("cdiff_01").mean()), 3)}
print("noise rows (no signal): ", res["noise_rows"], " (independent fields give D 0.2146, |dC| sqrt(pi)/sqrt(2)*... = 1.253 noise amplitudes)")

# synthetic static tissue through the same binning: signal from -3 to 33 dB along depth, speckle that keeps a field
# correlation rho between neighbouring repeats
f4, f11 = o.band_filters(4), o.band_filters(11)
syn = {}
for rho in (1.0, 0.95, 0.90, 0.85):
    acc = [[] for _ in range(6)]
    for rep in range(5):
        sp = np.tile(10 ** (-0.3 + 3.6 * np.arange(o.NZ) / o.NZ), (o.NX, 1))
        tt = o.synth_place(rng, sp, np.zeros_like(sp), 1.0, 1.34, static_rho=rho)
        amp = np.abs(tt); inten = amp ** 2
        b4 = [o.split(tt[r], f4) for r in range(4)]; b11 = [o.split(tt[r], f11) for r in range(4)]
        for (a, b), (a2, b2) in (((0, 1), (2, 3)), ((2, 3), (0, 1))):
            acc[0].append(o.d_from_u(o.amp_ratio(amp[a], amp[b])).ravel()); acc[1].append(o.amp_decorrelation(b4[a], b4[b]).ravel()); acc[2].append(o.amp_decorrelation(b11[a], b11[b]).ravel())
            acc[3].append(np.abs(tt[b] - tt[a]).ravel()); acc[4].append(10 * np.log10((inten[a] + inten[b]) / 2).ravel()); acc[5].append(10 * np.log10((inten[a2] + inten[b2]) / 2).ravel())
    syn[rho] = by_snr(*[np.concatenate(a_) for a_ in acc])
res["by_signal"] = {"avascular_core": real["Fn"], "ellipsoid_band_outside": real["En"], **{f"synthetic_rho_{k}": v for k, v in syn.items()}}
print("\nstatic voxels by their own signal over noise (from the other pair): n | D1 full | D4 | D11 | ratio | |dC| | complex decorrelation plain, with the noise off | A1C, A1CSNR of the bin")
for name, rows in (("avascular core (static by anatomy)", real["Fn"]), ("ellipsoid band, 25 um from wide vessels (under the capillary bed)", real["En"]), ("synthetic, speckle unchanged between repeats", syn[1.0]), ("synthetic, field correlation 0.90 between repeats", syn[0.90])):
    print(" ", name)
    for r in rows:
        if r:
            print(f"    {r['snr_db']:5.1f} dB  n {r['n']:7d}  {r['d1']:.4f}  {r['d4']:.4f}  {r['d11']:.4f}  {r['ratio']:.4f}  {r['cdiff_noise_amplitudes']:6.2f}  {r['complex_decorrelation_plain']:.4f} {r['complex_decorrelation_noise_taken_off']:.4f}   {r['a1c']:.3f} {r['a1c_snr']:.3f}")
# by the LOCAL MEAN signal (neighbouring places, box 3 x 3: no speckle of the voxel in it), against synthetic static
# tissue of one level with a field correlation rho of its speckle between neighbouring repeats
LB = np.arange(3, 33, 3.0)
local = {}
for cls in ("Fn", "En"):
    t = d["S_" + cls]; c = lambda n: t[:, ci[n]].astype(np.float64)
    k = np.digitize(c("snr_n_db"), LB) - 1
    rows = []
    for i in range(len(LB) - 1):
        m = k == i
        rows.append(None if m.sum() < 400 else {"snr_db": float(LB[i] + 1.5), "n": int(m.sum()), "d1": float(0.5 * (c("d1_01")[m].mean() + c("d1_23")[m].mean())), "d4": float(0.5 * (c("d4_01")[m].mean() + c("d4_23")[m].mean())),
                                               "d11": float(0.5 * (c("d11_01")[m].mean() + c("d11_23")[m].mean())), "cv_d4": float(c("d4_01")[m].std() / c("d4_01")[m].mean()), "cv_d1": float(c("d1_01")[m].std() / c("d1_01")[m].mean()),
                                               "cdiff": float(c("cdiff_01")[m].mean())})
    local[cls] = rows
RHOS = (1.0, 0.97, 0.94, 0.90, 0.85)
synl = {rho: [] for rho in RHOS}
for rho in RHOS:
    for i in range(len(LB) - 1):
        sp = np.full((o.NX, o.NZ), 10 ** ((LB[i] + 1.5) / 10))
        tt = o.synth_place(rng, sp, np.zeros_like(sp), 1.0, 1.34, nrep=2, static_rho=rho)
        amp = np.abs(tt)
        dd4 = o.amp_decorrelation(o.split(tt[0], f4), o.split(tt[1], f4)); dd1 = o.d_from_u(o.amp_ratio(amp[0], amp[1]))
        synl[rho].append({"snr_db": float(LB[i] + 1.5), "d1": float(dd1.mean()), "d4": float(dd4.mean()), "cv_d4": float(dd4.std() / dd4.mean()), "cv_d1": float(dd1.std() / dd1.mean())})
res["by_local_mean_signal"] = {"avascular_core": local["Fn"], "ellipsoid_band_outside": local["En"], **{f"synthetic_rho_{k}": v for k, v in synl.items()}}
print("\nstatic voxels by the LOCAL MEAN signal over noise (neighbouring places): D1 full, D4, CV of D4 | synthetic static tissue of that level: D1 / D4 for field correlation 1.0, 0.97, 0.94, 0.90, 0.85 | correlation that gives the measured D1, D4")
fitrho = {}
for cls, lab in (("Fn", "avascular core"), ("En", "ellipsoid band under the capillary bed")):
    print(" ", lab); fitrho[lab] = {}
    for i, r in enumerate(local[cls]):
        if not r:
            continue
        v1 = np.array([synl[k][i]["d1"] for k in RHOS]); v4 = np.array([synl[k][i]["d4"] for k in RHOS])
        r1 = float(np.interp(r["d1"], v1, RHOS)) if v1[0] <= r["d1"] <= v1[-1] else (1.0 if r["d1"] < v1[0] else 0.85)
        r4 = float(np.interp(r["d4"], v4, RHOS)) if v4[0] <= r["d4"] <= v4[-1] else (1.0 if r["d4"] < v4[0] else 0.85)
        fitrho[lab][r["snr_db"]] = [round(r1, 3), round(r4, 3)]
        print(f"    {r['snr_db']:5.1f} dB n {r['n']:6d}: {r['d1']:.4f} {r['d4']:.4f} CV {r['cv_d4']:.2f} | " + "  ".join(f"{a_:.3f}/{b_:.3f}" for a_, b_ in zip(v1, v4)) + f" | {r1:.3f} {r4:.3f}")
res["field_correlation_of_static_speckle_between_repeats_by_local_signal"] = fitrho

# ------------------------------------------------------------------ slabs of static tissue
L = lambda n: np.load(f"{voldir}/{n}.npy", mmap_mode="r")
mp = np.load(maps); ilm, ez = mp["ilm"], mp["rpe"]; vs = np.load(vessels); faz = vs["faz"]
st = np.load(f"{voldir}/stage1.npz"); noise = st["noise"]
ys, xs = np.nonzero(faz)
THICK = (20, 40, 60, 80, 100, 120, 150)
u1 = [L(f"u1_{p}") for p in range(3)]; d4v = [L(f"d4_{p}") for p in range(3)]; s1 = L("s1")
store = {T: {k: [] for k in ("max1", "mean1", "max4", "mean4", "max4m", "mean4m", "max1m", "max4_masked", "snr")} for T in THICK}
for y, x in zip(ys, xs):
    z0 = int(ilm[y, x]) + 6
    for T in THICK:
        n = int(round(T / UM))
        if z0 + n > ez[y, x] - 5:
            continue
        sl = slice(z0, z0 + n)
        a1 = np.stack([o.d_from_u(u1[p][y, x, sl].astype(np.float64) / 255) for p in range(3)]); a4 = np.stack([(d4v[p][y, x, sl].astype(np.float64) / 255) ** 2 for p in range(3)])
        snr = 10 ** ((s1[y, x, sl].astype(np.float64) / 4 + 60) / 10) / noise[y, 1] - 1
        s = store[T]
        s["max1"].append(a1.max(axis=1)); s["mean1"].append(a1.mean(axis=1)); s["max4"].append(a4.max(axis=1)); s["mean4"].append(a4.mean(axis=1))
        s["max4m"].append(a4.mean(axis=0).max()); s["mean4m"].append(a4.mean()); s["max1m"].append(a1.mean(axis=0).max())
        s["max4_masked"].append(np.where(snr[None, :] > 4, a4, 0).max(axis=1)); s["snr"].append(snr.mean())
SL = {}
print("\nslabs of static tissue (avascular core), from 10 um under the inner limiting membrane: level (mean over A-scans) and grain (SD over A-scans)")
print("  thickness  A-scans  SNR dB | largest of one pair, 4 bands | mean, 4 bands | largest of the 3-pair mean, 4 bands | largest, one pair, full | largest, 4 bands, voxels under 6 dB set to 0")
for T in THICK:
    s = store[T]
    if len(s["snr"]) < 100:
        continue
    row = {"a_scans": len(s["snr"]), "snr_db": round(float(10 * np.log10(np.mean(s["snr"]))), 1)}
    for k in ("max4", "mean4", "max4m", "mean4m", "max1", "mean1", "max1m", "max4_masked"):
        v = np.array(s[k], float)
        row[k] = [round(float(v.mean()), 4), round(float(v.std(axis=0).mean() if v.ndim > 1 else v.std()), 4)]
    SL[T] = row
    print(f"  {T:4d} um  {row['a_scans']:6d}  {row['snr_db']:5.1f} | {row['max4'][0]:.3f} +- {row['max4'][1]:.3f} | {row['mean4'][0]:.3f} +- {row['mean4'][1]:.3f} | {row['max4m'][0]:.3f} +- {row['max4m'][1]:.3f} | {row['max1'][0]:.3f} +- {row['max1'][1]:.3f} | {row['max4_masked'][0]:.3f} +- {row['max4_masked'][1]:.3f}")
res["slabs_avascular_core"] = SL
# the same on synthetic static tissue of one level (10 dB, field correlation 0.9): what speckle and noise alone give
synslab = {}
blocks = []
for rep in range(4):
    sp = np.full((o.NX, o.NZ), 10.0)
    tt = o.synth_place(rng, sp, np.zeros_like(sp), 1.0, 1.34, static_rho=0.9)
    b4 = [o.split(tt[r], f4) for r in range(4)]
    blocks.append(np.stack([o.amp_decorrelation(b4[p], b4[p + 1]) for p in range(3)]))
blk = np.concatenate(blocks, axis=1)                                      # (3 pairs, A-scans, rows)
for T in THICK + (200,):
    n = int(round(T / UM)); v = blk[:, ::2, 60:60 + n]
    synslab[T] = {"max4": [round(float(v.max(axis=2).mean()), 4), round(float(v.max(axis=2).std(axis=1).mean()), 4)], "mean4": [round(float(v.mean(axis=2).mean()), 4), round(float(v.mean(axis=2).std(axis=1).mean()), 4)],
                  "max4m": [round(float(v.mean(axis=0).max(axis=1).mean()), 4), round(float(v.mean(axis=0).max(axis=1).std()), 4)]}
res["slabs_synthetic_10dB_rho_0.9"] = synslab
print("  synthetic static tissue, 10 dB, field correlation 0.9: thickness: largest of one pair (level, grain); mean; largest of the 3-pair mean")
for T, r in synslab.items():
    print(f"  {T:4d} um | {r['max4'][0]:.3f} +- {r['max4'][1]:.3f} | {r['mean4'][0]:.3f} +- {r['mean4'][1]:.3f} | {r['max4m'][0]:.3f} +- {r['max4m'][1]:.3f}")
Ts = [T for T in THICK if T in SL]
fit = {}
for k in ("max4", "max4m", "mean4", "max1"):
    lev = np.array([SL[T][k][0] for T in Ts]); gr = np.array([SL[T][k][1] for T in Ts])
    pl = np.polyfit(Ts, lev, 1); pg = np.polyfit(Ts, gr, 1)
    fit[k] = {"level_per_um_relative_to_20um": round(float(pl[0] / lev[0]), 5), "grain_per_um_relative_to_20um": round(float(pg[0] / gr[0]), 5), "level_20_to_last": [float(lev[0]), float(lev[-1])], "grain_20_to_last": [float(gr[0]), float(gr[-1])]}
res["slab_growth_fits"] = fit
print("growth with thickness, straight line, as a share of the value at 20 um per um:", fit)
json.dump(res, open(out, "w"), indent=1)

fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
for name, rows, stl in (("avascular core (static by anatomy)", local["Fn"], "ko-"), ("ellipsoid band under the capillary bed", local["En"], "rs-"), ("synthetic static tissue, unchanged speckle (noise alone)", synl[1.0], "b--"),
                        ("synthetic, field correlation 0.94 between repeats", synl[0.94], "g--"), ("synthetic, 0.85", synl[0.85], "c--")):
    xx = [r["snr_db"] for r in rows if r]
    ax[0].plot(xx, [r["d1"] for r in rows if r], stl, ms=3, label=name); ax[1].plot(xx, [r["d4"] for r in rows if r], stl, ms=3, label=name)
ax[0].set_title("static voxels: amplitude decorrelation of one pair, full spectrum"); ax[1].set_title("the same, 4 bands")
for a_ in ax[:2]:
    a_.set_xlabel("local mean signal over noise, dB (neighbouring places)"); a_.set_yscale("log"); a_.legend(fontsize=7); a_.axhline(0.2146, color="0.6", lw=0.5)
for k, lab, stl in (("max4", "largest, one pair, 4 bands", "ko-"), ("max4m", "largest of the 3-pair mean", "rs-"), ("mean4", "mean over the slab, one pair", "b^-"), ("max4_masked", "largest, voxels under 6 dB set to 0", "gv-")):
    ax[2].errorbar(Ts, [SL[T][k][0] for T in Ts], yerr=[SL[T][k][1] for T in Ts], fmt=stl, ms=3, capsize=2, label=lab)
ax[2].plot(list(synslab), [synslab[T]["max4"][0] for T in synslab], "k:", label="synthetic 10 dB: largest, one pair")
ax[2].set_title("slab of static tissue (avascular core): level, bars: grain (SD over A-scans)"); ax[2].set_xlabel("thickness of the slab, um in tissue"); ax[2].legend(fontsize=7)
plt.tight_layout(); plt.savefig(sheet, dpi=75)

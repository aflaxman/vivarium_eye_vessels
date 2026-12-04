"""Planted answers for the tools of octlib, on synthetic complex places. Every check prints what was planted,
what came back and PASS or FAIL; the results go to OUT.json.
    python -I test_synth.py OUT.json
T1 speckle of known size: the autocorrelation returns the planted axial and lateral correlation.
T2 speckle of known statistics: moving blood alone, and static tissue with moving blood, through the estimators.
T3 static tissue at a known signal-to-noise ratio: the estimate against the value of independent draws.
T4 a known bulk shift and bulk phase: registration and phase alignment return them.
T5 the phase alignment on a retina like this one: thin bright band, thick dim layers, static speckle that changes.
"""
import json, sys
import numpy as np
import octlib as o

rng = np.random.default_rng(31203)
res, ok_all = {}, True
NX, NZ = o.NX, o.NZ


def check(name, planted, got, tol, rel=False):
    global ok_all
    planted, got = np.asarray(planted, float), np.asarray(got, float)
    err = np.max(np.abs(got - planted) / (np.abs(planted) if rel else 1.0))
    ok = bool(err <= tol)
    ok_all &= ok
    res[name] = {"planted": planted.round(4).tolist(), "got": got.round(4).tolist(), "tolerance": tol, "relative": rel, "pass": ok}
    print(f"{'PASS' if ok else 'FAIL'}  {name}: planted {np.round(planted, 4).tolist()}  got {np.round(got, 4).tolist()}  (tolerance {tol}{' relative' if rel else ''})")


ones, zeros = np.ones((NX, NZ)), np.zeros((NX, NZ))

# T1 ------------------------------------------------------------------------------------------------
w0 = 1.3
t = o.synth_place(rng, 100 * ones, zeros, noise_power=1.0, w0_px=w0, nrep=1)[0]
mask = np.ones((NX, NZ), bool)
gz = o.complex_autocorr(t, mask, 1, range(1, 7), noise_power=0.0)      # the noise has the signal's correlation along depth
gx = o.complex_autocorr(t, mask, 0, range(1, 4), noise_power=1.0)
sig_p = o.SPEC_FWHM_AMP / 2.3548 / np.sqrt(2)
check("T1 axial field correlation at lags 1-6 (Gaussian spectrum)", np.exp(-2 * np.pi ** 2 * sig_p ** 2 * np.arange(1, 7) ** 2 / NZ ** 2), gz, 0.02)
check("T1 lateral field correlation at lags 1-3 (w0 1.3 px)", np.exp(-np.arange(1, 4) ** 2 / w0 ** 2), gx, 0.02)
check("T1 axial FWHM of the field correlation, samples", 2 * np.sqrt(np.log(2) / (2 * np.pi ** 2 * sig_p ** 2 / NZ ** 2)), o.fwhm_of_decay(range(1, 7), gz), 0.1)

# T2 ------------------------------------------------------------------------------------------------
# (a) the estimator itself on independent draws (no instrument): planted values are analytic
n = 400000
def cn(p, shape): return np.sqrt(p) * o.white(rng, shape)
a1, a2 = np.abs(cn(1, (1, n))), np.abs(cn(1, (1, n)))
d = o.amp_decorrelation(a1, a2)
check("T2a pure flow, one band: mean of the amplitude decorrelation (1 - pi/4)", 1 - np.pi / 4, d.mean(), 0.003)
check("T2a pure flow, one band: CV (analytic 1.0396)", np.sqrt(1 - np.pi / 2 + 2 / 3 - (1 - np.pi / 4) ** 2) / (1 - np.pi / 4), d.std() / d.mean(), 0.01)
u = o.amp_ratio(a1[0], a2[0])
check("T2a pure flow: mean of the intensity ratio estimate 1 - u^2 (2 - 2 ln 2)", 2 - 2 * np.log(2), o.ratio_from_u(u).mean(), 0.003)
check("T2a largest difference between d_from_u(u) and the amplitude decorrelation (planted 0)", 0.0, np.abs(d - o.d_from_u(u)).max(), 1e-5)
a1, a2 = np.abs(cn(1, (4, n))), np.abs(cn(1, (4, n)))
d = o.amp_decorrelation(a1, a2)
check("T2a pure flow, four independent bands: CV (1.0396 / 2)", 0.5198, d.std() / d.mean(), 0.006)
s = cn(1, (4, n)); a1, a2 = np.abs(s + cn(0.5, (4, n))), np.abs(s + cn(0.5, (4, n)))
d = o.amp_decorrelation(a1, a2)
check("T2a static power twice the moving, four independent bands: CV (verification's Monte Carlo 0.603)", 0.603, d.std() / d.mean(), 0.01)
c1, c2 = cn(1, n), cn(1, n)
check("T2a pure flow: mean of the complex decorrelation |dC|^2 / (|C1|^2 + |C2|^2)", 1.0, o.complex_decorrelation(c1, c2).mean(), 0.01)
check("T2a pure flow: CV of |C2 - C1| (Rayleigh, 0.5227)", 0.5227, o.complex_difference(c1, c2).std() / o.complex_difference(c1, c2).mean(), 0.005)

# (b) through the instrument: moving blood everywhere, no noise; bands of octlib
t = o.synth_place(rng, zeros, ones, noise_power=0.0, w0_px=w0, nrep=2)
out_b = {}
for m in (1, 4, 11):
    f = o.band_filters(m)
    d = o.amp_decorrelation(o.split(t[0], f), o.split(t[1], f))
    out_b[m] = (float(d.mean()), float(d.std() / d.mean()))
check("T2b pure flow through the instrument, full spectrum: mean, CV", [1 - np.pi / 4, 1.0396], out_b[1], 0.01)
res["T2b effective number of independent bands (1.0396 / CV)^2"] = {m: round((1.0396 / out_b[m][1]) ** 2, 2) for m in (4, 11)}
res["T2b mean, CV by bands"] = {m: [round(v, 4) for v in out_b[m]] for m in out_b}
print("      bands of octlib on pure flow: mean, CV:", res["T2b mean, CV by bands"], " effective independent bands:", res["T2b effective number of independent bands (1.0396 / CV)^2"])
check("T2b pure flow, 4 and 11 bands: mean stays 1 - pi/4", [1 - np.pi / 4] * 2, [out_b[4][0], out_b[11][0]], 0.01)
# axial resolution of a band tomogram: FWHM of the field correlation, against the full spectrum
f4 = o.band_filters(4)
band = np.fft.ifft(np.fft.fft(t[0], axis=-1) * f4[1], axis=-1)
gzb = o.complex_autocorr(band, mask, 1, range(1, 40))
res["T2b axial FWHM of the field correlation: full spectrum, one band of four (samples)"] = [round(o.fwhm_of_decay(range(1, 7), o.complex_autocorr(t[0], mask, 1, range(1, 7))), 2), round(o.fwhm_of_decay(range(1, 40), gzb), 2)]
print("      axial FWHM of the field correlation, full spectrum and one band:", res["T2b axial FWHM of the field correlation: full spectrum, one band of four (samples)"])

# T3 ------------------------------------------------------------------------------------------------
for snr_db in (0, 5, 10, 15, 20, 30):
    snr = 10 ** (snr_db / 10)
    t = o.synth_place(rng, snr * ones, zeros, noise_power=1.0, w0_px=w0, nrep=2)
    d_pipe = o.amp_decorrelation(np.abs(t[0])[None], np.abs(t[1])[None]).mean()
    s = cn(snr, n); d_ref = o.amp_decorrelation(np.abs(s + cn(1, n))[None], np.abs(s + cn(1, n))[None]).mean()
    check(f"T3 static tissue at {snr_db} dB: mean amplitude decorrelation, instrument against independent draws", d_ref, d_pipe, 0.004)
    dc = o.complex_difference(t[0], t[1]) ** 2
    check(f"T3 static tissue at {snr_db} dB: mean |dC|^2 over mean (|C1|^2 + |C2|^2) = 1 / (1 + SNR)", 1 / (1 + snr), dc.mean() / (np.abs(t[0]) ** 2 + np.abs(t[1]) ** 2).mean(), 0.01)

# T4 ------------------------------------------------------------------------------------------------
layers = np.ones(NZ) * 1e-3
layers[60:200] = 30 * (1 + 0.8 * np.sin(np.arange(140) / 9.0)); layers[200:230] = 300; layers[230:] = 60
static = np.tile(layers, (NX, 1)) * (1 + 0.3 * np.sin(np.arange(NX) / 25.0))[:, None]
plant_shift = [(0.0, 0), (0.37, 0), (-0.8, 1), (1.6, -1)]
plant_phase = [(rng.uniform(-np.pi, np.pi, NX), rng.normal(0, 0.01, NX)) for _ in range(4)]
plant_phase[0] = (np.zeros(NX), np.zeros(NX))
both = np.stack([o.synth_place(rng, static * g, zeros, 1.0, w0, shifts=plant_shift, phases=plant_phase, static_field=sf)
                 for g, sf in zip((1.0, 0.45), (o.white(rng, (NX, NZ)), o.white(rng, (NX, NZ))))])
reg, shifts = o.register_place(both)
check("T4 axial shifts of repeats 1-3 (samples)", [p[0] for p in plant_shift[1:]], shifts[:, 0], 0.05)
check("T4 lateral shifts of repeats 1-3 (A-lines)", [p[1] for p in plant_shift[1:]], shifts[:, 1], 0.0)
al, par = o.phase_align(reg, noise=2.0)
# planted phase of repeat r against r-1 at the registered positions: differences of the planted offsets and slopes
# (offsets refer to z = 0 of the shifted frame; compare the slopes, and the residual after alignment)
core = slice(5, NX - 5)
for r in (1, 2, 3):
    # repeat r - 1 is already aligned when r is compared with it, so the step returns the planted phase of r
    want = np.roll(plant_phase[r][1], -plant_shift[r][1])
    got = par[r - 1, 1]
    check(f"T4 phase slope of repeat {r}: RMS difference of returned and planted per A-line, rad per sample (planted SD 0.01)", 0.0, np.sqrt(np.mean((got - want)[core] ** 2)), 0.0015)
bright = (np.abs(al[0, 0]) ** 2 > 50)
resid = np.angle((al[0, 1:] * np.conj(al[0, :-1]))[:, bright])
snr_b = (np.abs(al[0, 0]) ** 2)[bright].mean() - 1
check("T4 after alignment: complex decorrelation of bright static voxels = 1 / (1 + SNR) of those voxels", 1 / (1 + snr_b),
      (o.complex_difference(al[0, 0], al[0, 1]) ** 2)[bright].mean() / ((np.abs(al[0, 0]) ** 2 + np.abs(al[0, 1]) ** 2)[bright]).mean(), 0.003)
check("T4 without alignment the same quantity is near 1 (phases random)", 1.0,
      (o.complex_difference(reg[0, 0], reg[0, 1]) ** 2)[bright].mean() / ((np.abs(reg[0, 0]) ** 2 + np.abs(reg[0, 1]) ** 2)[bright]).mean(), 0.15)
d_reg = o.amp_decorrelation(np.abs(reg[0, 0])[None], np.abs(reg[0, 3])[None])[bright].mean()
d_raw = o.amp_decorrelation(np.abs(both[0, 0])[None], np.abs(both[0, 3])[None])[bright].mean()
res["T4 amplitude decorrelation of bright static voxels, repeat 0 against 3: before and after registration"] = [round(float(d_raw), 4), round(float(d_reg), 4)]
print("      amplitude decorrelation of bright static voxels, repeats 0 and 3 (shift 1.6 samples, 1 A-line): before", round(float(d_raw), 4), "after", round(float(d_reg), 4))
# T5 ------------------------------------------------------------------------------------------------
# The retina as it is in this volume: dim thick inner layers (10 dB), a thin bright outer band (30 dB), static
# speckle that keeps a field correlation of 0.89 from repeat to repeat, phase slopes of SD 0.06 rad per sample.
layers = np.ones(NZ) * 1e-3
layers[110:200] = 5.0; layers[200:240] = 1000.0
static = np.tile(layers, (NX, 1))
chor = np.zeros(NZ); chor[240:] = 300.0                      # the choroid: bright, all flow
moving = np.tile(chor, (NX, 1))
plant_phase = [(rng.uniform(-np.pi, np.pi, NX), rng.normal(0, 0.06, NX)) for _ in range(4)]
plant_phase[0] = (np.zeros(NX), np.zeros(NX))
sf = o.white(rng, (NX, NZ)); rho = 0.89
both = []
for gch in (1.0, 0.45):
    st_state = np.random.default_rng(77)       # the same change of the scatterers in both channels
    both.append(o.synth_place(st_state, static * gch, moving * gch, 1.0, w0, phases=plant_phase, static_field=sf, static_rho=rho))
both = np.stack(both)
def cd_rows(al, rows):
    num = (np.abs(al[0, 1][:, rows] - al[0, 0][:, rows]) ** 2).sum() - 2 * 1.0 * al[0, 0][:, rows].size
    den = (np.abs(al[0, 1][:, rows]) ** 2 + np.abs(al[0, 0][:, rows]) ** 2).sum() - 2 * 1.0 * al[0, 0][:, rows].size
    return num / den
al, par = o.phase_align(both, noise=2.0, zmax=np.full(NX, 243))
for name, rows in (("thin dim inner layers (7 dB), 25 to 85 samples above the bright band", slice(115, 175)), ("bright band", slice(205, 235))):
    check(f"T5 complex decorrelation of static tissue with the noise taken off, {name} (planted 1 - 0.89)", 1 - rho, cd_rows(al, rows), 0.03)
check("T5 phase slope of repeat 1: RMS error per A-line, rad per sample (planted SD 0.06)", 0.0, np.sqrt(np.mean((par[0, 1] - plant_phase[1][1]) ** 2)), 0.01)
al_all, _ = o.phase_align(both, noise=2.0)
res["T5 the same in the inner layers when the choroid is left in the fit (the fault that was found)"] = round(float(cd_rows(al_all, slice(115, 175))), 3)
print("      the same in the inner layers when the choroid is left in the fit:", res["T5 the same in the inner layers when the choroid is left in the fit (the fault that was found)"])
res["all_pass"] = bool(ok_all)
json.dump(res, open(sys.argv[1], "w"), indent=1)
print("ALL PASS" if ok_all else "SOME FAILED")

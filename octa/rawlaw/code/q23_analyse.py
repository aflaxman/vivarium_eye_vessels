"""Q2 (looks of a lumen by its height) and Q3 (under a vessel), from the depth profiles of q1_pass.py (wide
vessels) and q2_cap_pass.py (capillaries). First the measures on planted cases.
    python -I q23_analyse.py Q1_SAMPLES.npz CAP_PROFILES.npz OUT.json SHEETDIR
"""
import sys, json
import numpy as np
import octlib as o
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, capsrc, out, sheets = sys.argv[1:5]
UM = 1.74                      # um of tissue per depth sample (2.4 um in air, n = 1.38)
rng = np.random.default_rng(11)
res = {}


def neff(xa, xb):
    """Independent values in a stretch of depth: xa, xb (A-scans, rows) are two independent looks of the same
    voxels. Variance of one value (half the mean squared difference) over the variance of the mean along depth."""
    d = xa - xb
    return float((d ** 2).mean() / (d.mean(axis=1) ** 2).mean())


def autocorr(xa, xb, maxlag):
    d = xa - xb
    v = (d ** 2).mean()
    return np.array([1.0] + [float((d[:, :-k] * d[:, k:]).mean() / v) for k in range(1, maxlag + 1)])


def corr_length(rho):
    """1 + 2 sum of the correlation over the lags up to its first value under 0.02 (samples per independent value)."""
    s = 1.0
    for r in rho[1:]:
        if r < 0.02:
            break
        s += 2 * r
    return float(s)


def max_gain(x, single):
    """Mean of the largest value of a stretch over the mean of a single value, and the number of independent draws
    from the single-value sample `single` whose largest value has the same mean."""
    g = float(x.max(axis=1).mean() / single.mean())
    srt = np.sort(single); u = (np.arange(len(srt)) + 0.5) / len(srt)
    ns = np.concatenate([np.arange(1, 10, 0.25), np.arange(10, 81, 1.0)])
    gains = np.array([np.trapezoid(srt * n * u ** (n - 1), u) / single.mean() for n in ns])
    return g, float(np.interp(g, gains, ns))


# ------------------------------------------------------------------ planted cases for the measures
print("PLANTED")
x1, x2 = rng.standard_normal((4000, 30)), rng.standard_normal((4000, 30))
res["planted_neff_independent_30"] = round(neff(x1, x2), 2)
def ar(rho, shape):
    e = rng.standard_normal(shape); x = np.empty(shape); x[:, 0] = e[:, 0]
    for i in range(1, shape[1]):
        x[:, i] = rho * x[:, i - 1] + np.sqrt(1 - rho * rho) * e[:, i]
    return x
a1, a2 = ar(0.6, (20000, 30)), ar(0.6, (20000, 30))
want = 30 / (1 + 2 * sum((1 - k / 30) * 0.6 ** k for k in range(1, 30)))
res["planted_neff_ar_0.6_30"] = [round(want, 2), round(neff(a1, a2), 2)]
rho = autocorr(a1, a2, 6)
res["planted_autocorr_ar_0.6"] = rho.round(3).tolist()
res["planted_corr_length_ar_0.6"] = [round((1 + 0.6) / (1 - 0.6), 2), round(corr_length(autocorr(a1, a2, 25)), 2)]
e = rng.exponential(1.0, (20000, 8)); g, n = max_gain(e, rng.exponential(1.0, 200000))
res["planted_max_gain_8_independent_exponentials"] = [round(sum(1 / k for k in range(1, 9)), 3), round(g, 3), round(n, 2)]
print("  independent values in 30 independent rows: planted 30, got", res["planted_neff_independent_30"])
print("  in 30 rows of an AR(1) series with 0.6: planted, got", res["planted_neff_ar_0.6_30"], "; autocorrelation (0.6^k):", res["planted_autocorr_ar_0.6"], "; correlation length planted, got", res["planted_corr_length_ar_0.6"])
print("  largest of 8 independent exponentials over the mean: planted 2.718, got, and the number of draws read back:", res["planted_max_gain_8_independent_exponentials"])
# a synthetic lumen of known height with flow in static tissue, through the instrument and the estimators
f4 = o.band_filters(4)
syn = {}
for h in (4, 12, 30):
    xa1, xb1, xa4, xb4 = [], [], [], []
    for rep in range(6):
        stat = np.full((o.NX, o.NZ), 30.0); mov = np.zeros((o.NX, o.NZ)); stat[:, 100:100 + h] = 0.0; mov[:, 100:100 + h] = 30.0
        t = o.synth_place(rng, stat, mov, 1.0, 1.34)
        amp = np.abs(t); b = [o.split(t[r], f4) for r in range(4)]
        d1a, d1b = o.d_from_u(o.amp_ratio(amp[0], amp[1])), o.d_from_u(o.amp_ratio(amp[2], amp[3]))
        d4a, d4b = o.amp_decorrelation(b[0], b[1]), o.amp_decorrelation(b[2], b[3])
        sl = slice(80, 160)
        xa1.append(d1a[::3, sl]); xb1.append(d1b[::3, sl]); xa4.append(d4a[::3, sl]); xb4.append(d4b[::3, sl])
    xa1, xb1, xa4, xb4 = map(np.concatenate, (xa1, xb1, xa4, xb4))
    m1 = 0.5 * (xa1 + xb1).mean(axis=0); m4 = 0.5 * (xa4 + xb4).mean(axis=0)
    def width(m, base, top):
        above = np.nonzero(m - base > 0.5 * (top - base))[0]
        return int(above.max() - above.min() + 1)
    lum = slice(20, 20 + h)
    syn[h] = {"height_planted_samples": h, "width_at_half_height_d1": width(m1, m1[:10].mean(), m1[20:20 + h].max()), "width_at_half_height_d4": width(m4, m4[:10].mean(), m4[20:20 + h].max()),
              "plateau_d1": round(float(m1[20:20 + h].max()), 4), "plateau_d4": round(float(m4[20:20 + h].max()), 4),
              "independent_values_in_the_lumen_d1": round(neff(xa1[:, lum], xb1[:, lum]), 2), "independent_values_in_the_lumen_d4": round(neff(xa4[:, lum], xb4[:, lum]), 2)}
    if h == 30:
        r1 = autocorr(xa1[:, lum], xb1[:, lum], 12); r4 = autocorr(xa4[:, lum], xb4[:, lum], 25)
        syn["autocorr_d1_in_a_30_sample_lumen"] = r1.round(3).tolist(); syn["corr_length_d1"] = round(corr_length(r1), 2)
        syn["autocorr_d4_in_a_30_sample_lumen"] = r4.round(3).tolist(); syn["corr_length_d4"] = round(corr_length(r4), 2)
    print(f"  synthetic lumen of {h} samples:", syn[h])
print("  synthetic 30-sample lumen: correlation of the full-spectrum look along depth", syn["autocorr_d1_in_a_30_sample_lumen"][:8], "-> samples per independent value", syn["corr_length_d1"], "; 4 bands", syn["corr_length_d4"])
res["synthetic_lumen"] = syn

# ------------------------------------------------------------------ wide vessels
d = np.load(src)
rows = list(d["prof_rows"]); ri = {r: i for i, r in enumerate(rows)}
P = d["profiles"]; M = d["prof_meta"]; off = d["prof_offsets"]
mc = {c: i for i, c in enumerate(d["prof_meta_cols"])}
cal = M[:, mc["calibre"]]; on_ridge = M[:, mc["ridge"]] > 0
z0 = int(np.nonzero(off == 0)[0][0])
print("\nWIDE VESSELS: profiles", P.shape, "; on the axis (ridge):", int(on_ridge.sum()))
BINS = ((15, 25), (25, 35), (35, 45), (45, 60))
g = lambda name: P[:, ri[name], :]
d1m = (g("d1_01") + g("d1_12") + g("d1_23")) / 3; d4m = (g("d4_01") + g("d4_12") + g("d4_23")) / 3
flowpow = (g("cdiff_01") ** 2 + g("cdiff_12") ** 2 + g("cdiff_23") ** 2) / 3 / 2 - 1.0        # |dC|^2 / 2N - 1: moving power in units of the noise
own = (10 ** (g("own_db_01") / 10) + 10 ** (g("own_db_12") / 10) + 10 ** (g("own_db_23") / 10)) / 3 - 1.0   # signal over noise
W = {}
fig, ax = plt.subplots(2, 3, figsize=(17, 9))
single_d1 = np.concatenate([g("d1_01")[:, z0 + 3:z0 + 10].ravel(), g("d1_23")[:, z0 + 3:z0 + 10].ravel()])
single_d4 = np.concatenate([g("d4_01")[:, z0 + 3:z0 + 10].ravel(), g("d4_23")[:, z0 + 3:z0 + 10].ravel()])
for (lo, hi), colr in zip(BINS, ("tab:blue", "tab:green", "tab:orange", "tab:red")):
    sel = (cal >= lo) & (cal < hi) & on_ridge
    if sel.sum() < 30:
        sel = (cal >= lo) & (cal < hi)
    h_um = float(np.median(cal[sel])); h = int(round(h_um / UM))
    row = {"a_scans": int(sel.sum()), "median_calibre_um": round(h_um, 1), "lumen_height_samples_if_round": h}
    m1, m4, mf, mo = d1m[sel].mean(axis=0), d4m[sel].mean(axis=0), flowpow[sel].mean(axis=0), own[sel].mean(axis=0)
    # extent of the flow signal from the top: where the mean is above half of its largest value under the top
    for name, mm in (("d1", m1), ("d4", m4), ("moving_power", mf)):
        base = mm[:6].mean(); top = mm[z0:z0 + max(h, 6)].max()
        above = np.nonzero(mm[z0 - 6:] - base > 0.5 * (top - base))[0]
        # first run of rows above half height
        first = above[0]; last = first
        for a_ in above[1:]:
            if a_ == last + 1:
                last = a_
            else:
                break
        row[f"extent_at_half_height_um_{name}"] = round(float((last - first + 1) * UM), 1)
        row[f"plateau_{name}"] = round(float(top), 4)
        row[f"at_lumen_bottom_plus_20um_{name}"] = round(float(mm[z0 + h + 12]), 4)
        row[f"at_lumen_bottom_plus_60um_{name}"] = round(float(mm[z0 + h + 35]), 4)
        row[f"at_lumen_bottom_plus_100um_{name}"] = round(float(mm[min(z0 + h + 58, len(mm) - 1)]), 4)
    row["signal_over_noise_in_lumen_top_third"] = round(float(mo[z0 + 1:z0 + max(h // 3, 2) + 1].mean()), 1)
    row["signal_over_noise_at_lumen_bottom"] = round(float(mo[z0 + h - 2:z0 + h + 1].mean()), 1)
    row["signal_over_noise_20um_under"] = round(float(mo[z0 + h + 9:z0 + h + 15].mean()), 1)
    # independent values in the lumen (rows 1 .. h from the top), and in stretches from the top
    xa1, xb1, xa4, xb4 = g("d1_01")[sel], g("d1_23")[sel], g("d4_01")[sel], g("d4_23")[sel]
    xac, xbc = g("cdiff_01")[sel], g("cdiff_23")[sel]
    lum = slice(z0 + 1, z0 + 1 + h)
    row["independent_values_in_lumen_d1"] = round(neff(xa1[:, lum], xb1[:, lum]), 2); row["independent_values_in_lumen_d4"] = round(neff(xa4[:, lum], xb4[:, lum]), 2)
    row["independent_values_in_lumen_complex_difference"] = round(neff(xac[:, lum], xbc[:, lum]), 2)
    row["by_stretch_from_top_d1"] = {f"{int(round(L * UM))}um": round(neff(xa1[:, z0 + 1:z0 + 1 + L], xb1[:, z0 + 1:z0 + 1 + L]), 2) for L in (3, 6, 12, 23, 46, 92)}
    row["by_stretch_from_top_d4"] = {f"{int(round(L * UM))}um": round(neff(xa4[:, z0 + 1:z0 + 1 + L], xb4[:, z0 + 1:z0 + 1 + L]), 2) for L in (3, 6, 12, 23, 46, 92)}
    g1, n1 = max_gain(np.concatenate([xa1[:, lum], xb1[:, lum]]), single_d1); g4, n4 = max_gain(np.concatenate([xa4[:, lum], xb4[:, lum]]), single_d4)
    row["largest_in_lumen_over_single_mean_d1"] = round(g1, 3); row["draws_with_that_largest_d1"] = round(n1, 2)
    row["largest_in_lumen_over_single_mean_d4"] = round(g4, 3); row["draws_with_that_largest_d4"] = round(n4, 2)
    W[f"{lo}-{hi}um"] = row
    print(f"  calibre {lo}-{hi} um:", row)
    zum = off * UM
    ax[0, 0].plot(zum, m1, color=colr, label=f"{lo}-{hi} um (n {int(sel.sum())})"); ax[0, 1].plot(zum, m4, color=colr); ax[0, 2].plot(zum, 10 * np.log10(np.maximum(mf, 1e-2)), color=colr)
    ax[1, 0].plot(zum, 10 * np.log10(np.maximum(mo, 1e-2)), color=colr)
    for a_ in (ax[0, 0], ax[0, 1], ax[0, 2], ax[1, 0]):
        a_.axvline(h_um, color=colr, ls=":", lw=0.8)
# correlation of the look along depth, in the lumen of vessels of 35 um and more and in the tail under them
big = (cal >= 35)
h35 = int(round(35 / UM))
lum = slice(z0 + 2, z0 + h35)
tail = slice(z0 + 45, z0 + 95)
AC = {}
for name in ("d1", "d4", "d11", "cdiff"):
    ra = autocorr(g(f"{name}_01")[big][:, lum], g(f"{name}_23")[big][:, lum], 14)
    rt = autocorr(g(f"{name}_01")[big][:, tail], g(f"{name}_23")[big][:, tail], 30)
    AC[name] = {"lumen": ra.round(3).tolist(), "samples_per_independent_value_lumen": round(corr_length(ra), 2), "um_per_independent_value_lumen": round(corr_length(ra) * UM, 1),
                "tail_80_to_165um_under_top": rt.round(3).tolist()[:15], "samples_per_independent_value_tail": round(corr_length(rt), 2), "um_per_independent_value_tail": round(corr_length(rt) * UM, 1)}
    print(f"  correlation of the look along depth, {name}: lumen {ra.round(2).tolist()[:9]} -> {AC[name]['um_per_independent_value_lumen']} um per independent value; tail -> {AC[name]['um_per_independent_value_tail']} um")
    ax[1, 1].plot(np.arange(len(ra)) * UM, ra, label=f"{name}, lumen"); ax[1, 1].plot(np.arange(15) * UM, rt[:15], ls="--", label=f"{name}, tail")
res["wide_vessels"] = W; res["wide_depth_correlation"] = AC

# Q3: is the tail the lumen's fluctuation seen again?  per A-scan: mean over the lumen and over stretches below, pairs 01 and 23
T3 = {}
for name in ("d1", "d4", "cdiff"):
    a, b = g(f"{name}_01")[big], g(f"{name}_23")[big]
    hs = np.round(cal[big] / UM).astype(int)
    lum_a = np.array([a[i, z0 + 1:z0 + 1 + hs[i]].mean() for i in range(len(hs))]); lum_b = np.array([b[i, z0 + 1:z0 + 1 + hs[i]].mean() for i in range(len(hs))])
    up_a = np.array([a[i, z0 + 1:z0 + 1 + hs[i] // 2].mean() for i in range(len(hs))]); up_b = np.array([b[i, z0 + 1:z0 + 1 + hs[i] // 2].mean() for i in range(len(hs))])
    lo_a = np.array([a[i, z0 + 1 + hs[i] // 2:z0 + 1 + hs[i]].mean() for i in range(len(hs))]); lo_b = np.array([b[i, z0 + 1 + hs[i] // 2:z0 + 1 + hs[i]].mean() for i in range(len(hs))])
    row = {"upper_half_of_lumen_with_lower_half": round(float(np.corrcoef(up_a - up_b, lo_a - lo_b)[0, 1]), 3)}
    for lab, (s0, s1) in (("10_to_30um_under_lumen", (6, 17)), ("40_to_80um_under", (23, 46)), ("90_to_150um_under", (52, 86))):
        ta = np.array([a[i, z0 + 1 + hs[i] + s0:z0 + 1 + hs[i] + s1].mean() for i in range(len(hs))]); tb = np.array([b[i, z0 + 1 + hs[i] + s0:z0 + 1 + hs[i] + s1].mean() for i in range(len(hs))])
        row["lumen_with_" + lab] = round(float(np.corrcoef(lum_a - lum_b, ta - tb)[0, 1]), 3)
    T3[name] = row
    print(f"  Q3, correlation over A-scans of the pair-to-pair change (01 minus 23), {name}:", row)
res["tail_correlation_with_lumen"] = T3
ax[0, 0].set_title("amplitude decorrelation, full spectrum (mean of 3 pairs)"); ax[0, 1].set_title("the same, 4 bands"); ax[0, 2].set_title("moving power |dC|^2 / 2N - 1, dB over the noise")
ax[1, 0].set_title("signal over noise, dB (structure: the shadow)"); ax[1, 1].set_title("correlation of one look along depth (two independent pairs)")
for a_ in (ax[0, 0], ax[0, 1], ax[0, 2], ax[1, 0]):
    a_.set_xlabel("depth under the top of the lumen, um in tissue (dotted: the calibre)"); a_.axvline(0, color="k", lw=0.5)
ax[1, 1].set_xlabel("lag along depth, um"); ax[1, 1].legend(fontsize=7); ax[0, 0].legend(fontsize=8)

# ------------------------------------------------------------------ capillaries
c = np.load(capsrc)
crow = {r: i for i, r in enumerate(c["rows"])}; coff = c["offsets"]; c0 = int(np.nonzero(coff == 0)[0][0])
cap, stat = c["cap"], c["static"]
print("\nCAPILLARIES: profiles", cap.shape, "; static control", stat.shape)
gc = lambda arr, name: arr[:, crow[name], :]
C = {"profiles": int(len(cap)), "static_profiles": int(len(stat))}
for name in ("d1", "d4"):
    mcap = (gc(cap, f"{name}_01") + gc(cap, f"{name}_12") + gc(cap, f"{name}_23")).mean(axis=0) / 3
    mst = (gc(stat, f"{name}_01") + gc(stat, f"{name}_12") + gc(stat, f"{name}_23")).mean(axis=0) / 3
    exc = mcap - mst.mean()
    pk = exc[c0 - 3:c0 + 4].max(); above = np.nonzero(exc > 0.5 * pk)[0]
    run = [a_ for a_ in above if abs(a_ - c0) <= 20]
    lo_, hi_ = c0, c0
    while lo_ - 1 in run: lo_ -= 1
    while hi_ + 1 in run: hi_ += 1
    C[name] = {"peak_mean": round(float(mcap[c0 - 3:c0 + 4].max()), 4), "static_level": round(float(mst.mean()), 4), "extent_at_half_height_samples": int(hi_ - lo_ + 1), "extent_at_half_height_um": round(float((hi_ - lo_ + 1) * UM), 1),
               "excess_10_to_25um_below_over_peak_excess": round(float(exc[c0 + 6:c0 + 15].mean() / pk), 3), "excess_30_to_70um_below_over_peak_excess": round(float(exc[c0 + 17:c0 + 41].mean() / pk), 3),
               "excess_10_to_25um_above_over_peak_excess": round(float(exc[c0 - 14:c0 - 5].mean() / pk), 3)}
    xa, xb = gc(cap, f"{name}_01"), gc(cap, f"{name}_23")
    st_ = slice(lo_, hi_ + 1)
    C[name]["independent_values_in_that_stretch"] = round(neff(xa[:, st_], xb[:, st_]), 2)
    for L in (3, 5, 9):
        sl = slice(c0 - L // 2, c0 + L // 2 + 1); C[name][f"independent_values_in_{L}_samples_about_the_centre"] = round(neff(xa[:, sl], xb[:, sl]), 2)
    single = np.concatenate([xa[:, c0], xb[:, c0]])
    gmax, nmax = max_gain(np.concatenate([xa[:, st_], xb[:, st_]]), single)
    C[name]["largest_in_stretch_over_centre_mean"] = round(gmax, 3); C[name]["draws_with_that_largest"] = round(nmax, 2)
    print(f"  {name}:", C[name])
    ax[1, 2].plot(coff * UM, mcap, label=f"{name}, capillary"); ax[1, 2].plot(coff * UM, mst, ls="--", label=f"{name}, static control")
fpc = ((gc(cap, "cdiff_01") ** 2 + gc(cap, "cdiff_12") ** 2 + gc(cap, "cdiff_23") ** 2) / 6 - 1).mean(axis=0)
fps = ((gc(stat, "cdiff_01") ** 2 + gc(stat, "cdiff_12") ** 2 + gc(stat, "cdiff_23") ** 2) / 6 - 1).mean(axis=0)
exc = fpc - fps.mean(); pk = exc[c0 - 3:c0 + 4].max(); above = np.nonzero(exc > 0.5 * pk)[0]
run = [a_ for a_ in above if abs(a_ - c0) <= 20]; lo_, hi_ = c0, c0
while lo_ - 1 in run: lo_ -= 1
while hi_ + 1 in run: hi_ += 1
C["moving_power"] = {"peak_over_noise": round(float(fpc[c0 - 3:c0 + 4].max()), 3), "static_level": round(float(fps.mean()), 3), "extent_at_half_height_um": round(float((hi_ - lo_ + 1) * UM), 1),
                     "excess_30_to_70um_below_over_peak_excess": round(float(exc[c0 + 17:c0 + 41].mean() / pk), 3)}
print("  moving power:", C["moving_power"])
C["signal_over_noise_db_at_centre"] = round(float(np.median(gc(cap, "own_db_01")[:, c0])), 1)
res["capillaries"] = C
ax[1, 2].set_title("capillaries (centre from the neighbouring places) and static control"); ax[1, 2].set_xlabel("depth about the capillary, um in tissue"); ax[1, 2].legend(fontsize=7)
plt.suptitle("Q2 / Q3: depth profiles through wide vessels by calibre (from the en face width), the correlation of a look along depth, capillaries", fontsize=10)
plt.tight_layout(); plt.savefig(f"{sheets}/q2_q3_depth_profiles.png", dpi=75)
json.dump(res, open(out, "w"), indent=1)

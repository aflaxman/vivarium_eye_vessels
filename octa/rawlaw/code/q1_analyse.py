"""Q1: the law of one look, from the samples of q1_pass.py.
    python -I q1_analyse.py SAMPLES.npz OUT.json SHEETDIR
"""
import sys, json
import numpy as np
from scipy import stats, special, optimize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

src, out, sheets = sys.argv[1:4]
d = np.load(src)
cols = list(d["cols"]); ci = {c: i for i, c in enumerate(cols)}
T = {k[2:]: d[k] for k in d.files if k.startswith("S_")}
counts = dict(s.split(":") for s in d["counts"]); keep = dict(s.split(":") for s in d["keep"])
rng = np.random.default_rng(7)
res = {"counts_before_thinning": counts, "kept_share": keep, "samples": {k: int(len(v)) for k, v in T.items()}}
print("samples:", res["samples"])


def col(t, name):
    return T[t][:, ci[name]].astype(np.float64)


def u_from_d(dd):
    dd = np.clip(dd, 0, 1 - 1e-9)
    return (1 - np.sqrt(np.maximum(1 - (1 - dd) ** 2, 0))) / (1 - dd)


def weibull_shape(cv):
    f = lambda k: special.gamma(1 + 2 / k) / special.gamma(1 + 1 / k) ** 2 - 1 - cv * cv
    return optimize.brentq(f, 0.2, 50)


def candidates(cv, n=400000):
    """Samples of the candidate laws at mean 1 and the given CV."""
    out = {}
    sd = np.sqrt(np.log(1 + cv * cv))
    out["log-normal"] = np.exp(sd * rng.standard_normal(n) - sd * sd / 2)
    k = 1 / (cv * cv)
    out["gamma"] = rng.gamma(k, 1 / k, n)
    for P in (1, 2, 3):
        try:
            sh = weibull_shape(cv * np.sqrt(P))
            x = rng.weibull(sh, (n, P)).mean(axis=1)
            out[f"mean of {P} Weibull"] = x / x.mean()
        except ValueError:
            pass
    return out


def describe(x):
    x = np.asarray(x, float); m = x.mean(); s = x.std()
    return {"mean": round(float(m), 4), "cv": round(float(s / m), 3), "skewness": round(float(((x - m) ** 3).mean() / s ** 3), 2),
            "under_half": round(float((x < 0.5 * m).mean()), 3), "under_quarter": round(float((x < 0.25 * m).mean()), 3)}


def ks(a, b):
    return float(stats.ks_2samp(a, b).statistic)


def against_laws(x, nmax=150000):
    x = np.asarray(x, float)
    if len(x) > nmax:
        x = rng.choice(x, nmax, replace=False)
    xn = x / x.mean(); cv = xn.std()
    rows = {}
    for name, c in candidates(cv).items():
        r = describe(c); r["ks"] = round(ks(xn, c), 3); rows[name] = r
    return rows


def within(a, b):
    """Two independent looks of the same voxels: the CV of one look with the differences between voxels taken out
    (variance = half the mean squared difference), and the spread of the logarithm of their ratio."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = 0.5 * (a.mean() + b.mean())
    ok = (a > 0) & (b > 0)
    lr = np.log(a[ok] / b[ok])
    return {"cv_within": round(float(np.sqrt(0.5 * ((a - b) ** 2).mean()) / m), 3), "cv_plain": round(float(0.5 * (a.std() / a.mean() + b.std() / b.mean())), 3),
            "corr": round(float(np.corrcoef(a, b)[0, 1]), 3), "sd_log_ratio": round(float(lr.std()), 3), "beyond_factor_3": round(float((np.abs(lr) > np.log(3)).mean()), 3)}


def law_log_ratio(name_samples):
    out = {}
    for name, c in name_samples.items():
        a, b = c[: len(c) // 2], c[len(c) // 2:]
        lr = np.log(a / b)
        out[name] = {"sd_log_ratio": round(float(lr.std()), 3), "beyond_factor_3": round(float((np.abs(lr) > np.log(3)).mean()), 3)}
    return out


# ------------------------------------------------------------------ A. one look in the lumen of wide vessels
W = "Wn"
inside = (col(W, "below_top") >= 3) & (col(W, "below_top") <= np.maximum(3, 0.6 * col(W, "calibre") / 1.74 - 1)) & (col(W, "calibre") >= 25)
res["wide_lumen_voxels_used"] = int(inside.sum())
print("wide lumen voxels used (3 samples under the top to 0.6 calibre, calibre >= 25 um):", inside.sum())
est = {}
for p in ("01", "12", "23"):
    d1 = col(W, f"d1_{p}")[inside]; u = u_from_d(d1)
    cd = col(W, f"cdiff_{p}")[inside]; own = 10 ** (col(W, f"own_db_{p}")[inside] / 10)
    est[p] = {"amplitude decorrelation, full spectrum": d1, "amplitude decorrelation, 4 bands": col(W, f"d4_{p}")[inside], "amplitude decorrelation, 11 bands": col(W, f"d11_{p}")[inside],
              "intensity ratio 1 - min/max": 1 - u * u, "complex difference |C2 - C1| (over noise amplitude)": cd, "complex difference normalised |dC|^2 / (I1 + I2)": cd ** 2 / (2 * own)}
A = {}
print("\nA. ONE LOOK, lumen of wide vessels (pairs 01 and 23 pooled; 'within' from the two as independent looks of a voxel)")
for name in est["01"]:
    x = np.concatenate([est["01"][name], est["23"][name]])
    row = describe(x); row.update(within(est["01"][name], est["23"][name]))
    laws = against_laws(x)
    row["laws"] = laws; row["laws_log_ratio"] = law_log_ratio(candidates(row["cv_within"]))
    best = min(laws, key=lambda k: laws[k]["ks"]); row["nearest_law_by_ks"] = best
    A[name] = row
    print(f"  {name}: mean {row['mean']}, CV {row['cv']} (within voxel {row['cv_within']}), skew {row['skewness']}, under half {row['under_half']}, under quarter {row['under_quarter']}; log ratio SD {row['sd_log_ratio']}, beyond 3x {row['beyond_factor_3']}")
    for ln, lr in laws.items():
        print(f"      {ln:18s} skew {lr['skewness']:5.2f} under half {lr['under_half']:.3f} under quarter {lr['under_quarter']:.3f}  KS {lr['ks']:.3f}   log ratio SD {row['laws_log_ratio'][ln]['sd_log_ratio']:.3f} beyond 3x {row['laws_log_ratio'][ln]['beyond_factor_3']:.3f}")
# the law that speckle gives for pure flow, one band: 1 - 2 sqrt(t (1 - t)), t uniform
tt = rng.random(400000); pure1 = 1 - 2 * np.sqrt(tt * (1 - tt))
A["pure flow, one band, analytic"] = describe(pure1)
x = np.concatenate([est["01"]["amplitude decorrelation, full spectrum"], est["23"]["amplitude decorrelation, full spectrum"]])
A["amplitude decorrelation, full spectrum"]["ks_against_pure_flow_law_unscaled"] = round(ks(x, pure1), 3)
print("  pure flow, one band (1 - 2 sqrt(t(1-t))):", A["pure flow, one band, analytic"], " KS of the measured full-spectrum values against it, unscaled:", A["amplitude decorrelation, full spectrum"]["ks_against_pure_flow_law_unscaled"])
res["A_one_look_wide_lumen"] = A

# ------------------------------------------------------------------ B. bands, C. pairs
def cvs_pairs(t, sel, e):
    g = lambda p: col(t, f"{e}_{p}")[sel] if not e.startswith("ratio") else 1 - u_from_d(col(t, f"d1_{p}")[sel]) ** 2
    a, b, c = g("01"), g("12"), g("23")
    one = np.concatenate([a, c]); m = one.mean()
    w01_23 = within(a, c)
    r = {"mean": round(float(m), 4), "cv_one_pair": round(float(one.std() / m), 3), "cv_one_pair_within": w01_23["cv_within"],
         "cv_two_pairs_sharing_a_scan": round(float(((a + b) / 2).std() / ((a + b) / 2).mean()), 3), "cv_two_pairs_no_shared_scan": round(float(((a + c) / 2).std() / ((a + c) / 2).mean()), 3),
         "cv_three_pairs": round(float(((a + b + c) / 3).std() / ((a + b + c) / 3).mean()), 3),
         "corr_pairs_sharing_a_scan": round(float(0.5 * (np.corrcoef(a, b)[0, 1] + np.corrcoef(b, c)[0, 1])), 3), "corr_pairs_no_shared_scan": round(float(np.corrcoef(a, c)[0, 1]), 3)}
    r["cv_three_pairs_if_independent"] = round(r["cv_one_pair"] / np.sqrt(3), 3)
    # the part of the variance between voxels that all pairs share (differences of level between voxels): corr of 01 and 23
    return r


print("\nB/C. BANDS AND PAIRS, lumen of wide vessels")
BC = {}
for e, label in (("d1", "amplitude, full spectrum"), ("d4", "amplitude, 4 bands"), ("d11", "amplitude, 11 bands"), ("ratio", "intensity ratio"), ("cdiff", "complex difference")):
    BC[label] = cvs_pairs(W, inside, e)
    print(f"  {label}: {BC[label]}")
BC["effective_independent_bands_from_within_voxel_cv"] = {"4 bands": round((BC["amplitude, full spectrum"]["cv_one_pair_within"] / BC["amplitude, 4 bands"]["cv_one_pair_within"]) ** 2, 2),
                                                           "11 bands": round((BC["amplitude, full spectrum"]["cv_one_pair_within"] / BC["amplitude, 11 bands"]["cv_one_pair_within"]) ** 2, 2)}
print("  effective independent bands (ratio of squared within-voxel CVs):", BC["effective_independent_bands_from_within_voxel_cv"])
res["BC_bands_pairs_wide_lumen"] = BC

# ------------------------------------------------------------------ D. averaging over neighbouring voxels
print("\nD. AVERAGING over depth samples x A-lines, lumen of wide vessels, deep inside (>= 5 samples under the top, calibre >= 35 um), look of pair 01")
deep = (col(W, "below_top") >= 5) & (col(W, "below_top") <= 0.6 * col(W, "calibre") / 1.74 - 3) & (col(W, "calibre") >= 35)
Dd = {"voxels": int(deep.sum())}
for e in ("d1", "d4"):
    base = col(W, f"{e}_01")[deep]; row = {"1x1": round(float(base.std() / base.mean()), 3)}
    for nz, nx in ((2, 1), (3, 1), (5, 1), (1, 2), (1, 3), (3, 2), (3, 3), (5, 3)):
        v = col(W, f"{e}_w{nz}x{nx}_L0")[deep]; row[f"{nz}x{nx}"] = round(float(v.std() / v.mean()), 3)
    row["independent_values_in_window"] = {k: round((row["1x1"] / v) ** 2, 2) for k, v in row.items() if k != "1x1"}
    Dd[e] = row
    print(f"  {e}: CV by window (depth x across): {row}")
res["D_window_averaging"] = Dd

# ------------------------------------------------------------------ E. capillary voxels against wide vessels
print("\nE. CAPILLARY VOXELS")
E = {}
for cls, ctl in (("Cn", "Kn"), ("C", "K")):
    nC, nK = float(counts[cls]), float(counts[ctl])
    E[cls] = {"selected_voxels": nC, "selected_in_the_avascular_core_by_the_same_rule": nK}
# rate of selection: needs the number of candidate voxels; use the share among SNR >= 10 dB voxels from the unconditioned core class Fn
fn_ok = (col("Fn", "snr_n_db") >= 10)
rate_core = ((col("Fn", "cdn_a") >= 0.45) & (col("Fn", "cdn_b") >= 0.45) & fn_ok).sum() / max(fn_ok.sum(), 1)
E["rate_of_the_Cn_rule_in_the_core_among_voxels_of_10_dB_or_more"] = round(float(rate_core), 4)
print("  the rule of Cn picks", round(float(rate_core), 4), "of the static voxels of the avascular core (SNR >= 10 dB): its false positives")
for cls in ("Cn", "C", "Kn", "K", "Fn", "En", "Tn"):
    if len(T[cls]) < 200:
        continue
    row = {}
    for e, label in (("d1", "amplitude, full spectrum"), ("d4", "amplitude, 4 bands"), ("d11", "amplitude, 11 bands"), ("cdiff", "complex difference")):
        if cls in ("C", "K"):
            L = col(cls, "look_pair")
            x = np.where(L == 0, col(cls, f"{e}_01"), col(cls, f"{e}_23"))
            row[label] = describe(x)
        else:
            a, c = col(cls, f"{e}_01"), col(cls, f"{e}_23")
            row[label] = describe(np.concatenate([a, c])); row[label].update(within(a, c))
    row["snr_db_median"] = round(float(np.median(col(cls, "own_db_01"))), 1); row["rel_depth_median"] = round(float(np.median(col(cls, "rel"))), 2)
    E[cls + "_looks"] = row
    print(f"  {cls}: own SNR median {row['snr_db_median']} dB, relative depth {row['rel_depth_median']}")
    for label, r in row.items():
        if isinstance(r, dict):
            print(f"      {label}: {r}")
# shape of the capillary look against the wide-vessel look scaled down: KS of the values over their mean
for e, label in (("d1", "amplitude, full spectrum"), ("d4", "amplitude, 4 bands"), ("d11", "amplitude, 11 bands")):
    L = col("C", "look_pair"); xc = np.where(L == 0, col("C", f"{e}_01"), col("C", f"{e}_23"))
    xw = np.concatenate([col(W, f"{e}_01")[inside], col(W, f"{e}_23")[inside]])
    E[f"ks_capillary_against_wide_scaled_{e}"] = round(ks(xc / xc.mean(), xw / xw.mean()), 3)
    E[f"mean_capillary_over_wide_{e}"] = round(float(xc.mean() / xw.mean()), 3)
    print(f"  {label}: capillary mean over wide-lumen mean {E[f'mean_capillary_over_wide_{e}']}; KS of the two laws after scaling to mean 1: {E[f'ks_capillary_against_wide_scaled_{e}']}")
res["E_capillary"] = E

# ------------------------------------------------------------------ F. time between the repeats of a pair
print("\nF. BY THE TIME BETWEEN THE TWO REPEATS (one, two, three steps of about 5 ms): mean decorrelation")
F = {}
for cls, sel in (("Wn", inside), ("Cn", slice(None)), ("Fn", slice(None)), ("En", slice(None)), ("Tn", slice(None))):
    row = {}
    for e in ("d1", "d4"):
        row[e] = [round(float(np.mean([col(cls, f"{e}_{p}")[sel].mean() for p in ps])), 4) for ps in (("01", "12", "23"), ("02", "13"), ("03",))]
    F[cls] = row; print(f"  {cls}: {row}")
res["F_time_lag"] = F
# ------------------------------------------------------------------ G. the law of the mean of the three pairs of four repeats
print("\nG. THE MEAN OF THE THREE PAIRS OF FOUR REPEATS (they share scans), lumen of wide vessels: which law")
G = {}
def three(e):
    if e == "ratio":
        return sum(1 - u_from_d(col(W, f"d1_{p}")[inside]) ** 2 for p in ("01", "12", "23")) / 3
    if e == "ratio_amplitude":
        return sum(1 - u_from_d(col(W, f"d1_{p}")[inside]) for p in ("01", "12", "23")) / 3
    return sum(col(W, f"{e}_{p}")[inside] for p in ("01", "12", "23")) / 3
for e, label in (("d1", "amplitude decorrelation, full spectrum"), ("d4", "amplitude decorrelation, 4 bands"), ("d11", "amplitude decorrelation, 11 bands"), ("ratio", "intensity ratio 1 - min/max"),
                 ("ratio_amplitude", "amplitude ratio 1 - min/max"), ("cdiff", "complex difference |C2 - C1|")):
    x = three(e); row = describe(x); laws = against_laws(x); row["laws"] = laws; row["nearest_law_by_ks"] = min(laws, key=lambda k: laws[k]["ks"])
    G[label] = row
    print(f"  {label}: mean {row['mean']}, CV {row['cv']}, skew {row['skewness']}, under half {row['under_half']}, under quarter {row['under_quarter']}; KS: " + ", ".join(f"{k} {v['ks']:.3f}" for k, v in laws.items()))
one_ratio_amp = np.concatenate([1 - u_from_d(col(W, "d1_01")[inside]), 1 - u_from_d(col(W, "d1_23")[inside])])
G["amplitude ratio 1 - min/max, one pair"] = describe(one_ratio_amp)
print("  amplitude ratio 1 - min/max, one pair:", G["amplitude ratio 1 - min/max, one pair"])
res["G_three_pairs_wide_lumen"] = G
res["weibull_shape_at_cv"] = {str(c): round(weibull_shape(c), 2) for c in (0.35, 0.381, 0.456, 0.539, 0.553, 0.60, 0.645)}
print("  Weibull shape for a CV of 0.35, 0.381, 0.456, 0.539, 0.553, 0.60, 0.645:", res["weibull_shape_at_cv"])
json.dump(res, open(out, "w"), indent=1)

# ------------------------------------------------------------------ sheet
fig, ax = plt.subplots(2, 3, figsize=(17, 9.5))
panels = [("amplitude decorrelation, full spectrum", "d1"), ("amplitude decorrelation, 4 bands", "d4"), ("amplitude decorrelation, 11 bands", "d11"),
          ("intensity ratio 1 - min/max", None), ("complex difference |C2 - C1| (over noise amplitude)", None), (None, None)]
for a, (name, e) in zip(ax.ravel(), panels):
    if name is None:
        L = col("C", "look_pair"); xc = np.where(L == 0, col("C", "d4_01"), col("C", "d4_23")); xw = np.concatenate([est["01"]["amplitude decorrelation, 4 bands"], est["23"]["amplitude decorrelation, 4 bands"]])
        xf = np.concatenate([col("Fn", "d4_01"), col("Fn", "d4_23")])
        bins = np.linspace(0, 0.6, 61)
        a.hist(xw, bins, density=True, histtype="step", color="k", lw=1.6, label=f"wide lumen (mean {xw.mean():.3f}, CV {xw.std() / xw.mean():.2f})")
        a.hist(xc, bins, density=True, histtype="step", color="tab:red", lw=1.6, label=f"capillary voxels (mean {xc.mean():.3f}, CV {xc.std() / xc.mean():.2f})")
        a.hist(xf, bins, density=True, histtype="step", color="tab:blue", lw=1.2, label=f"static, avascular core (mean {xf.mean():.3f}, CV {xf.std() / xf.mean():.2f})")
        a.set_title("4 bands, one pair: wide lumen, capillary voxels, static tissue", fontsize=9); a.set_xlabel("amplitude decorrelation"); a.legend(fontsize=7)
        continue
    x = np.concatenate([est["01"][name], est["23"][name]]); xn = x / x.mean(); cv = xn.std()
    bins = np.linspace(0, 4, 81)
    a.hist(xn, bins, density=True, color="0.8", label=f"measured, wide lumen: CV {cv:.2f}")
    cand = candidates(cv)
    for (ln, c), colr in zip(cand.items(), ("tab:blue", "tab:green", "tab:red", "tab:orange", "tab:purple")):
        h, _ = np.histogram(c, bins, density=True); a.plot(0.5 * (bins[1:] + bins[:-1]), h, color=colr, lw=1.2, label=f"{ln} (KS {A[name]['laws'][ln]['ks']:.3f})")
    if e == "d1":
        h, _ = np.histogram(pure1 / pure1.mean(), bins, density=True); a.plot(0.5 * (bins[1:] + bins[:-1]), h, "k--", lw=1, label="pure flow, speckle alone")
    a.set_title(f"one pair, one voxel: {name}", fontsize=9); a.set_xlabel("estimate over its mean"); a.legend(fontsize=7); a.set_ylim(0, 2.2)
plt.suptitle("Q1: the law of one look in the lumen of wide vessels (class chosen from the neighbouring places), against candidate laws of the same CV", fontsize=10)
plt.tight_layout(); plt.savefig(f"{sheets}/q1_one_look.png", dpi=75)

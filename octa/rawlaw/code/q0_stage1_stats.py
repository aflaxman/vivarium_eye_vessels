"""Q0 / Q5 from the record of stage 1: speckle size, channels, noise, motion between repeats and between places.
    python -I q0_stage1_stats.py STAGE1.npz OUT.json
"""
import sys, json
import numpy as np
import octlib as o

st = np.load(sys.argv[1]); res = {}
np.set_printoptions(linewidth=200, precision=3, suppress=True)
gz = np.abs(st["gz_num"]) / np.sqrt(st["gz_den"][:, 0] * st["gz_den"][:, 1])
gx = np.abs(st["gx_num"]) / np.sqrt(st["gx_den"][:, 0] * st["gx_den"][:, 1])
res["field_correlation_depth_lags_1_12"] = gz.round(4).tolist(); res["field_correlation_across_lags_1_5"] = gx.round(4).tolist()
fz = o.fwhm_of_decay(range(1, 13), gz); fx = o.fwhm_of_decay(range(1, 6), gx)
res["fwhm_field_correlation_depth_samples"] = round(fz, 3); res["fwhm_field_correlation_across_alines"] = round(fx, 3)
# sum over all lags of |g|^2 (both sides): the length that holds one independent value of an intensity-like quantity
res["correlation_length_depth_samples_sum_g2"] = round(float(1 + 2 * (gz ** 2).sum()), 3)
res["correlation_length_across_alines_sum_g2"] = round(float(1 + 2 * (gx ** 2).sum()), 3)
w0 = 1 / np.sqrt(-np.log(gx[0]))
res["w0_alines_from_lag1"] = round(float(w0), 3)
print("field correlation along depth, lags 1-12:", gz); print("  full width at half height: %.2f samples; sum of |g|^2 over all lags: %.2f samples" % (fz, 1 + 2 * (gz ** 2).sum()))
print("field correlation across (fast axis), lags 1-5:", gx); print("  full width at half height: %.2f A-lines; sum of |g|^2: %.2f A-lines; w0 from lag 1: %.2f A-lines" % (fx, 1 + 2 * (gx ** 2).sum(), w0))
gc = st["gc_num"] / np.sqrt(st["gc_den"][0] * st["gc_den"][1])
res["channel_field_correlation_per_aline"] = round(float(abs(gc)), 4)
print("correlation of the fields of the two channels (magnitude per A-line, bright voxels): %.3f" % abs(gc))
for k in ("x1", "z1", "z3", "rep", "y1"):
    a = st["fl_" + k]; c = a[0] / np.sqrt(a[1] * a[2]); res["intensity_fluctuation_correlation_" + k] = round(float(c), 4)
    print(f"correlation of the intensity fluctuation, {k}: {c:.3f} (n {int(a[3])})")
print("  expected |g|^2 at x lag 1: %.3f, z lag 1: %.3f, z lag 3: %.3f" % (gx[0] ** 2, gz[0] ** 2, gz[2] ** 2))
noise = st["noise"]
res["noise_db_by_channel_median"] = (10 * np.log10(np.median(noise, axis=0))).round(2).tolist()
res["noise_db_by_channel_range"] = (10 * np.log10(np.percentile(noise, [1, 99], axis=0))).round(2).tolist()
print("noise power (rows 0-24) per channel, dB: median", 10 * np.log10(np.median(noise, axis=0)), "1st and 99th percentile of places", 10 * np.log10(np.percentile(noise, [1, 99], axis=0)).T)
# spectrum along depth
sp = st["spec_tissue"] / st["spec_tissue"].max(axis=1, keepdims=True)
q = np.fft.fftfreq(o.NZ) * o.NZ
for c in (0, 1):
    s = sp[c] - np.median(sp[c][100:200]); s /= s.max()
    order = np.argsort(q); qs, ss = q[order], s[order]
    half = qs[ss >= 0.5]; quarter = qs[ss >= 0.25]
    cum = np.cumsum(np.maximum(ss, 0)); cum /= cum[-1]
    res[f"spectrum_ch{c}"] = {"fwhm_power_bins": float(half.max() - half.min() + 1), "width_at_quarter_power_bins": float(quarter.max() - quarter.min() + 1),
                              "bins_holding_1_to_99_percent": [float(qs[np.searchsorted(cum, 0.01)]), float(qs[np.searchsorted(cum, 0.99)])], "floor_db": round(float(10 * np.log10(np.median(sp[c][100:200]))), 1)}
    print(f"spectrum along depth, channel {c}:", res[f"spectrum_ch{c}"])
sn = st["spec_noise"] / st["spec_noise"].mean(axis=1, keepdims=True)
res["noise_spectrum_flatness_max_over_min_smoothed"] = round(float(np.convolve(sn[1], np.ones(15) / 15, "same")[10:-10].max() / np.convolve(sn[1], np.ones(15) / 15, "same")[10:-10].min()), 2)
print("noise spectrum along depth (25 rows above the retina), channel 1, largest over smallest of a 15-bin mean:", res["noise_spectrum_flatness_max_over_min_smoothed"])
# motion between the repeats of a place
sh = st["shifts"]                                           # (240, 3, 4): dz, dx, dx_sub, peak of repeats 1..3 against repeat 0
dz = np.concatenate([sh[:, :1, 0], np.diff(sh[:, :, 0], axis=1)], axis=1)      # steps between neighbouring repeats
dxs = np.concatenate([sh[:, :1, 2], np.diff(sh[:, :, 2], axis=1)], axis=1)
res["axial_step_between_repeats_samples"] = {"median_abs": round(float(np.median(np.abs(dz))), 3), "p90_abs": round(float(np.percentile(np.abs(dz), 90)), 3), "max_abs": round(float(np.abs(dz).max()), 3), "sd": round(float(dz.std()), 3)}
res["lateral_step_between_repeats_alines"] = {"median_abs": round(float(np.median(np.abs(dxs))), 3), "p90_abs": round(float(np.percentile(np.abs(dxs), 90)), 3), "max_abs": round(float(np.abs(dxs).max()), 3),
                                              "share_of_repeats_moved_by_whole_alines": round(float((sh[:, :, 1] != 0).mean()), 4)}
print("axial step between neighbouring repeats, samples:", res["axial_step_between_repeats_samples"])
print("lateral step between neighbouring repeats, A-lines (parabola through the correlation at -1, 0, 1):", res["lateral_step_between_repeats_alines"])
print("peak correlation of the speckle images of repeats (after the layers are taken out): median %.3f, 5th percentile %.3f" % (np.median(sh[:, :, 3]), np.percentile(sh[:, :, 3], 5)))
bt = st["between"]
res["axial_shift_between_places_samples"] = {"median_abs": round(float(np.median(np.abs(bt[1:, 0]))), 3), "p90_abs": round(float(np.percentile(np.abs(bt[1:, 0]), 90)), 3), "max_abs": round(float(np.abs(bt[1:, 0]).max()), 3)}
print("axial shift between a place and the one before (layers; includes the slope of the retina):", res["axial_shift_between_places_samples"], " lateral whole A-lines not 0:", float((bt[1:, 1] != 0).mean()))
for k in ("bulk_d4", "bulk_d1", "bulk_dcn", "bulk_dcn_raw"):
    v = st[k]; res[k] = {"median": round(float(np.median(v)), 4), "p5": round(float(np.percentile(v, 5)), 4), "p95": round(float(np.percentile(v, 95)), 4), "max": round(float(v.max()), 4)}
    print(k, res[k])
print("correlation over the pairs of |axial step| with the bulk levels: d4 %.2f, complex %.2f" % (np.corrcoef(np.abs(dz).ravel(), st["bulk_d4"].ravel())[0, 1], np.corrcoef(np.abs(dz).ravel(), st["bulk_dcn"].ravel())[0, 1]))
ph = st["phase"]
res["phase_slope_rad_per_sample"] = {"sd": round(float(ph[:, :, 1].std()), 4), "p99_abs": round(float(np.percentile(np.abs(ph[:, :, 1]), 99)), 4)}
print("phase fit per A-line between repeats: slope rad per depth sample: SD %.4f, 99th percentile of |slope| %.4f; offset: circular spread %.2f (1 = uniform)" % (ph[:, :, 1].std(), np.percentile(np.abs(ph[:, :, 1]), 99), 1 - abs(np.exp(1j * ph[:, :, 0]).mean())))
json.dump(res, open(sys.argv[2], "w"), indent=1)

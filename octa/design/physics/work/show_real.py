import json, sys
d = json.load(open(sys.argv[1]))
keys = ["plateau.plateau", "background.mean", "background.sd", "background_rel.mean", "background_rel.sd", "background.zero_share",
        "background.acf_x1", "background.acf_y1", "background.acf_x2", "background.acf_y2", "background.row_share", "background.col_share",
        "grey.p05", "grey.p25", "grey.p50", "grey.p75", "grey.p95", "grey.p99", "grey.zero_share", "grey.white_share",
        "ridges.thin_fwhm_median", "ridges.thin_fwhm_p10", "ridges.fwhm_min", "ridges.thin_derivative_median", "ridges.thin_peak_rel_median", "ridges.wide_edge_20_80_median", "ridges.wide_centre_dip_median",
        "lines.rows.events", "lines.cols.events", "lines.rows.low_correlation_lines", "lines.cols.low_correlation_lines", "lines.rows.median_correlation", "lines.cols.median_correlation", "lines.rows.line_noise", "lines.cols.line_noise", "plateau.spread",
        "spectrum.high_over_low", "spectrum.anisotropy", "core.gap_radius_um"]
names = list(d["sets"])
print("%-34s" % "quantity" + "".join("%12s" % n.replace("_superficial", "_sup").replace("angiovue", "avue").replace("triton", "tri")[:11] for n in names))
for k in keys:
    row = "%-34s" % k
    for n in names:
        s = d["sets"][n]["summary"].get(k)
        row += "%12s" % ("-" if s is None else ("%.3g" % s["median"]))
    print(row)
for stat in ["share_with_row_event", "share_with_col_event"]:
    print("%-34s" % stat + "".join("%12.2f" % d["sets"][n][stat] for n in names))
print("%-34s" % "mean row events" + "".join("%12.2f" % d["sets"][n]["summary"]["lines.rows.events"]["mean"] for n in names))
print("%-34s" % "mean col events" + "".join("%12.2f" % d["sets"][n]["summary"]["lines.cols.events"]["mean"] for n in names))
print("%-34s" % "mean row lowcorr" + "".join("%12.2f" % d["sets"][n]["summary"]["lines.rows.low_correlation_lines"]["mean"] for n in names))
for n in names:
    print(n, d["sets"][n]["pictures"], d["sets"][n]["line_looks"])
print()
for n, p in d["pairs"].items():
    print(n, p["pairs"], {k: (round(v["median"], 3), round(v["q25"], 3), round(v["q75"], 3)) for k, v in p["summary"].items() if k != "under_pixels"})

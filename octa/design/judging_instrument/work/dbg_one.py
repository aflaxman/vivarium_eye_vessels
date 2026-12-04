import sys, time, json
sys.path.insert(0, "measure_code")
import numpy as np
import measures as ms, realdata as rd, measure_run as mr
for device in ("angiovue_3mm", "triton_3mm", "plex_3mm", "angiovue_6mm_hd", "triton_6mm", "plex_6mm"):
    item = rd.scans(device)[2]
    pictures = {slab: rd.read_grey(p) for slab, p in item["slabs"].items()}
    t = time.time()
    res = mr.measure_scan(pictures, item["um"], device)
    dt = time.time() - t
    for slab, r in res.items():
        keys = ["V", "V_own", "grey_p50", "grey_p50_rel", "grey_black_share", "zone_ok", "zone_inscribed_radius_um", "zone_area_mm2", "zone_mean_rel", "zone_sd_rel", "zone_black_share", "density", "skeleton_mm_per_mm2", "gap_distance_median_um",
                "wide_pieces", "wide_fwhm_um", "wide_edge_10_90_um", "wide_grain_cv", "wide_grain_r1", "ridges", "ridge_brightness_rel", "ridge_fwhm_um", "ridge_derivative_um", "ridge_contrast", "ridge_beading_cv", "ridge_mm_per_mm2",
                "acf_x1", "acf_y1", "zone_acf_x1", "rows_variance_share", "cols_variance_share", "spectrum_rows_over_columns_high", "lines_rows_events", "lines_cols_events", "lines_rows_lines_below_0p4", "pair_correlation", "pair_copy_of_wide_vessels"]
        print(device, slab, f"({dt:.1f} s per scan)")
        print("   ", {k: (round(r[k], 3) if isinstance(r.get(k), float) else r.get(k)) for k in keys if k in r})

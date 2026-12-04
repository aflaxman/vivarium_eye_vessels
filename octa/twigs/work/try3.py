import sys, time
import numpy as np
import spokes, overlay
sys.path.insert(0, str(spokes.JUDGE))
import realdata as rd
keys = sys.argv[1:] or ["10-19_1_R", "30-39_2_L", "60-69_3_L"]
for key in keys:
    item = [s for s in rd.scans("triton_3mm") if s["key"] == key][0]
    real = rd.read_grey(item["slabs"]["superficial"])
    res = spokes.measure(real, item["um"])
    cs = res["crossings"]
    b = np.array([c["brightness"] for c in cs]); w = np.array([c["width_um"] for c in cs])
    print(key, "crossings", len(cs), "brightness median %.2f sd %.3f; width median %.1f sd %.1f" % (np.median(b), 1.4826*np.median(abs(b-np.median(b))), np.median(w), 1.4826*np.median(abs(w-np.median(w)))))
    print("   bed sd (local): brightness %.3f width %.1f" % (np.nanmedian([c.get("bed_brightness_sd", np.nan) for c in cs]), np.nanmedian([c.get("bed_width_sd_um", np.nan) for c in cs])))
    for r, c in res["circles"].items():
        print("  ", r, {k: round(v, 2) if isinstance(v, float) else v for k, v in c.items() if k in ("share_of_circle", "crossings", "unmeasured", "stand_out", "stand_out_wide", "stand_out_thin", "stand_out_by_width", "stand_out_by_brightness", "spokes_standing_out", "spokes_all_crossings", "stand_out_width_um_median", "stand_out_length_over_chord_median", "stand_out_angle_deg_median")})
    overlay.overlay(real, res).save(f"work/look/try3_real_{key}.png")
    zb = np.array([c["z_brightness"] for c in cs]); zw = np.array([c["z_width"] for c in cs])
    print("   z brightness quantiles 50/75/90/95/99:", np.round(np.nanpercentile(zb, [50, 75, 90, 95, 99]), 1), " z width:", np.round(np.nanpercentile(zw, [50, 75, 90, 95, 99]), 1))

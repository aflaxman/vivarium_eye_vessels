import sys, time
import numpy as np
from PIL import Image
import spokes, synth, overlay
sys.path.insert(0, str(spokes.JUDGE))
import realdata as rd

t = time.time()
cv = synth.Canvas(320, 9.375)
side = 3000.0
centre = (1500.0 + 150.0, 1500.0 - 100.0)
print("bed edges", cv.bed(seed=1, spacing_um=70.0, hole=(centre[0], centre[1], 280.0)))
for k, (ang, lumen, sig) in enumerate([(10, 30, 1.0), (55, 40, 1.0), (100, 50, 1.0), (145, 60, 1.0), (190, 20, 0.8), (235, 20, 0.8), (280, 25, 0.9), (325, 12, 0.65)]):
    cv.tube(synth.radial_line(centre, ang, 320.0, 1400.0), lumen, sig)
img = cv.picture(seed=3)
print("made in", round(time.time() - t, 1), "s")
t = time.time()
res = spokes.measure(img, 9.375)
print("measured in", round(time.time() - t, 2), "s")
p = res["picture"]
print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in p.items()})
print("true centre row, col:", centre[1] / 9.375 - 0.5, centre[0] / 9.375 - 0.5)
for r, c in res["circles"].items():
    print(r, {k: round(v, 2) if isinstance(v, float) else v for k, v in c.items() if k in ("share_of_circle", "crossings", "stand_out", "stand_out_wide", "stand_out_thin", "spokes_standing_out", "spokes_all_crossings", "stand_out_width_um_median", "stand_out_length_over_chord_median", "stand_out_angle_deg_median", "bed_brightness_median", "bed_width_um_median")})
for c in res["crossings"]:
    if c["stands_out"]:
        print("  R %.2f th %6.1f  bright %.2f (z %.1f)  width %.1f (z %.1f)  L/C %.3f rms %.1f angle %.1f" % (c["radius_mm"], c["theta_deg"], c["brightness"], c["z_brightness"], c["width_um"], c["z_width"], c["length_over_chord"], c["rms_um"], c["angle_deg"]))
overlay.overlay(img, res).save("work/look/try1_synth.png")
for key in ("10-19_1_R", "30-39_2_L"):
    item = [s for s in rd.scans("triton_3mm") if s["key"] == key][0]
    real = rd.read_grey(item["slabs"]["superficial"])
    t = time.time()
    res = spokes.measure(real, item["um"])
    print(key, "measured in", round(time.time() - t, 2), "s", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in res["picture"].items()})
    for r, c in res["circles"].items():
        print(r, {k: round(v, 2) if isinstance(v, float) else v for k, v in c.items() if k in ("share_of_circle", "crossings", "stand_out", "stand_out_wide", "stand_out_thin", "spokes_standing_out", "spokes_all_crossings", "stand_out_width_um_median", "stand_out_length_over_chord_median", "stand_out_angle_deg_median", "bed_brightness_median", "bed_width_um_median")})
    overlay.overlay(real, res).save(f"work/look/try1_real_{key}.png")

"""C2: where do beds 2 and 3 exist if "inner_um >= t_crit + 20 (32)" of the table in 2.2 is read
at every place, as it is written, and not only as the edge of the bed about the fovea?"""
import json, numpy as np
import speclib as sl
import ulayers

out = {}
g = np.linspace(-11, 11, 441); gx, gy = np.meshgrid(g, g); x, y = gx.ravel(), gy.ravel()
fine = (x / 11.0) ** 2 + (y / 8.6) ** 2 <= 1.0
def run(name, eye):
    inner = 1e3 * eye.layers(x, y)["inner"]
    r = np.hypot(x, y)
    off_disc = np.hypot(x - eye.disc[0], y - eye.disc[1]) > eye.disc_radius
    ring = fine & off_disc & (r > 1.5)          # outside the foveal slope, where no rule of the fovea should act
    ax = np.where(x < 0, 7.9, 10.0); ay = np.where(y > 0, 8.5, 7.0); e = np.hypot(x / ax, y / ay)
    row = dict(t_crit=eye.t["t_crit"], layer_scale=eye.t["layer_scale"], nfl_scale=eye.t["nfl_scale"],
               inner_um_along_temporal_meridian={f"{d} mm": round(float(1e3 * eye.layers(np.array([-float(d)]), np.array([0.0]))["inner"][0]), 1) for d in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)},
               inner_um_along_superior_meridian={f"{d} mm": round(float(1e3 * eye.layers(np.array([0.0]), np.array([float(d)]))["inner"][0]), 1) for d in (1, 2, 3, 4, 5, 6, 7, 8)},
               share_of_fine_retina_beyond_1_5_mm_without_bed3=float((inner[ring] < eye.t["t_crit"] + 32).mean()),
               share_of_bed2_ellipse_beyond_1_5_mm_without_bed2=float((inner[ring & (e < 0.93)] < eye.t["t_crit"] + 20).mean()),
               nearest_place_without_bed3_mm=float(r[ring & (inner < eye.t["t_crit"] + 32)].min()) if (inner[ring] < eye.t["t_crit"] + 32).any() else None)
    for cx, cy, side, label in ((0, 0, 6, "6 mm at the fovea"), (-4.24, 4.24, 3, "3 mm temporal-superior"), (0, 0, 10.5, "10.5 mm at the fovea")):
        m = ring & (np.abs(x - cx) < side / 2) & (np.abs(y - cy) < side / 2)
        row[f"without bed 3 in {label}"] = float((inner[m] < eye.t["t_crit"] + 32).mean())
    out[name] = row
for seed in (4242, 3011, 3001, 3002, 3003, 3004, 3005, 3006):
    run(f"eye {seed}", sl.Eye(seed))
base = sl.Eye(4242)
mean_traits = dict(t_crit=67.0, layer_scale=1.0, nfl_scale=1.0, pit_width=1.0, pit_floor=8.0, outer_centre=222.0, hump_shift=[0.0, 0.0])
run("average traits (landmarks of eye 4242)", sl.Eye(4242, base.src, mean_traits))
run("t_crit +2 SD (85 um)", sl.Eye(4242, base.src, dict(mean_traits, t_crit=85.0)))
run("t_crit +2 SD, layers -2 SD", sl.Eye(4242, base.src, dict(mean_traits, t_crit=85.0, layer_scale=float(np.exp(-0.1)), nfl_scale=float(np.exp(-0.14)))))
run("t_crit -2 SD (49 um)", sl.Eye(4242, base.src, dict(mean_traits, t_crit=49.0)))
json.dump(out, open("c2_thin_retina.json", "w"), indent=1)
for k, v in out.items():
    print(f"{k:40s} t_crit {v['t_crit']:.1f} | no bed 3: {100*v['share_of_fine_retina_beyond_1_5_mm_without_bed3']:.0f} % of the fine retina beyond 1.5 mm, from {v['nearest_place_without_bed3_mm']} mm | no bed 2 in its ellipse: {100*v['share_of_bed2_ellipse_beyond_1_5_mm_without_bed2']:.0f} % | 6 mm field {100*v['without bed 3 in 6 mm at the fovea']:.0f} %, temporal field {100*v['without bed 3 in 3 mm temporal-superior']:.0f} %, 10.5 mm {100*v['without bed 3 in 10.5 mm at the fovea']:.0f} %")
print(out["average traits (landmarks of eye 4242)"]["inner_um_along_temporal_meridian"])
print(out["average traits (landmarks of eye 4242)"]["inner_um_along_superior_meridian"])

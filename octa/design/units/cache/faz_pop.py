import numpy as np, time
import layers as L, eyes as E
theta = np.deg2rad(np.arange(0, 360, 2.0))
rows = []
rr = np.sqrt((np.arange(20) + 0.5) / 20) * 0.5; aa = np.deg2rad(np.arange(0, 360, 30)); RR, AA = np.meshgrid(rr, aa)
for seed in range(1, 1501):
    eye = E.traits_of(seed)
    rad = L.zone_radius(theta, eye)
    st = E.outline_stats(rad, theta)
    eng = L._engine_outline(theta, eye["engine_faz"])
    st["ratio_max"] = float((rad / eng).max()); st["engine_area"] = E.outline_stats(eng, theta)["area"]
    st["cft"] = eye["outer_centre"] + eye["pit_floor"]; st["floor"] = eye["pit_floor"]
    st["cst"] = 1e3 * float(L.layers(RR * np.cos(AA), RR * np.sin(AA), eye)["z_rpe"].mean())
    st["capped"] = float(np.mean(rad >= 0.9299 * eng))
    if seed <= 300:
        st.update(L.pit_metrics(eye))
    rows.append(st)
import pandas as pd
d = pd.DataFrame(rows)
print(d[["area", "acircularity", "axis_ratio", "ratio_max", "cft", "cst", "floor"]].describe(percentiles=[0.05, 0.5, 0.95]).round(3))
print("skew", d.area.skew(), "corr area-cft", np.corrcoef(d.area, d.cft)[0, 1], "area-cst", np.corrcoef(d.area, d.cst)[0, 1], "slope mm2/um", np.polyfit(d.cst, d.area, 1)[0], "corr eff diameter-cft", np.corrcoef(np.sqrt(d.area), d.cft)[0, 1])
print("eyes capped somewhere", (d.capped > 0).mean())
s = d.iloc[:300]
print(s[["pit_depth_um", "pit_diameter_mm", "pit_volume_mm3", "pit_slope_deg", "central_thickness_um"]].describe().round(3))
for k in ("pit_depth_um", "pit_diameter_mm", "pit_volume_mm3"):
    print(k, "rho2 with area", np.corrcoef(s.area, s[k])[0, 1] ** 2)

"""E6: the three layer models against the sector table of Najeeb 2022 (eyes under 30 y)."""
import json
import sys

import numpy as np

W = sys.argv[1]
NAJ = {  # layer: centre, inner sup, nas, inf, temp, outer sup, nas, inf, temp (um); SD beside
    "nfl": ([9.9, 22.6, 20.1, 24.4, 16.3, 35.9, 46.8, 39.5, 17.5], [2.0, 2.2, 1.7, 2.5, 1.0, 4.5, 5.3, 5.2, 1.1]),
    "gcl": ([11.2, 53.2, 50.8, 52.4, 47.1, 36.4, 41.0, 34.9, 38.1], [2.8, 3.7, 4.3, 4.3, 4.5, 2.6, 2.9, 3.0, 3.6]),
    "ipl": ([17.1, 41.9, 41.9, 41.7, 40.5, 29.2, 31.5, 28.1, 32.8], [2.4, 2.6, 2.9, 3.0, 3.0, 2.2, 2.4, 2.4, 2.3]),
    "inl": ([13.8, 39.6, 39.4, 40.7, 36.8, 32.5, 35.4, 32.4, 33.9], [2.6, 3.1, 3.3, 4.0, 3.4, 2.0, 2.1, 2.6, 2.2]),
    "opl": ([20.8, 32.2, 29.5, 34.7, 32.0, 25.6, 27.9, 27.3, 27.5], [4.6, 7.0, 3.4, 9.8, 4.7, 1.9, 2.2, 3.7, 2.1]),
}
names = ["centre"] + [f"{ring}_{q}" for ring in ("inner", "outer") for q in ("sup", "nas", "inf", "temp")]
out = {}
for d in ("mesh", "units", "growth"):
    m = json.load(open(f"{W}/e6_{d}.json"))
    res = {}
    print(f"===== {d} (seeds {m['seeds'][0]} to {m['seeds'][1]}): model minus Najeeb, um; sectors {names}")
    all_err = []
    for k, (mean, sd) in NAJ.items():
        mod = np.array([m["sector_mean"][n][k] for n in names])
        sdm = np.array([m["sector_sd_between_eyes"][n][k] for n in names])
        err = mod - np.array(mean)
        all_err.append(err[1:])
        res[k] = {
            "model": np.round(mod, 1).tolist(),
            "error": np.round(err, 1).tolist(),
            "rms_rings": float(np.sqrt(np.mean(err[1:] ** 2))),
            "max_abs_rings": float(np.abs(err[1:]).max()),
            "sd_between_eyes_model_over_najeeb_rings": float(np.mean(sdm[1:] / np.array(sd)[1:])),
        }
        print(f" {k}: err {np.round(err, 1).tolist()}  rms(rings) {res[k]['rms_rings']:.1f}  max {res[k]['max_abs_rings']:.1f}  SD ratio {res[k]['sd_between_eyes_model_over_najeeb_rings']:.2f}")
    e = np.concatenate(all_err)
    res["all_layers_rms_rings"] = float(np.sqrt(np.mean(e**2)))
    res["all_layers_max_abs_rings"] = float(np.abs(e).max())
    # boundary depths, ring means (um): NFL-GCL, GCL-IPL, IPL-INL, INL-OPL, OPL-ONL
    for sec in ("inner_temp", "inner_nas", "outer_temp", "outer_nas"):
        b = np.cumsum([m["sector_mean"][sec][k] for k in NAJ])
        i = names.index(sec)
        bn = np.cumsum([NAJ[k][0][i] for k in NAJ])
        res[f"boundaries_{sec}"] = {"model": np.round(b, 1).tolist(), "najeeb": np.round(bn, 1).tolist()}
        print(f"  boundaries {sec}: model {np.round(b, 0).tolist()}  Najeeb {np.round(bn, 0).tolist()}")
    # profile at 1 mm temporal and nasal on the horizontal meridian
    line = np.array(m["line_mm"])
    for at in (-1.0, 1.0, -2.0, 2.0, -0.35, 0.35):
        j = int(np.argmin(np.abs(line - at)))
        b = np.cumsum([m["profile_mean"][k][j] for k in NAJ])
        res[f"boundaries_at_x_{at}"] = np.round(b, 1).tolist()
        print(f"  boundaries at x = {at:+.2f} mm: {np.round(b, 0).tolist()}")
    print(f"  all five layers, eight ring sectors: rms {res['all_layers_rms_rings']:.2f} um, largest {res['all_layers_max_abs_rings']:.1f} um")
    out[d] = res
json.dump(out, open(f"{W}/e6_result.json", "w"), indent=1)

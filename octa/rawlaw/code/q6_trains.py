"""Q6, as far as the data allow: is the look of a capillary voxel wider, or lower more often, than speckle gives
for a voxel that holds static tissue and moving blood?  (The test along a capillary within one B-scan was not
possible: see the log.)  Synthetic uniform tissue with a static and a moving part through the instrument and the
same estimators, total signal 13 dB as the capillary class, static speckle with field correlation 0.94 between
repeats (Q4); the moving share is read from the measured mean, and the CV and the low values then compared.
    python -I q6_trains.py Q1_ONE_LOOK.json OUT.json
"""
import sys, json
import numpy as np
import octlib as o

q1 = json.load(open(sys.argv[1])); out = sys.argv[2]
rng = np.random.default_rng(66)
f4, f11 = o.band_filters(4), o.band_filters(11)
TOTAL = 10 ** 1.3
rows = []
for share in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.0):
    acc = {"d1": [], "d4": [], "d11": []}
    for rep in range(2):
        st = np.full((o.NX, o.NZ), TOTAL * (1 - share)); mv = np.full((o.NX, o.NZ), TOTAL * share)
        t = o.synth_place(rng, st, mv, 1.0, 1.34, nrep=2, static_rho=0.94)
        amp = np.abs(t)
        acc["d1"].append(o.d_from_u(o.amp_ratio(amp[0], amp[1]))[::2, ::5].ravel())
        acc["d4"].append(o.amp_decorrelation(o.split(t[0], f4), o.split(t[1], f4))[::2, ::5].ravel())
        acc["d11"].append(o.amp_decorrelation(o.split(t[0], f11), o.split(t[1], f11))[::2, ::5].ravel())
    r = {"moving_share": share}
    for k, v in acc.items():
        v = np.concatenate(v); m = v.mean()
        r[k] = {"mean": float(m), "cv": float(v.std() / m), "under_half": float((v < 0.5 * m).mean()), "under_quarter": float((v < 0.25 * m).mean())}
    rows.append(r)
res = {"synthetic_by_moving_share": rows}
print("synthetic voxel of 13 dB with a moving share of its signal: D4 mean, CV, under half, under quarter | D1 mean, CV")
for r in rows:
    print(f"  {r['moving_share']:.1f}: {r['d4']['mean']:.4f} {r['d4']['cv']:.3f} {r['d4']['under_half']:.3f} {r['d4']['under_quarter']:.3f} | {r['d1']['mean']:.4f} {r['d1']['cv']:.3f} | D11 {r['d11']['mean']:.4f} {r['d11']['cv']:.3f}")
E = q1["E_capillary"]
for cls in ("C_looks", "Cn_looks"):
    for e, key in (("d4", "amplitude, 4 bands"), ("d1", "amplitude, full spectrum"), ("d11", "amplitude, 11 bands")):
        meas = E[cls][key]
        shares = np.array([r["moving_share"] for r in rows])[::-1]; means = np.array([r[e]["mean"] for r in rows])[::-1]
        s = float(np.interp(meas["mean"], means, shares))
        pred = {k: float(np.interp(s, shares, np.array([r[e][k] for r in rows])[::-1])) for k in ("cv", "under_half", "under_quarter")}
        res[f"{cls}_{e}"] = {"measured": {k: meas[k] for k in ("mean", "cv", "under_half", "under_quarter")}, "moving_share_that_gives_the_mean": round(s, 3), "speckle_alone_at_that_share": {k: round(v, 3) for k, v in pred.items()}}
        print(f"{cls} {e}: measured mean {meas['mean']}, CV {meas['cv']}, under half {meas['under_half']}, under quarter {meas['under_quarter']}; moving share {s:.2f}; speckle alone there: CV {pred['cv']:.3f}, under half {pred['under_half']:.3f}, under quarter {pred['under_quarter']:.3f}")
json.dump(res, open(out, "w"), indent=1)

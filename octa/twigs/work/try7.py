"""Rules of standing out and estimates of the bed, on synthetic pictures: alarms on the bed against hits
on known vessels, with six wide and six thin vessels, and with twelve wide vessels that converge."""
import numpy as np
import spokes, synth
UM = 9.375
def near(c, angle, tol=3.0):
    return abs((c["theta_deg"] - angle + 180.0) % 360.0 - 180.0) < tol
six = [(15, 30, 1.0), (75, 45, 1.0), (135, 26, 0.95), (195, 60, 1.0), (255, 35, 1.0), (315, 28, 0.95)]
medium = [(45, 20, 0.8), (165, 16, 0.75), (285, 12, 0.65), (105, 12, 0.75), (225, 22, 0.85), (345, 14, 0.7)]
twelve = [(30 * k + 3, 34, 1.0) for k in range(12)]
thirty = [(12 * k + 3, 14, 0.7) for k in range(30)]   # thirty thin twigs that converge: the tell
sets = {"six wide + six thin": six + medium, "twelve wide": twelve, "bed alone": [], "four wide + thirty thin twigs": six[:4] + thirty}
data = {}
for name, vs in sets.items():
    rows = []
    for seed in range(1, 7):
        centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
        cv = synth.Canvas(320, UM)
        cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
        cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)
        vessels = [(a + 7 * seed, l, r) for a, l, r in vs]
        for ang, lumen, reads in vessels:
            cv.tube(synth.radial_line(centre, ang, 300.0, 1420.0), lumen, reads)
        res = spokes.measure(cv.picture(seed=seed), UM)
        cs = [c for c in res["crossings"]]
        place = np.array([[c["row"], c["col"]] for c in cs]) * UM
        for i, c in enumerate(cs):
            hit = [(l, r) for a, l, r in vessels if near(c, a)]
            rows.append(dict(seed=seed, i=i, radius=c["radius_mm"], vessel=bool(hit), lumen=hit[0][0] if hit else 0, reads=hit[0][1] if hit else 0, b=c["brightness"], w=c["width_um"], row=c["row"], col=c["col"]))
    data[name] = rows

def clipped(v, floor, clip=2.5):
    keep = np.ones(len(v), bool); m = np.median(v); s = floor
    for _ in range(12):
        m = np.median(v[keep]); s = max(1.4826 * np.median(np.abs(v[keep] - m)), floor)
        new = v <= m + clip * s
        if (new == keep).all() or new.sum() < 5: break
        keep = new
    return m, s
def plain(v, floor):
    m = np.median(v); return m, max(1.4826 * np.median(np.abs(v - m)), floor)
def low_side(v, floor, share=0.4):
    x = np.sort(v); n = len(x); k = max(3, int(round(share * n)))
    j = int(np.argmin(x[k - 1:] - x[: n - k + 1]))
    m = 0.5 * (x[j] + x[j + k - 1])
    below = x[x < m]
    s = 1.4826 * np.median(m - below) if len(below) >= 3 else floor
    return m, max(s, floor)
estimators = {"median and MAD": plain, "the same, clipped at 2.5": clipped, "mode of the densest 40 %, spread of the lower side": low_side}

def zscores(rows, est, log):
    out = np.zeros((len(rows), 2))
    by_seed = {}
    for k, r in enumerate(rows): by_seed.setdefault(r["seed"], []).append(k)
    for seed, idx in by_seed.items():
        idx = np.array(idx)
        place = np.array([[rows[k]["row"], rows[k]["col"]] for k in idx]) * UM
        b = np.array([rows[k]["b"] for k in idx]); w = np.array([rows[k]["w"] for k in idx])
        if log: b, w = np.log(np.maximum(b, 1e-3)), np.log(w)
        fb, fw = (0.04, 0.06) if log else (0.02, 1.5)
        for q, k in enumerate(idx):
            nearq = np.hypot(*(place - place[q]).T) <= 400.0
            nearq[q] = False
            if nearq.sum() < 15: nearq = np.ones(len(idx), bool); nearq[q] = False
            mb, sb = est(b[nearq], fb); mw, sw = est(w[nearq], fw)
            out[k] = ((b[q] - mb) / sb, (w[q] - mw) / sw)
    return out

rules = {
 "either >= 3": lambda z: (z[:, 0] >= 3) | (z[:, 1] >= 3),
 "sum >= 4, both > 0": lambda z: (z.sum(axis=1) >= 4) & (z[:, 0] > 0) & (z[:, 1] > 0),
 "sum >= 5, both > 0": lambda z: (z.sum(axis=1) >= 5) & (z[:, 0] > 0) & (z[:, 1] > 0),
 "brightness >= 2.5 or width >= 3": lambda z: (z[:, 0] >= 2.5) | (z[:, 1] >= 3),
}
for log in (False, True):
    for ename, est in estimators.items():
        zs = {name: zscores(rows, est, log) for name, rows in data.items()}
        for rname, rule in rules.items():
            line = f"{'log' if log else 'lin'} | {ename:50s} | {rname:32s} |"
            # alarms: bed crossings (not on a vessel) with radius >= 0.45, per circle
            alarms = []
            for name, rows in data.items():
                sel = np.array([(not r["vessel"]) and r["radius"] > 0.44 for r in rows])
                alarms.append(rule(zs[name][sel]).sum() / (6 * 5))
            line += " alarms/circle " + " ".join(f"{a:.2f}" for a in alarms) + " |"
            rows = data["six wide + six thin"]; z = zs["six wide + six thin"]
            for lumen in (12, 14, 16, 20, 22, 26, 28, 30, 35, 45, 60):
                sel = np.array([r["vessel"] and r["lumen"] == lumen and r["radius"] > 0.44 for r in rows])
                line += f" {lumen}:{rule(z[sel]).mean():.2f}"
            rows = data["twelve wide"]; z = zs["twelve wide"]
            line += " | twelve:"
            for radius in (0.45, 0.6, 0.8, 1.0, 1.2):
                sel = np.array([r["vessel"] and abs(r["radius"] - radius) < 1e-6 for r in rows])
                line += f" {rule(z[sel]).sum() / 6:.1f}"
            rows = data["four wide + thirty thin twigs"]; z = zs["four wide + thirty thin twigs"]
            line += " | thirty twigs:"
            for radius in (0.45, 0.6, 0.8, 1.0, 1.2):
                sel = np.array([r["vessel"] and r["lumen"] == 14 and abs(r["radius"] - radius) < 1e-6 for r in rows])
                line += f" {rule(z[sel]).sum() / 6:.1f}"
            print(line)

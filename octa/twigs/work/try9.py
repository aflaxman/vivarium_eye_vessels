"""The rule 'the excesses of brightness and width over the local bed, in bed SDs, negative ones as nothing,
add up to at least T': alarms on the bed and hits on known vessels (nearest crossing to the known place)."""
import numpy as np
import spokes, synth
UM = 9.375
six = [(15, 30, 1.0), (75, 45, 1.0), (135, 26, 0.95), (195, 60, 1.0), (255, 35, 1.0), (315, 28, 0.95)]
medium = [(45, 20, 0.8), (165, 16, 0.75), (285, 12, 0.65), (105, 12, 0.75), (225, 22, 0.85), (345, 14, 0.7)]
twelve = [(30 * k + 3, 34, 1.0) for k in range(12)]
thirty = [(12 * k + 3, 14, 0.7) for k in range(30)]
sets = {"six wide + six thin": six + medium, "twelve wide": twelve, "bed alone": [], "four wide + thirty thin twigs": six[:4] + thirty}
T = (3.0, 4.0, 5.0, 6.0)
for name, vs in sets.items():
    hits = {t: {} for t in T}; alarms = {t: [] for t in T}; spokes_all = []; radial = []
    for seed in range(1, 7):
        centre = (1500.0 + 60.0 * np.cos(seed), 1500.0 + 60.0 * np.sin(seed))
        cv = synth.Canvas(320, UM)
        cv.bed(seed=100 + seed, spacing_um=70.0, spread=0.25, hole=(centre[0], centre[1], 270.0))
        cv.tube(np.array([[40.0, 45.0], [2960.0, 45.0]]), 50.0, 1.0)
        vessels = [(a + 7 * seed, l, r) for a, l, r in vs]
        for ang, lumen, reads in vessels:
            cv.tube(synth.radial_line(centre, ang, 300.0, 1420.0), lumen, reads)
        res = spokes.measure(cv.picture(seed=seed), UM)
        for radius in (0.45, 0.6, 0.8, 1.0, 1.2):
            cs = [c for c in res["crossings"] if abs(c["radius_mm"] - radius) < 1e-6]
            taken = set()
            for ang, lumen, reads in vessels:
                d = [abs((c["theta_deg"] - ang + 180.0) % 360.0 - 180.0) for c in cs]
                k = int(np.argmin(d)) if d else -1
                ok = k >= 0 and d[k] < 2.5
                if ok: taken.add(k)
                s = (max(cs[k]["z_brightness"], 0) + max(cs[k]["z_width"], 0)) if ok else -1
                for t in T:
                    hits[t].setdefault((lumen, reads), []).append(s >= t)
                if ok:
                    spokes_all.append((lumen, spokes.is_spoke(cs[k])))
            rest = [c for k, c in enumerate(cs) if k not in taken]
            for t in T:
                alarms[t].append(sum((max(c["z_brightness"], 0) + max(c["z_width"], 0)) >= t for c in rest))
            radial.append((radius, np.mean([c["angle_deg"] <= 20 for c in cs if np.isfinite(c["angle_deg"])]), np.mean([np.cos(2 * np.radians(c["angle_deg"])) for c in cs if np.isfinite(c["angle_deg"])]), sum(spokes.is_spoke(c) for c in cs), len(cs)))
    print("==", name)
    for t in T:
        line = f"  T {t}: alarms per circle {np.mean(alarms[t]):.2f} | hits"
        for key in sorted(hits[t]):
            line += f" {key[0]}/{key[1]:.2f}: {np.mean(hits[t][key]):.2f}"
        print(line)
    sp = np.array(spokes_all) if spokes_all else np.zeros((0, 2))
    print("  known vessels counted as spokes (straight, within 20 degrees), by lumen:", {int(l): round(float(sp[sp[:, 0] == l, 1].mean()), 2) for l in sorted(set(sp[:, 0]))})
    ra = np.array(radial)
    print("  all crossings: within 20 degrees of the radius %.2f, mean cos 2 angle %+.2f, spokes per circle %.1f of %.0f crossings" % (ra[:, 1].mean(), ra[:, 2].mean(), ra[:, 3].mean(), ra[:, 4].mean()))

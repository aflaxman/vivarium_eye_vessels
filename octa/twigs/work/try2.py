"""Which estimate of the width over three thirds is nearest to the known one: median or least?"""
import numpy as np
import spokes, synth

lumens = [(10, 30, 1.0), (55, 40, 1.0), (100, 50, 1.0), (145, 60, 1.0), (190, 20, 0.8), (235, 20, 0.8), (280, 25, 0.9), (325, 12, 0.65)]
centre = (1650.0, 1400.0)
rows = {}
orig = spokes._sections
for how in ("median", "min"):
    def sections(img, rows_, cols_, um, how=how):
        out = orig(img, rows_, cols_, um)
        return out
    for bed in (False, True):
        for seed in (1, 2, 3):
            cv = synth.Canvas(320, 9.375)
            if bed:
                cv.bed(seed=seed, spacing_um=70.0, hole=(centre[0], centre[1], 280.0))
            else:
                # a ring so that a zone is found
                th = np.linspace(0, 2 * np.pi, 200)
                cv.tube(np.stack([centre[0] + 290 * np.cos(th), centre[1] + 290 * np.sin(th)], axis=1), 6.5, 0.5)
            for ang, lumen, reads in lumens:
                cv.tube(synth.radial_line(centre, ang, 320.0, 1400.0), lumen, reads)
            img = cv.picture(seed=seed + 10)
            spokes.WIDTH_RULE = how
            res = spokes.measure(img, 9.375, centre=(centre[1] / 9.375 - 0.5, centre[0] / 9.375 - 0.5))
            for c in res["crossings"]:
                if c["radius_mm"] < 0.44:
                    continue
                for ang, lumen, reads in lumens:
                    d = abs((c["theta_deg"] - ang + 180) % 360 - 180)
                    if d < 2.0:
                        rows.setdefault((how, bed, lumen, reads), []).append((c["width_um"], c["brightness"], c["gap"]))
for key in sorted(rows):
    w = np.array(rows[key])
    how, bed, lumen, reads = key
    print(f"{how:6s} bed={bed!s:5s} lumen {lumen:3d} reads {reads:.2f}: n {len(w):3d} width {w[:,0].mean():5.1f} +- {w[:,0].std():4.1f} (alone, gap 0: {synth.apparent_width(lumen):5.1f}; gap as found: {synth.apparent_width(lumen, float(np.mean(w[:,2]/w[:,1]))):5.1f})  brightness {w[:,1].mean():.2f} gap {w[:,2].mean():.2f}")

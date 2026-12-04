"""Planted cases of my own for the rules as written (my implementation, myrules.py): lines of known place, width and
height in noise of known level; what comes back is held against what a person would trace (the line, about as wide as
its width at half height, and nothing on the ground)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v

out = {}


def width_across(mask, row, reach=9):
    band = mask[int(row) - reach:int(row) + reach + 1, 10:-10]
    return float(band.sum() / band.shape[1])


def ground_share(mask, rows, reach=10):
    far = np.ones(mask.shape, bool)
    for r in rows:
        far[int(r) - reach:int(r) + reach + 1] = False
    return float(mask[far].mean())


# A. all: grey >= 64. One line 3 px wide at half height, 70 grey levels high, at four grey scales of the same scene.
rows = []
for name, ground, height, noise in (("line 70 high on ground 30, noise 8", 30, 70, 8), ("the same scene 26 grey levels brighter (ground 56)", 56, 70, 8),
                                    ("a clear line in a dim picture: ground 10, 45 high, noise 5", 10, 45, 5), ("the first scene at 0.6 of its gain (ground 18, 42 high, noise 4.8)", 18, 42, 4.8),
                                    ("the first scene at 1.5 of its gain (ground 45, 105 high, noise 12)", 45, 105, 12)):
    img, truths = mr.planted([dict(row=80, fwhm=3.0, height=height)], ground=ground, noise_sd=noise, seed=1)
    m = mr.rule_all(img)
    rows.append(dict(case=name, axis_marked=float(m[80, 10:-10].mean()), width_px=width_across(m, 80), planted_fwhm=3.0, ground_marked=ground_share(m, [80]),
                     line_height_in_noise_sds=height / noise))
out["all"] = rows

# B. thick: lines of four widths, all very bright, on a ground with noise; and the same lines dim.
def scene(heights, noise=10.0, seed=2, ground=40.0, fwhms=(2.0, 3.0, 5.0, 8.0)):
    rws = (40, 90, 140, 190)
    img, truths = mr.planted([dict(row=r, fwhm=w, height=h) for r, w, h in zip(rws, fwhms, heights)], shape=(230, 230), ground=ground, noise_sd=noise, seed=seed)
    return img, rws

rows = []
for label, heights in (("all four lines 120 high", (120, 120, 120, 120)), ("all four lines 60 high", (60, 60, 60, 60)), ("heights 160, 120, 80, 40", (160, 120, 80, 40))):
    img, rws = scene(heights)
    f = mr.front(img)
    thick, lines = mr.rule_svc(img, f)
    for r, w, h in zip(rws, (2.0, 3.0, 5.0, 8.0), heights):
        k = f.piece_of[r - 1:r + 2, 20:-20]
        ks = np.unique(k[k >= 0])
        rows.append(dict(scene=label, planted_fwhm=w, height=h, z_of_its_pieces=float(np.nanmedian(f.z[ks])) if len(ks) else None,
                         step_of_its_pieces=float(np.nanmedian(f.step[ks])) if len(ks) else None,
                         thick_width_px=width_across(thick, r), thick_axis=float(thick[r, 10:-10].mean()),
                         line_within_1px=float(ndi.binary_dilation(lines, structure=np.ones((3, 3), bool))[r, 10:-10].mean())))
    rows.append(dict(scene=label, ground_thick=ground_share(thick, rws), ground_lines=ground_share(lines, rws), picture_mean=f.mean, picture_sd=f.sd))
out["thick_and_thin"] = rows

# C. thin: three lines 2 px wide of step about 2, 1 and 0.5 SD of the picture, in noise.
rows = []
for noise in (6.0, 10.0):
    img, truths = mr.planted([dict(row=40, fwhm=2.0, height=44), dict(row=90, fwhm=2.0, height=22), dict(row=140, fwhm=2.0, height=11), dict(row=190, fwhm=4.0, height=150)],
                             shape=(230, 230), ground=40.0, noise_sd=noise, seed=3)
    f = mr.front(img)
    thick, lines = mr.rule_svc(img, f)
    near = ndi.binary_dilation(lines, structure=np.ones((3, 3), bool))
    for r, h in ((40, 44), (90, 22), (140, 11)):
        k = f.piece_of[r - 1:r + 2, 20:-20]
        ks = np.unique(k[k >= 0])
        rows.append(dict(noise_sd=noise, height=h, height_in_noise_sds=h / noise, step_of_its_pieces=float(np.nanmedian(f.step[ks])) if len(ks) else None,
                         traced_share=float(near[r, 10:-10].mean()), thick_axis=float(thick[r, 10:-10].mean())))
    rows.append(dict(noise_sd=noise, ground_lines_share=ground_share(lines, (40, 90, 140, 190)), lines_on_ground_px_per_1000=1000 * ground_share(lines, (40, 90, 140, 190)), picture_sd=f.sd))
out["thin"] = rows

# D. large2, picture form: stroke = width at half height - 0.51.
rows = []
img, rws = scene((150, 150, 150, 150), noise=8.0, seed=4)
m = mr.rule_large(img)
for r, w in zip(rws, (2.0, 3.0, 5.0, 8.0)):
    rows.append(dict(planted_fwhm=w, asked_stroke=w - 0.51, stroke_px=width_across(m, r), axis=float(m[r, 10:-10].mean()), reaches_the_border=bool(m[r, 0] and m[r, -1])))
rows.append(dict(ground_marked=ground_share(m, rws)))
img, rws = scene((30, 30, 30, 30), noise=8.0, seed=5)
m2 = mr.rule_large(img)
rows.append(dict(case="four lines 30 high in noise 8 beside nothing brighter", marked_axis=[float(m2[r, 10:-10].mean()) for r in rws],
                 note="z is counted in SDs of the picture, so the brightest lines of any picture are 'large'"))
out["large"] = rows
(v.OUT / "planted.json").write_text(json.dumps(out, indent=1))
for k, rs in out.items():
    print(k)
    for r in rs:
        print("  ", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items()})

import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import grader as gr
import gpaths as g

# planted: three lines of FWHM 2, 3, 5 px, heights 60, 60, 120, no noise then noise
lines = [dict(points=[(40, 20), (40, 280)], fwhm_px=2.0, height=60.0), dict(points=[(100, 20), (160, 280)], fwhm_px=3.0, height=60.0),
         dict(points=[(200, 20), (280, 150), (200, 280)], fwhm_px=5.0, height=120.0)]
for noise in (0.0, 10.0):
    img, truths = gr.planted(lines, noise_sd=noise, seed=1)
    t = time.time()
    f = gr.front(img)
    dt = time.time() - t
    print(f"noise {noise}: {f.n} pieces, {int(f.skeleton.sum())} skeleton px, mean {f.mean:.1f} sd {f.sd:.1f} V {f.v:.1f}, {dt:.2f} s")
    for i, truth in enumerate(truths):
        near = gr.on_vessel(truth)
        share = gr.piece_share(f, near)
        on = share >= 0.5
        print(f"  line {i}: pieces on it {int(on.sum())}, px {int(f.piece_n[on].sum())} of {int(truth.sum())} true; fwhm median {np.nanmedian(f.fwhm_px[on]):.2f} px (planted {lines[i]['fwhm_px']}); "
              f"peak-ground median {np.nanmedian(f.peak[on]) - 40:.1f} (planted {lines[i]['height']}); gap median {np.nanmedian(f.gap[on]):.1f}; wide share {f.wide[on].mean():.2f}; z median {np.nanmedian(f.z()[on]):.2f}")
    off = gr.piece_share(f, gr.on_vessel(np.any(truths, axis=0))) < 0.5
    print(f"  pieces on no line: {int(off.sum())}, px {int(f.piece_n[off].sum())}; their z median {np.median(f.z()[off]) if off.any() else float('nan'):.2f}, step median {np.median(f.step()[off]) if off.any() else float('nan'):.2f}")

ds = g.harness_datasets()
gi = ds.load("giarratano", "train")
for s in gi[:3]:
    img = 255.0 * s.image.astype(float)
    t = time.time(); f = gr.front(img); dt = time.time() - t
    grown = gr.on_vessel(s.target)
    share = gr.piece_share(f, grown)
    marked = share >= 0.5
    L = f.piece_n.astype(float)
    from skimage.morphology import skeletonize
    sk = skeletonize(s.target)
    print(f"giarratano {s.sid}: {f.n} pieces {int(f.skeleton.sum())} px ({dt:.2f} s); label skeleton {int(sk.sum())} px; marked share of candidate length {np.average(marked, weights=L):.3f}; "
          f"label skeleton found within 1 px of candidates {gr.found_share(sk, f.skeleton, 1):.3f}, 2 px {gr.found_share(sk, f.skeleton, 2):.3f}; finite fwhm share {np.isfinite(f.fwhm_px).mean():.2f}")

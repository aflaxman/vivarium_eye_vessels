"""Test of reg.py on a displacement that is known: the model part's two acquisitions of one network (seeds 1
and 2: the same tissue, other speckle, nothing displaced), the second moved by a known shift, rotation,
scale and a smooth warp. What is asked: how far is the field that `register` finds from the planted one, and
what do `residual` and `local_refine` say when the truth is known?

    python test_reg.py -> out/test_reg.json
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE))
import reg
R = OCTA / "continuity" / "model" / "work" / "renders" / "triton_3mm"
out = {}
for variant in ("A0", "VLB"):
    a = np.asarray(Image.open(R / variant / "lobules_6001_3__s1__superficial.png"), float)
    b = np.asarray(Image.open(R / variant / "lobules_6001_3__s2__superficial.png"), float)
    n = a.shape[0]
    rr, cc = np.indices(a.shape, dtype=float)
    # nothing displaced: what the block estimate scatters by itself
    res0 = reg.residual(a, b)
    out[f"{variant}: nothing displaced, residual of 48 px blocks"] = {k: v for k, v in res0.items() if not k.startswith("_")}
    for label, shift, angle, scale, warp_rms in (("shift 5.3 and -3.6 px, 1.2 degrees, 1 % scale", (5.3, -3.6), 1.2, 1.01, 0.0), ("the same and a smooth warp of RMS 1 px", (5.3, -3.6), 1.2, 1.01, 1.0), ("the same and a smooth warp of RMS 1.5 px", (5.3, -3.6), 1.2, 1.01, 1.5),
                                                 ("a jump of 2 px along the slow axis at one third of the picture", (0.0, 0.0), 0.0, 1.0, -2.0)):
        rng = np.random.default_rng(3)
        t = np.radians(angle)
        y, x = rr - n / 2, cc - n / 2
        # planted: the moved picture m(r, c) = b(r + pr, c + pc)
        pr = (np.cos(t) * y - np.sin(t) * x) * scale - y + shift[0]
        pc = (np.sin(t) * y + np.cos(t) * x) * scale - x + shift[1]
        if warp_rms > 0:
            fr, fc = ndi.gaussian_filter(rng.standard_normal(a.shape), 25.0), ndi.gaussian_filter(rng.standard_normal(a.shape), 25.0)
            k = warp_rms / np.sqrt(np.mean(fr**2 + fc**2))
            pr, pc = pr + k * fr, pc + k * fc
        if warp_rms < 0:  # a jump between two B-scans (a saccade): rows below one third are moved sideways
            pc = pc + np.where(rr > n / 3, -warp_rms, 0.0)
        moved = ndi.map_coordinates(b, [rr + pr, cc + pc], order=3, mode="reflect")
        got = reg.register(a, moved)
        # truth: registered(r, c) = moved(r + D) should be b(r, c): moved(q) = b(q + p(q)), so D + p(r + D) = 0. Error = D + p(r + D)
        qr, qc = rr + got["dr"], cc + got["dc"]
        er = got["dr"] + ndi.map_coordinates(pr, [qr, qc], order=1, mode="nearest")
        ec = got["dc"] + ndi.map_coordinates(pc, [qr, qc], order=1, mode="nearest")
        inner = np.zeros(a.shape, bool); inner[24:-24, 24:-24] = True
        err = np.hypot(er, ec)[inner]
        res = reg.residual(a, got["b"])
        lr, lc = reg.local_refine(a, moved, got["dr"], got["dc"])
        qr, qc = rr + lr, cc + lc
        er2 = lr + ndi.map_coordinates(pr, [qr, qc], order=1, mode="nearest")
        ec2 = lc + ndi.map_coordinates(pc, [qr, qc], order=1, mode="nearest")
        err2 = np.hypot(er2, ec2)[inner]
        out[f"{variant}: {label}"] = {"true_error_rms_px": float(np.sqrt(np.mean(err**2))), "true_error_p90_px": float(np.percentile(err, 90)), "true_error_share_over_1px": float(np.mean(err > 1.0)),
                                       "residual_of_blocks": {k: v for k, v in res.items() if not k.startswith("_")},
                                       "after_local_refinement_true_error_rms_px": float(np.sqrt(np.mean(err2**2))), "after_local_refinement_p90_px": float(np.percentile(err2, 90))}
for k, v in out.items():
    print(k, json.dumps(v, default=float)[:420])
(HERE.parent / "out" / "test_reg.json").write_text(json.dumps(out, indent=1, default=float))

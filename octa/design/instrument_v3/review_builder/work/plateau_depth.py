"""Does the reference column of 3.7 (unit V with a correlation along depth) give what the
built chain renders on the axis of the wide vessels of T-A9 (a)?  Log-normal law (the built
one), c = 0.45, looks_max 8, plus_one."""
import sys, math, dataclasses
import numpy as np
from scipy.special import ndtr, ndtri
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/octa_base/tests")
import octa_helpers as h
from vivarium_eye_vessels.octa import acquire as A
from vivarium_eye_vessels.octa.presets import preset, looks_gain
from vivarium_eye_vessels.octa.scene import build_scene

def reference_unit(c, looks_max, depth_um, p_looks, columns=200_000, seed=0, edge="chain"):
    """My reading of the text: full cells from the top down, cell j holds p looks, sees
    n_j = min(p, max(0, looks_max - j p)); normals smoothed along depth as the chain does
    (Gaussian of FWHM depth_um over cells of 5 um, ending 4 sigmas out, over the root of the
    sum of squared weights), from cells beyond the lumen too."""
    n = []
    j = 0
    while looks_max - j * p_looks > 0:
        n.append(min(p_looks, looks_max - j * p_looks)); j += 1
    n = np.array(n)
    w = A._depth_weights(depth_um)
    reach = len(w) // 2
    rng = np.random.default_rng(np.random.SeedSequence([seed, 7009]))
    z = rng.standard_normal((len(n) + 2 * reach, columns))
    zs = np.zeros((len(n), columns))
    for k in range(len(n)):
        zs[k] = (w[:, None] * z[k:k + 2 * reach + 1]).sum(axis=0)
    sd = math.sqrt(math.log(1 + c * c))
    u = np.clip(ndtr(zs), 1e-300, 1.0) ** (1.0 / n[:, None])
    xi = np.exp(sd * ndtri(np.clip(u, 1e-300, 1 - 1e-16)) - 0.5 * sd * sd)
    return float(xi.max(axis=0).mean()), len(n)

c, looks_max = 0.45, 8.0
print("closed form looks_gain(0.45, 8) =", round(looks_gain(c, looks_max), 4))
for depth_um in (0.0, 11.0, 18.0):
    for label, p_looks in (("p of 60 um (text)", 1 + 5 / 60), ("p of 40 um", 1 + 5 / 40), ("p of 100 um", 1 + 5 / 100)):
        unit, cells = reference_unit(c, looks_max, depth_um, p_looks)
        print(f"reference column, depth {depth_um:4.1f} um, {label:18s}: {unit:.4f} ({cells} cells)")

# the chain itself on the vessels of T-A9 (a): pieces of 10 um, top 6 to 10 um under the ILM
with np.errstate(all="raise"):
    for depth_um in (0.0, 11.0, 18.0):
        device = dataclasses.replace(preset("angiovue_3mm", **h.PATTERN), speckle_depth_um=depth_um)
        for lumen in (40.0, 60.0, 100.0):
            means = []
            for top in (6.0, 7.0, 8.0, 9.0, 10.0):
                tables = h.network([h.vessel((0.0, 0.005), 0.0, lumen, top + lumen / 2, kind=h.ARTERY)])
                made = build_scene(*tables, h.FLAT, device)
                sampled = A.cells_at_a_scans(made, device.beam_fwhm_um, 0)
                vals = []
                for seed in range(1, 9):
                    proj = A.project(made, sampled, seed, 0, c, ["all"])
                    row = proj.flow["all"][49, 10:90]
                    vals.append(row.mean())
                means.append(np.mean(vals))
            print(f"chain, depth corr {depth_um:4.1f} um, vessel {lumen:5.1f} um: mean on the axis by top 6..10 um: {[round(float(m), 4) for m in means]}  mean {np.mean(means):.4f}  (640 A-scans a top)")

"""Measures on deep-slab pictures that a loss of capillaries changes little, the same code on real scans
(OCTAGON, Topcon Triton, 3 mm, 320 pixels) and on networks drawn through the copy of the instrument prototype.

For a picture g (grey, 0 to 1), smoothed with 1 pixel; the middle (0.5 mm about the darkest spot) left out:
- alignment_150um / alignment_300um: in blocks of that size, |sum of w e^(2i theta)| / sum of w over the pixels,
  theta the direction of the structure tensor (smoothing 1.5 pixels), w its gradient energy; mean over blocks.
  0: lines run every way, 1: all one way.
- radial_cos2: energy-weighted mean of cos^2 of the angle between the line direction and the direction to the
  centre of the zone, 0.5 to 1.4 mm from it (0.5: no preference; more: lines run to the fovea).
- density_cv_300um: coefficient of variation over 300 um blocks of the mean of the picture after its trend
  (a smoothing over 600 um) is divided out: how uneven the bed is at the size of a lobule.
- lobule_wave_um: the mean wavelength, weighted by power, of the picture between 150 and 800 um.
- bright_node_per_mm2: local maxima of the picture smoothed over 25 um that stand 2 robust SD above the
  smoothing over 150 um: the centres to which capillaries converge."""
import json
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2/sprouts/work")
OCTA = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/"
UM = 3000.0 / 320


def measure(img: np.ndarray) -> dict:
    g = ndi.gaussian_filter(img.astype(float) / max(float(img.max()), 1.0), 1.0)
    n = g.shape[0]
    um = 3000.0 / n
    s = ndi.uniform_filter(g, int(round(400 / um)))
    s[: n // 4] = s[-n // 4:] = 9.0
    s[:, : n // 4] = s[:, -n // 4:] = 9.0
    ci, cj = np.unravel_index(np.argmin(s), s.shape)
    ii, jj = np.mgrid[0:n, 0:n]
    r_um = np.hypot(ii - ci, jj - cj) * um
    valid = (r_um > 500) & (ii > 4) & (ii < n - 5) & (jj > 4) & (jj < n - 5)
    gy, gx = np.gradient(g)
    jxx, jyy, jxy = (ndi.gaussian_filter(v, 1.5) for v in (gx * gx, gy * gy, gx * gy))
    energy = jxx + jyy
    # the line runs across the gradient: doubled angle of the line direction
    c2, s2 = -(jxx - jyy), -2 * jxy
    out = {}
    for size in (150, 300):
        b = int(round(size / um))
        vals = []
        for i0 in range(0, n - b + 1, b):
            for j0 in range(0, n - b + 1, b):
                sel = valid[i0:i0 + b, j0:j0 + b]
                if sel.mean() < 0.8:
                    continue
                w = energy[i0:i0 + b, j0:j0 + b][sel].sum()
                vals.append(np.hypot(c2[i0:i0 + b, j0:j0 + b][sel].sum(), s2[i0:i0 + b, j0:j0 + b][sel].sum()) / max(w, 1e-12))
        out[f"alignment_{size}um"] = float(np.mean(vals))
    ring = valid & (r_um < 1400)
    theta_line = 0.5 * np.arctan2(s2, c2)
    theta_rad = np.arctan2(ii - ci, jj - cj)
    coherence = np.hypot(c2, s2)
    out["radial_cos2"] = float((coherence[ring] * np.cos(theta_line[ring] - theta_rad[ring]) ** 2).sum() / coherence[ring].sum())
    trend = ndi.gaussian_filter(g, 600 / um / 2.355)
    flat = g / np.maximum(trend, 1e-6)
    b = int(round(300 / um))
    means = [flat[i0:i0 + b, j0:j0 + b].mean() for i0 in range(0, n - b + 1, b) for j0 in range(0, n - b + 1, b) if valid[i0:i0 + b, j0:j0 + b].mean() > 0.8]
    out["density_cv_300um"] = float(np.std(means) / np.mean(means))
    f = np.fft.fftshift(np.abs(np.fft.fft2((flat - flat.mean()) * np.hanning(n)[:, None] * np.hanning(n)[None, :])) ** 2)
    ky, kx = np.mgrid[-n // 2:n // 2, -n // 2:n // 2]
    k = np.hypot(kx, ky) / (n * um)  # cycles per um
    band = (k > 1 / 800) & (k < 1 / 150)
    out["lobule_wave_um"] = float(1.0 / ((f[band] * k[band]).sum() / f[band].sum()))
    fine, coarse = ndi.gaussian_filter(g, 25 / um / 2.355), ndi.gaussian_filter(g, 150 / um / 2.355)
    d = fine - coarse
    sd = 1.4826 * np.median(np.abs(d[valid] - np.median(d[valid])))
    peaks = (d == ndi.maximum_filter(d, size=int(round(60 / um)) | 1)) & (d > 2 * sd) & valid
    out["bright_node_per_mm2"] = float(peaks.sum() / (valid.sum() * um * um * 1e-6))
    return out


def summary(rows: list[dict]) -> dict:
    return {k: {"median": float(np.median([r[k] for r in rows])), "q1": float(np.quantile([r[k] for r in rows], 0.25)), "q3": float(np.quantile([r[k] for r in rows], 0.75)), "n": len(rows)} for k in rows[0]}


def real_deep(limit: int = 36) -> list[np.ndarray]:
    import glob
    files = sorted(glob.glob(OCTA + "data/octagon/unpacked/OCTAGON2.0/health_labeled/*/*/*/angio3prof.tif"))[:limit]
    out = []
    for f in files:
        with Image.open(f) as im:
            out.append(np.asarray(im.convert("L")))
    return out


if __name__ == "__main__":
    import renderlib as RL
    result = {"real_octagon_healthy": summary([measure(a) for a in real_deep()])}
    for name, pattern, seeds in (("sprouts", sys.argv[1], range(6001, 6009)), ("units_round1_eye6001", sys.argv[2], (6001,))):
        for cut in ("device depth rule", "bed label"):
            for lose in (False, True):
                rows = []
                for seed in seeds:
                    prefix = pattern.format(seed=seed)
                    shot = RL.render(prefix, "triton_3mm", seed=1, lose=lose, strengths={"motion": 0.0}) if cut == "device depth rule" else RL.render_label(prefix, "triton_3mm", seed=1, lose=lose, strengths={"motion": 0.0})
                    rows.append(measure(np.asarray(shot.images["deep"])))
                result[f"{name} | {cut} | {'after the crude loss' if lose else 'every capillary'}"] = summary(rows)
                print(name, cut, lose, {k: round(v["median"], 3) for k, v in result[f"{name} | {cut} | {'after the crude loss' if lose else 'every capillary'}"].items()}, flush=True)
    print("real", {k: (round(v["median"], 3), round(v["q1"], 3), round(v["q3"], 3)) for k, v in result["real_octagon_healthy"].items()})
    json.dump(result, open(sys.argv[3], "w"), indent=1)

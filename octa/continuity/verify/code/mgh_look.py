"""The law of one look against a real complex OCT volume (the coordinator's note of 16:02): the raw volume of a
healthy fovea of a custom swept-source system (figshare 30334420; no licence stated, "MIT" is the licence of the authors' code; 240 positions x 4 repeats, about 5
ms apart, 448 A-lines, 300 depth samples, complex). Not an AngioVue or a Triton: this tests the form of the law
of the decorrelation estimate of one pair of repeats, not a preset's number.

    python -I mgh_look.py PATH_TO_tomRaw.mat OUT.json [first_position] [positions]

Per position: the four repeats are aligned in depth (one sub-pixel shift per B-scan from the mean depth
profile, applied as a phase ramp); D_ij = 1 - mean over bands of 2 A_i A_j / (A_i^2 + A_j^2) for the pairs (1,2)
and (3,4), which share no scan, with 1 band (full spectrum) and with 4 bands cut from the occupied part of the
transform along depth. Voxels are classed by their neighbours in the slow direction only: "flow" where the
decorrelation of all three pairs, smoothed over 5 x 5 voxels, is at least 0.15 in the position before AND in the
position after (23 um away: other speckle, the same vessel if it runs across the B-scans); "static" where both
are under 0.04; always at least 8 times the noise power (or the factor given as the fifth argument). The estimates of the voxel itself are not used to class it.
For each class: mean of D, SD of one estimate from Var(D12 - D34) / 2, CV, share of estimates under half and
under a third of the class mean, and of the log of the ratio D12 / D34 (which does not depend on the level of a
voxel) the SD, the kurtosis and the share beyond log 3; beside them what two draws of a log-normal law, of the
model part's law (the mean of P Weibull variates) and of the speckle Monte Carlo give at the same CV.
"""
import json
import sys
import time

import numpy as np
from scipy import ndimage as ndi
from scipy.special import gamma as gamma_fn

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import h5c

path, out_path = sys.argv[1], sys.argv[2]
first = int(sys.argv[3]) if len(sys.argv) > 3 else 80
count = int(sys.argv[4]) if len(sys.argv) > 4 else 80
SNR = float(sys.argv[5]) if len(sys.argv) > 5 else 8.0  # least power of a voxel over the noise power
BANDS = 4


def align(z: np.ndarray) -> np.ndarray:
    """Repeats 1..3 shifted in depth onto repeat 0 (one shift per B-scan, sub-pixel)."""
    prof = (np.abs(z) ** 2).mean(axis=1)
    n = z.shape[2]
    k = np.fft.fftfreq(n)
    out = z.copy()
    ref = np.fft.fft(prof[0] - prof[0].mean())
    for r in range(1, z.shape[0]):
        cc = np.fft.ifft(ref * np.conj(np.fft.fft(prof[r] - prof[r].mean()))).real
        cc = np.r_[cc[-6:], cc[:7]]  # lags -6..6
        i = int(np.argmax(cc))
        sub = 0.0
        if 0 < i < 12:
            den = cc[i - 1] - 2 * cc[i] + cc[i + 1]
            sub = 0.0 if den >= 0 else 0.5 * (cc[i - 1] - cc[i + 1]) / den
        shift = i - 6 + sub
        out[r] = np.fft.ifft(np.fft.fft(z[r], axis=1) * np.exp(-2j * np.pi * k * shift)[None, :], axis=1)
    return out


def split(z: np.ndarray, bands: int) -> np.ndarray:
    """Amplitudes of `bands` sub-bands of the occupied part of the transform along depth (bins -48..48)."""
    f = np.fft.fft(z, axis=-1)
    n = z.shape[-1]
    bins = np.fft.fftfreq(n) * n
    edges = np.linspace(-48.0, 48.0, bands + 1)
    out = []
    for b in range(bands):
        centre, half = 0.5 * (edges[b] + edges[b + 1]), 0.5 * (edges[b + 1] - edges[b])
        w = np.where(np.abs(bins - centre) <= half, np.cos(0.5 * np.pi * (bins - centre) / half) ** 2, 0.0)
        out.append(np.abs(np.fft.ifft(f * w, axis=-1)))
    return np.stack(out)


def dec(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return 1.0 - 2.0 * a * b / (a * a + b * b + 1e-30)


store = []
t0 = time.time()
with h5c.Complex4D(path, "tomRaw") as d:
    noise = None
    for p in range(first, first + count):
        z = d.read(0, 4 * p, 4 * p + 4)
        if noise is None:
            noise = float((np.abs(z[:, :, :40]) ** 2).mean())
        z = align(z)
        a = np.abs(z)
        power = (a**2).mean(axis=0)
        d1 = np.stack([dec(a[0], a[1]), dec(a[2], a[3])])
        mid = dec(a[1], a[2])
        s = split(z, BANDS)  # (bands, 4, x, z)
        d4 = np.stack([dec(s[:, 0], s[:, 1]).mean(axis=0), dec(s[:, 2], s[:, 3]).mean(axis=0)])
        mid4 = dec(s[:, 1], s[:, 2]).mean(axis=0)
        smooth = ndi.uniform_filter((d1[0] + d1[1] + mid) / 3.0, size=5)
        store.append({"power": power, "d1": np.concatenate([d1, mid[None]]).astype(np.float32), "d4": np.concatenate([d4, mid4[None]]).astype(np.float32), "smooth": smooth.astype(np.float32)})
        if (p - first) % 20 == 0:
            print(f"position {p}: {time.time() - t0:.0f} s", flush=True)

sel = {"flow": {"d1": [], "d4": []}, "static": {"d1": [], "d4": []}}
for i in range(1, len(store) - 1):
    before, here, after = store[i - 1], store[i], store[i + 1]
    bright = (here["power"] > SNR * noise)
    inner = np.zeros_like(bright)
    inner[:, 64:240] = True  # above the bright outer bands (the brightest depth sample is 249)
    flow = bright & inner & (before["smooth"] >= 0.15) & (after["smooth"] >= 0.15)
    static = bright & inner & (before["smooth"] < 0.04) & (after["smooth"] < 0.04)
    for name, mask in (("flow", flow), ("static", static)):
        sel[name]["d1"].append(here["d1"][:, mask])
        sel[name]["d4"].append(here["d4"][:, mask])

rng = np.random.default_rng(5)


def three_pairs(x: np.ndarray) -> dict:
    """x: (3, n): the estimates of the pairs (1,2), (3,4) and (2,3) of one voxel. The spread of the mean of the three
    within a voxel: (3 s2 + 4 c) / 9, s2 the variance of one estimate within a voxel (from the two pairs that share
    no scan), c the covariance within a voxel of two pairs that share a scan (their covariance less that of the two
    pairs that share none, which is the spread between voxels)."""
    m = float(x.mean())
    between = float(np.cov(x[0], x[1])[0, 1])
    s2 = float(np.var(x[0] - x[1]) / 2.0)
    c = 0.5 * float(np.cov(x[0], x[2])[0, 1] + np.cov(x[1], x[2])[0, 1]) - between
    return {"cv_of_one_pair": float(np.sqrt(s2) / m), "correlation_of_two_pairs_that_share_a_scan": c / s2, "cv_of_the_mean_of_the_three_pairs_of_four_scans": float(np.sqrt(max(3 * s2 + 4 * c, 0.0) / 9.0) / m),
            "cv_if_the_three_were_independent": float(np.sqrt(s2 / 3.0) / m)}


def pair_stats(x: np.ndarray) -> dict:
    """x: (2, n) two independent estimates per voxel."""
    x = x[:2]
    m = float(x.mean())
    s = float(np.sqrt(np.var(x[0] - x[1]) / 2.0))
    ok = (x[0] > 1e-6) & (x[1] > 1e-6)
    l = np.log(x[0][ok] / x[1][ok])
    return {"n": int(x.shape[1]), "mean": m, "sd_of_one_estimate": s, "cv": s / m if m > 0 else None, "under_half_of_mean": float((x < 0.5 * m).mean()), "under_third_of_mean": float((x < m / 3.0).mean()),
            "log_ratio_sd": float(l.std()), "log_ratio_kurtosis": float(((l - l.mean()) ** 4).mean() / l.var() ** 2), "log_ratio_beyond_log3": float((np.abs(l) > np.log(3.0)).mean())}


def weibull_shape(cv: float) -> float:
    lo, hi = 0.2, 50.0
    for _ in range(80):
        k = 0.5 * (lo + hi)
        c = np.sqrt(gamma_fn(1 + 2 / k) / gamma_fn(1 + 1 / k) ** 2 - 1)
        lo, hi = (k, hi) if c > cv else (lo, k)
    return 0.5 * (lo + hi)


def reference(cv: float, bands: int) -> dict:
    n = 400000
    sd = np.sqrt(np.log(1 + cv * cv))
    ln = np.exp(sd * rng.standard_normal((2, n)) - sd * sd / 2)
    wb = rng.weibull(weibull_shape(cv), size=(2, n))
    wb /= wb.mean()
    def cn(shape):
        return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2)
    mc = np.stack([dec(np.abs(cn((n, bands))), np.abs(cn((n, bands)))).mean(axis=1) for _ in range(2)])  # pure flow, independent bands
    return {"log_normal_of_this_cv": pair_stats(ln), "weibull_of_this_cv (the model part's law for one pair)": pair_stats(wb), f"speckle_monte_carlo_pure_flow_{bands}_independent_bands": pair_stats(mc)}


out = {"positions": [first, first + count], "noise_power": noise, "bands": BANDS, "least_power_over_noise": SNR}
for name in ("flow", "static"):
    for key, bands in (("d1", 1), ("d4", BANDS)):
        x = np.concatenate(sel[name][key], axis=1).astype(np.float64)
        st = pair_stats(x)
        entry = {"measured": st, "three_pairs": three_pairs(x)}
        print(name, bands, "band(s), three pairs:", {k: round(v, 3) for k, v in entry["three_pairs"].items()}, flush=True)
        if name == "flow":
            entry["references"] = reference(st["cv"], bands)
        out[f"{name}, {bands} band(s)"] = entry
        print(name, bands, "band(s):", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in st.items()}, flush=True)
        if name == "flow":
            for rname, r in entry["references"].items():
                print("     ", rname, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != "n"})
json.dump(out, open(out_path, "w"), indent=1)

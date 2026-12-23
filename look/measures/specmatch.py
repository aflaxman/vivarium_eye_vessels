"""The spectrum of a picture (at the tissue scale of greys) and a filter that gives a picture the radial spectrum of another.
python specmatch.py show NAME=PIC ...            | python specmatch.py match IN.png TARGET.png OUT.png"""
import sys
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from uneven import at_the_tissue, grey, reference
E = np.r_[0.01, 0.02, 0.03, np.arange(0.04, 0.721, 0.02)]


def spectrum(p, side=100, step=50):
    """Mean power by frequency (cycles a pixel) over windows."""
    n = p.shape[0]; w = np.hanning(side + 2)[1:-1]; w = w[:, None] * w[None]
    f = np.fft.fftfreq(side); fy, fx = np.meshgrid(f, f, indexing="ij"); r = np.hypot(fx, fy); total = 0.0; c = 0
    for i in range(0, n - side + 1, step):
        for j in range(0, n - side + 1, step):
            q = p[i : i + side, j : j + side]; q = (q - (q * w).sum() / w.sum()) * w
            total = total + np.abs(np.fft.fft2(q)) ** 2; c += 1
    total = total / c / (w**2).sum()
    mid = 0.5 * (E[:-1] + E[1:]); val = np.array([total[(r >= a) & (r < b)].mean() if ((r >= a) & (r < b)).any() else np.nan for a, b in zip(E[:-1], E[1:])])
    ok = np.isfinite(val)
    return mid[ok], val[ok]


def matched(path, target, rounds=3):
    t = at_the_tissue(grey(target), reference).astype(float); f, want = spectrum(t)
    p = at_the_tissue(grey(path), reference).astype(float)
    n = p.shape[0]
    k = np.fft.fftfreq(n); fy, fx = np.meshgrid(k, k, indexing="ij"); r = np.hypot(fx, fy)
    for _ in range(rounds):
        g, have = spectrum(p)
        gain = nd.gaussian_filter1d(0.5 * np.log(want / have), 1.0); gain = np.clip(gain, -0.9, 0.9)
        H = np.exp(np.interp(r, f, gain)); H[0, 0] = 1.0
        q = np.fft.ifft2(np.fft.fft2(p) * H).real
        p = at_the_tissue(np.clip(np.round(q), 0, 255).astype(np.uint8), reference).astype(float)
    return p.astype(np.uint8)


if __name__ == "__main__":
    if sys.argv[1] == "show":
        rows = {g.split("=", 1)[0]: spectrum(at_the_tissue(grey(g.split("=", 1)[1]), reference).astype(float)) for g in sys.argv[2:]}
        f = next(iter(rows.values()))[0]
        print("cycles/px " + "".join(f"{n[:8]:>9s}" for n in rows))
        for k in range(len(f)):
            print(f"{f[k]:9.3f} " + "".join(f"{10 * np.log10(v[1][k]):9.1f}" for v in rows.values()))
    else:
        Image.fromarray(matched(sys.argv[2], sys.argv[3])).save(sys.argv[4])

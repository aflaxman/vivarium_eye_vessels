"""clean_lines.py : the vessels of the mean of two real scans, freed of the noise that a mean of two still holds: at every place the picture is averaged along the direction of the line there (a Gauss of LONG pixels along, next to nothing across), and what is no line sinks to the ground. -> /dev/shm/d/real_means/lines/goodNNN.npy (grey 0..255) and .png. Stays on the machine."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage
PAIRS = ["good053", "good062", "good068", "good074", "good077"]; out = "/dev/shm/d/real_means/lines"; os.makedirs(out, exist_ok=True)


def kernel(theta, along, across, half=9, line=False):
    y, x = np.mgrid[-half:half + 1, -half:half + 1].astype(float); u, v = x * np.cos(theta) + y * np.sin(theta), -x * np.sin(theta) + y * np.cos(theta); k = np.exp(-.5 * (u / along) ** 2)
    k = k * ((1 - (v / across) ** 2) * np.exp(-.5 * (v / across) ** 2)) if line else k * np.exp(-.5 * (v / across) ** 2); return k / (np.abs(k).sum() / 2 if line else k.sum())


def lines(m, along=2.6):
    n = 24; th = np.arange(n) * np.pi / n; R = np.stack([ndimage.convolve(m, kernel(t, 1.9, 1.05, line=True), mode="reflect") for t in th]); R = ndimage.gaussian_filter1d(R, 1.0, axis=0, mode="wrap"); D = np.stack([ndimage.convolve(m, kernel(t, along, .38), mode="reflect") for t in th]); k = R.argmax(0); r = np.take_along_axis(R, k[None], 0)[0]; d = np.take_along_axis(D, k[None], 0)[0]; return d, r


if __name__ == "__main__":
    from skimage.measure import label
    for name in PAIRS:
        m = np.asarray(Image.open(f"/dev/shm/d/real_means/saved/{name}_deep.png").convert("L"), float); d, r = lines(m, 1.7); ms = ndimage.gaussian_filter(m, .75); d = np.sqrt(np.maximum(d, 0) * np.maximum(ms, 0)); d = np.minimum(d, 1.35 * ms); yy, xx = np.mgrid[:300, :300]; soft = ndimage.gaussian_filter(m, 5); low = soft < .52 * np.median(soft); lab = label(low); c = lab[140:160, 140:160]; k = np.bincount(c[c > 0]).argmax() if (c > 0).any() else 0; middle = ndimage.binary_dilation(ndimage.binary_opening(lab == k, iterations=3), iterations=2) if k else np.zeros_like(low)
        noise = np.median(np.abs(r[middle] - np.median(r[middle]))) * 1.48 if middle.sum() > 200 else 2.0; t = np.median(r[middle]) if middle.sum() > 200 else 3.0; w = np.clip((r - t) / (3.0 * noise + 4.0), 0, 1); ground = ndimage.gaussian_filter(ndimage.percentile_filter(m, 20, size=11), 3); o = w * d + (1 - w) * np.minimum(ground, d); o = np.where(ndimage.binary_erosion(middle, iterations=2), 0.0, o); np.save(f"{out}/{name}.npy", o); np.save(f"{out}/{name}_middle.npy", middle); Image.fromarray(np.clip(np.rint(o), 0, 255).astype(np.uint8)).save(f"{out}/{name}.png"); print(name, "middle mm2", round(middle.sum() * 1e-4, 3), "noise", round(noise, 2), "t", round(t, 2), "mean", round(m.mean(), 1), round(o.mean(), 1), "share of line", round((w > .5).mean(), 2))

"""Radial power spectra of squares, real and simulated: how band-limited is the ground?

Every picture is brought to one distribution of greys; squares of 1 mm off the centre; Hann window;
the wide vessels are left in and, in a second reading, painted out (replaced by the median of the
ground), so that the ground alone is read. Printed: the share of the power in bands of wavelength,
and the wavelength of the peak of k * P(k).
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import CORNERS, at_the_greys, grey  # noqa: E402

REAL = HERE.parent / "controls_19"
PRINTS = HERE.parent / "look10_reader_kit" / "real"
KIT = HERE.parent / "look18_reader_kit"
MINE = HERE / "mine" / "pictures"
reference = grey(str(REAL / "terheyden.png"))
pictures = {
    "sacconi": PRINTS / "real_1.png", "singer": PRINTS / "real_2.png",
    "terheyden": REAL / "terheyden.png", "zheng": REAL / "zheng.png",
    "kawai": REAL / "kawai_234um_scale.png",
    "package device": KIT / "set_1" / "b.png", "package thin": KIT / "set_3" / "b.png",
    "aa_c device": KIT / "set_1" / "h.png", "aa_c thin": KIT / "set_3" / "h.png",
    "wm_a device": MINE / "wm_a__device.png", "wm_a thin": MINE / "wm_a__thin.png",
    "wm_c thin": MINE / "wm_c__thin.png",
    "wx_a device": MINE / "wx_a__device.png", "wx_a thin": MINE / "wx_a__thin.png",
}
for given in sys.argv[1:]:
    name, path = given.split("=", 1)
    pictures[name] = Path(path)
edges = [2000, 330, 200, 120, 80, 60, 48, 40, 34, 29, 25, 20]
print("share of the power by wavelength in um; ground alone (wide vessels painted out)")
print(f"{'':16s}" + "".join(f"{a:>5d}-{b:<4d}" for a, b in zip(edges[:-1], edges[1:])) + "  peak of kP")
for name, path in pictures.items():
    picture = at_the_greys(grey(str(path)), reference).astype(float) / 255.0
    high, wide = picture.shape
    wide_vessel = ndimage.gaussian_filter(picture, 2.6) > 0.62
    wide_vessel = ndimage.binary_dilation(wide_vessel, iterations=2)
    corners = CORNERS if wide == 300 else [(c, r) for r in (0, high - 100) for c in (0, wide - 100)]
    total = np.zeros((100, 51))
    window = np.outer(np.hanning(100), np.hanning(100))
    for x, y in corners:
        cut = picture[y : y + 100, x : x + 100].copy()
        mask = wide_vessel[y : y + 100, x : x + 100]
        ground = cut[~mask]
        cut[mask] = ground.mean()
        cut = (cut - ground.mean()) * window
        total += np.abs(np.fft.rfft2(cut)) ** 2 / ground.std() ** 2
    ky = np.fft.fftfreq(100, 0.01)[:, None]
    kx = np.fft.rfftfreq(100, 0.01)[None, :]
    k = np.hypot(kx, ky)
    weight = np.ones_like(total)
    weight[:, 1:50] = 2.0
    power = total * weight
    inside = (k > 0) & (k <= 1000.0 / edges[-1])
    share = [
        power[(k > 1000.0 / a) & (k <= 1000.0 / b)].sum() / power[inside].sum()
        for a, b in zip(edges[:-1], edges[1:])
    ]
    rings = np.arange(1.5, 50, 1.5)
    ring_power = np.array([power[(k >= r - 1.5) & (k < r + 1.5)].sum() for r in rings])
    ring_power = ndimage.gaussian_filter1d(ring_power, 1.0)
    print(f"{name:16s}" + "".join(f"{100 * s:9.1f}" + " " for s in share)
          + f"  {1000.0 / rings[ring_power.argmax()]:.0f} um")

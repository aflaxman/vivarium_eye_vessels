"""A probe: what does the spectrum alone do to the look?

For a simulated picture the filter that turns its mean ground spectrum into that of the five real
prints is found (one curve of the wavelength, no direction, no phase), applied to the whole picture,
and the picture is written again at 300 pixels. It also prints the curve.

    python filter_probe.py OUT_FOLDER NAME=PICTURE [...]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_tiles import CORNERS, at_the_greys, grey  # noqa: E402

REAL = HERE.parent / "controls_19"
PRINTS = HERE.parent / "look10_reader_kit" / "real"
reference = grey(str(REAL / "terheyden.png"))
RINGS = np.arange(1.0, 51.0, 1.0)


def ground_spectrum(picture: np.ndarray) -> np.ndarray:
    high, wide = picture.shape
    vessel = ndimage.binary_dilation(ndimage.gaussian_filter(picture, 2.6) > 0.62, iterations=2)
    corners = CORNERS if wide == 300 else [(c, r) for r in (0, high - 100) for c in (0, wide - 100)]
    window = np.outer(np.hanning(100), np.hanning(100))
    total = np.zeros((100, 100))
    for x, y in corners:
        cut = picture[y : y + 100, x : x + 100].copy()
        mask = vessel[y : y + 100, x : x + 100]
        ground = cut[~mask]
        cut[mask] = ground.mean()
        total += np.abs(np.fft.fft2((cut - ground.mean()) * window)) ** 2
    k = np.hypot(np.fft.fftfreq(100, 0.01)[:, None], np.fft.fftfreq(100, 0.01)[None, :])
    mean = np.array([total[(k >= r - 1.0) & (k < r + 1.0)].mean() for r in RINGS])
    return ndimage.gaussian_filter1d(np.log(mean), 1.0) - np.log(total[(k > 3) & (k < 45)].sum())


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    real = [PRINTS / "real_1.png", PRINTS / "real_2.png", REAL / "terheyden.png", REAL / "zheng.png"]
    wanted = np.mean(
        [ground_spectrum(at_the_greys(grey(str(p)), reference) / 255.0) for p in real], axis=0
    )
    for given in sys.argv[2:]:
        name, path = given.split("=", 1)
        picture = at_the_greys(grey(path), reference) / 255.0
        gain = np.exp(0.5 * (wanted - ground_spectrum(picture)))
        gain = np.clip(gain, 0.4, 2.5)
        print(name, "gain at 200, 100, 67, 50, 40, 33, 29, 25, 22 um:",
              " ".join(f"{np.interp(1000.0 / w, RINGS, gain):.2f}" for w in (200, 100, 67, 50, 40, 33, 29, 25, 22)))
        padded = np.pad(picture, 60, mode="reflect")
        k = np.hypot(np.fft.fftfreq(padded.shape[0], 0.01)[:, None], np.fft.fftfreq(padded.shape[1], 0.01)[None, :])
        h = np.interp(k, RINGS, gain)
        h[0, 0] = 1.0
        done = np.real(np.fft.ifft2(np.fft.fft2(padded) * h))[60:-60, 60:-60]
        low, top = np.percentile(done, [0.2, 99.8])
        done = np.clip((done - low) / (top - low), 0.0, 1.0)
        Image.fromarray(np.rint(255 * done).astype(np.uint8)).save(out / f"{name}.png")


if __name__ == "__main__":
    main()

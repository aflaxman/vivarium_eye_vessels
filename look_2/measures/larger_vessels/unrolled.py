"""The edge of the vessel-free middle unrolled: python unrolled.py OUT.png NAME=PICTURE ...  Every strip: along the outline (4 mm at the most, 2 um... at 4 um a px) by distance from it (-60 to 340 um, the middle below)."""
import sys
sys.path.insert(0, "/dev/shm/look2")
from larger import *
from PIL import Image, ImageDraw
from skimage.measure import find_contours


def strip_of(raw, lo=-60.0, hi=340.0, px=4.0):
    p = at_the_tissue(raw, REF).astype(float); m, big, um = middle_of(p); c = max(find_contours(nd.gaussian_filter(m.astype(float), 25 / um), 0.5), key=len) * um; step = np.hypot(*np.diff(c, axis=0).T); s = np.concatenate([[0], np.cumsum(step)]); n = int(s[-1] / px); q = np.column_stack([np.interp(np.arange(n) * px, s, c[:, i]) for i in (0, 1)]); d = np.roll(nd.gaussian_filter1d(q, 6, axis=0, mode="wrap"), -1, 0) - np.roll(nd.gaussian_filter1d(q, 6, axis=0, mode="wrap"), 1, 0); d /= np.hypot(*d.T)[:, None]; normal = np.column_stack([-d[:, 1], d[:, 0]]); mid = np.argwhere(m).mean(0) * um
    if ((q - mid) * normal).sum() < 0: normal = -normal
    away = np.arange(lo, hi, px); yy = q[:, 0][None] + away[::-1, None] * normal[:, 0][None]; xx = q[:, 1][None] + away[::-1, None] * normal[:, 1][None]; fine = nd.zoom(p, 4, order=3); f = 2.5; return nd.map_coordinates(fine, [yy / f, xx / f], order=1, mode="constant"), s[-1] / 1000


if __name__ == "__main__":
    out = sys.argv[1]; tiles = []
    for a in sys.argv[2:]:
        n, f = a.split("=", 1); t, l = strip_of(G(f)); tiles.append((f"{n}  {l:.2f} mm round", t))
    w = max(t.shape[1] for _, t in tiles); w = min(w, 900); h = tiles[0][1].shape[0]; k = 2; sheet = Image.new("L", (w * k, len(tiles) * (h * k + 16)), 255); d = ImageDraw.Draw(sheet)
    for i, (n, t) in enumerate(tiles): sheet.paste(Image.fromarray(np.clip(t[:, :w], 0, 255).astype(np.uint8)).resize((min(t.shape[1], w) * k, h * k), Image.BICUBIC), (0, i * (h * k + 16) + 14)); d.text((2, i * (h * k + 16) + 1), n, fill=0)
    sheet.save(out)

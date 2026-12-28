"""rim_polar.py OUT N PICTURE... : the ring about the dark middle unrolled: across, the way round; down, the distance from the middle's edge
(from 0.25 mm inside to 0.55 mm outside, by a smoothed outline). One strip a picture, one above the other."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
out, n, ps = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
strips = []
for p in ps:
    a = np.asarray(Image.open(p).convert("L"), float); s = a.shape[0]; mm = s / 3.0
    g = ndimage.gaussian_filter(a, 0.045 * mm); yy, xx = np.mgrid[:s, :s]
    near = np.hypot(yy - s / 2, xx - s / 2) < 0.6 * mm
    big = ndimage.gaussian_filter(a, 0.15 * mm); cy, cx = np.unravel_index(np.argmin(np.where(near, big, 1e9)), g.shape)
    far = np.hypot(yy - cy, xx - cx); level = 0.5 * np.median(g[(far > 0.7 * mm) & (far < 1.1 * mm)])
    t = np.linspace(0, 2 * np.pi, 720, endpoint=False); r = np.arange(0.05, 1.2, 0.01) * mm
    prof = ndimage.map_coordinates(g, [cy + r[:, None] * np.sin(t), cx + r[:, None] * np.cos(t)], order=1)
    edge = np.array([r[np.argmax(c > level)] if (c > level).any() else r[-1] for c in prof.T])
    edge = ndimage.median_filter(edge, 61, mode="wrap"); edge = ndimage.gaussian_filter1d(edge, 15, mode="wrap")
    way = np.concatenate([[0], np.cumsum(np.hypot(np.diff(edge * np.cos(t), append=edge[0]), np.diff(edge * np.sin(t), append=0)))])
    L = way[-1] / mm; w = int(n * L); tt = np.interp(np.arange(w) / n * mm, way, np.append(t, 2 * np.pi)); ee = np.interp(tt, np.append(t, 2 * np.pi), np.append(edge, edge[0]))
    d = np.arange(-0.25, 0.55, 1.0 / n) * mm
    strip = ndimage.map_coordinates(a, [cy + (ee + d[:, None]) * np.sin(tt), cx + (ee + d[:, None]) * np.cos(tt)], order=3).clip(0, 255)
    strips.append((p, strip, L))
W = Image.new("L", (max(s.shape[1] for _, s, _ in strips), sum(s.shape[0] + 8 for _, s, _ in strips)), 255); d = ImageDraw.Draw(W); y = 0
for p, s, L in strips:
    W.paste(Image.fromarray(s.astype(np.uint8)), (0, y)); t = "/".join(p.split("/")[-2:]).replace("_deep.png", "") + f"  way round {L:.1f} mm"
    d.rectangle((0, y, 7 * len(t), y + 12), fill=0); d.text((2, y), t, fill=255); y += s.shape[0] + 8
W.save(out); print(W.size)

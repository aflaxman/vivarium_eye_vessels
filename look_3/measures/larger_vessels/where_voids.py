"""Where the dark voids lie: distance of the middle of every empty circle of 35 um and more to the nearest larger vessel (wall), and a sheet: python where_voids.py OUT.png NAME=PIC ..."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path[:0] = ["/dev/shm/look2", "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from outline import G, REF, at_the_tissue, middle_of
out, tiles = sys.argv[1], []
for g in sys.argv[2:]:
    n, path = g.split("=", 1); p = at_the_tissue(G(path), REF).astype(float); m, big, um = middle_of(p); away = nd.distance_transform_edt(~m) * um; dark = big < 70; dark[:, 0] = dark[:, -1] = dark[0] = dark[-1] = True; d = nd.distance_transform_edt(dark) * um; h, w = d.shape
    yy, xx = np.mgrid[:h, :w]; border = np.minimum(np.minimum(yy, xx), np.minimum(h - 1 - yy, w - 1 - xx)) * um; k = (d >= 35) & (away > 150) & (border >= 35); lab, c = nd.label(k); z = w / 300; soft = nd.gaussian_filter(big, 1.0 * z); wide = nd.binary_opening(soft > 150, structure=np.ones((3, 3)), iterations=max(1, int(0.9 * z))); lab2, c2 = nd.label(wide); size = np.bincount(lab2.ravel()) * um**2; wide &= size[lab2] > 4000; to = nd.distance_transform_edt(~wide) * um
    at = nd.maximum_position(d, lab, range(1, c + 1)); q = np.array([to[a] for a in at]); r = np.array([d[a] for a in at]); rr = away[tuple(np.array(at).T)] if c else np.array([])
    allto = to[(away > 150)]; print(f"{n:12s} {c:3d} voids; nearest larger vessel (from the middle of the void to its wall): quartiles {np.percentile(q, (25, 50, 75)).round(0) if c else '-'}, any place {np.percentile(allto, (25, 50, 75)).round(0)}; share nearer than 55 um {np.mean(q < 55) if c else 0:.2f} (any place {np.mean(allto < 55):.2f}); from the middle's edge median {np.median(rr) if c else 0:.0f}")
    rgb = np.stack([big] * 3, -1).clip(0, 255); ring = (nd.distance_transform_edt(~k) * um <= 35) & (nd.distance_transform_edt(~k) * um > 28); rgb[ring] = (255, 80, 60); tiles.append(Image.fromarray(rgb.astype(np.uint8)).resize((600, 600)))
s = Image.new("RGB", (606 * min(3, len(tiles)), 606 * ((len(tiles) + 2) // 3)))
for i, t in enumerate(tiles): s.paste(t, (606 * (i % 3), 606 * (i // 3)))
s.save(out)

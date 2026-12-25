"""Pictures of the page, version 137: whole deep pictures, squares of 1.5 mm about the dark middle, squares of 0.8 mm about the strongest gathering point (stars_now.py) that has room for them."""
import sys; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from stars_now import tensor, score, CORNER, yy, xx
from grain_mid import middle
N = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"; P = N + "updates/fit_progress/img/v137_"; D = "/dev/shm/look2/"; C = N + "capillary_look/"
V = {"real_1": C + "controls_deep/sacconi.png", "real_2": C + "controls_deep/singer.png", "before": D + "pb/pb_127_deep.png", "now": D + "pk2/pk_127_deep.png"}
def square(im, y, x, half, name):   # places in units of 300 picture points
    f = im.width / 300; im.crop((round((x - half) * f), round((y - half) * f), round((x + half) * f), round((y + half) * f))).resize((600, 600), Image.LANCZOS).save(P + name + ".png", optimize=True)
for n, f in V.items():
    im = Image.open(f).convert("L"); d = np.asarray(im, float); assert d.shape == (300, 300), d.shape
    im.resize((600, 600), Image.LANCZOS).save(P + "deep_" + n + ".png", optimize=True)
    m, um = middle(d / 255.); y, x = nd.center_of_mass(m); y, x = np.clip((y, x), 75, 225); square(im, y, x, 75, "centre_" + n)
    o = nd.distance_transform_edt(~m) * um; w = d[(o > 300) & ~CORNER].mean(); l, t = tensor(d / w); s = score(l * (o > 0), t, 20, 160)
    ok = (o > 400) & (np.minimum.reduce([yy, xx, 299 - yy, 299 - xx]) >= 42) & ~nd.binary_dilation(CORNER, iterations=40); s = np.where(ok, s, -1); a, b = np.unravel_index(s.argmax(), s.shape)
    g = nd.gaussian_filter(d, 2.)[a - 4:a + 5, b - 4:b + 5]; q = np.unravel_index(g.argmax(), g.shape); a, b = np.clip((a - 4 + q[0], b - 4 + q[1]), 40, 260); square(im, a, b, 40, "star_" + n)
    print(n, "middle at", round(y), round(x), "star at", a, b, "score %.3f" % s.max())
    if n == "now":
        e = Image.open(f.replace(".png", ".export.png")).convert("L"); print("export", e.size); e.resize((600, 600), Image.LANCZOS).save(P + "deep_now_export.png", optimize=True); square(e, y, x, 75, "centre_now_export")

"""Squares of 0.8 mm about the strongest gathering point of a deep picture (stars_now.py) that has room for them."""
import sys; sys.path[:0] = ["/dev/shm/look2"]
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from stars_now import tensor, score, CORNER, yy, xx
from grain_mid import middle
N = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/"; P = N + "updates/fit_progress/img/v137_"; C = N + "capillary_look/"
V = {"real_1": C + "controls_deep/sacconi.png", "real_2": C + "controls_deep/singer.png", **{f"sim_{e}": f"/dev/shm/look2/pk2/pk_{e}_deep.png" for e in range(168, 177)}}
s_ = Image.new("L", (len(V) * 310, 310), 255)
for i, (n, f) in enumerate(V.items()):
    im = Image.open(f).convert("L"); d = np.asarray(im, float); m, um = middle(d / 255.); o = nd.distance_transform_edt(~m) * um; w = d[(o > 300) & ~CORNER].mean(); l, t = tensor(d / w); s = score(l * (o > 0), t, 20, 160)
    ok = (o > 60) & (np.minimum.reduce([yy, xx, 299 - yy, 299 - xx]) >= 40) & ~nd.binary_dilation(CORNER, iterations=40); s = np.where(ok, s, -1); a, b = np.unravel_index(s.argmax(), s.shape)
    q = im.crop((b - 40, a - 40, b + 40, a + 40)).resize((600, 600), Image.LANCZOS); q.save(P + "star_" + n + ".png", optimize=True); s_.paste(q.resize((300, 300)), (i * 310 + 5, 5)); print(n, "score %.3f" % s.max(), "at", a, b, "from the rim %.0f um" % o[a, b])
s_.save("/dev/shm/look2/sheet_stars137.jpg", quality=88)

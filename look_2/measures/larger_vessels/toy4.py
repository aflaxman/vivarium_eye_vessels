import sys
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from toy3 import *
from grain_threads import oriented, ranked
from PIL import Image
print("prints                       2.21  14.83  20.37    .74   2.11   8.35  18.05    .48    .16 |   .40    .90   1.80   2.89   4.79   9.3 | .40 || along .56 .04 -.04 across .43 -.05 -.015")
rng = np.random.default_rng(3); tiles = []
def go(name, x, off, sc, sh=.76, cut=.004):
    v = np.maximum(off + sc * x, 0); low = nd.gaussian_filter(np.minimum(v, .71), .95, mode="wrap"); g = np.clip((v - sh * low - cut) / .27, 0, 1); big = nd.zoom(g, 1024 / 300, order=1, mode="grid-wrap", grid_mode=True); p = as_print(np.round(255 * np.clip(big, 0, 1)).astype(np.uint8)); m = measure(p); c = form_all(p)[1]; print(f"{name:26s}", f(m[:9]), "|", f(m[9:15]), "|", f(m[15:]), "||", f(c)); tiles.append(p[100:180, 100:180])
w = rng.normal(size=(300, 300))
go("as now", ranked(nd.gaussian_filter(w, (.57, .78), mode="wrap")), .002, .033)
for long, short in ((.8, .5), (.9, .5), (1.0, .5), (.9, .45), (1.0, .4), (1.1, .5)):
    go(f"threads {long} {short}", ranked(oriented(w, long, short)), .002, .033)
go("threads 1.0 .5 off .01", ranked(oriented(w, 1.0, .5)), .01, .033)
s = 480; S = np.full((2 * (s + 8), 4 * (s + 8)), 255, np.uint8)
for i, t in enumerate(tiles[:8]):
    r, k = divmod(i, 4); S[r * (s + 8) : r * (s + 8) + s, k * (s + 8) : k * (s + 8) + s] = np.asarray(Image.fromarray(np.clip(t.astype(float) * 2.2, 0, 255).astype(np.uint8)).resize((s, s), Image.BICUBIC))
Image.fromarray(S).save("/dev/shm/look2/sheet_n.png")

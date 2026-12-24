import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from grain_toy import *
from worms2 import form
from worms import worms
yy, xx = np.mgrid[:300, :300]; discs = [np.hypot(yy - a, xx - b) < 62 for a in (75, 225) for b in (75, 225)]; f = lambda v: " ".join(f"{x:6.2f}" for x in v)
def measure(p):
    p = p.astype(float); q = [np.concatenate([form(p, m=m), worms(p, m=m)[6:], [(p[m] < 1.5).mean()]]) for m in discs]; return np.mean(q, 0)
if __name__ == "__main__":
    print("prints                       2.21  14.83  20.37    .74   2.11   8.35  18.05    .48    .16 |   .40    .90   1.80   2.89   4.79   9.3 | .40")
    print("h6, the package's chain      1.97  13.46  22.30    .73   1.91   7.74  19.39    .43    .17 |   .37    .82   1.63   3.05   5.13   8.1 | .39")
    rng = np.random.default_rng(1)
    for name, kw, off, sc, sh, cut in (("h6 toy", dict(fast=.75, slow=.57), .0173, .040, .76, 0), ("h6 toy, .008 off", dict(fast=.75, slow=.57), .0173, .040, .76, .008), ("off .05 sc .035 cut .02", dict(fast=.75, slow=.57), .05, .035, .76, .02), ("off .10 sc .035 cut .03", dict(fast=.75, slow=.57), .10, .035, .76, .03), ("off .10 sc .03 share 1", dict(fast=.75, slow=.57), .10, .030, 1.0, .006), ("corr .85 .65 the same", dict(fast=.85, slow=.65), .10, .030, 1.0, .006), ("corr .6 .45 the same", dict(fast=.6, slow=.45), .10, .030, 1.0, .006)):
        v = np.maximum(off + sc * field(rng, **kw), 0); low = nd.gaussian_filter(np.minimum(v, .71), .95, mode="wrap"); g = np.clip((v - sh * low - cut) / .27, 0, 1); big = nd.zoom(g, 1024 / 300, order=1, mode="grid-wrap", grid_mode=True); m = measure(as_print(np.round(255 * np.clip(big, 0, 1)).astype(np.uint8))); print(f"{name:26s}", f(m[:9]), "|", f(m[9:15]), "|", f(m[15:]))

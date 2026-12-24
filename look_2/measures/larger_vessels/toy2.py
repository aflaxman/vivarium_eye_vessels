import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from grain_toy import *
rng = np.random.default_rng(1); f = lambda v: " ".join(f"{x:6.2f}" for x in v); print("prints                      2.21 14.83 20.37 .742 | 2.11 8.35 18.05 .48 || along .56 .04 -.04 across .43 -.05 -.015 || greys .40 .90 1.80 2.89 4.79 | black .40 mean 9")
for name, kw, off, sc, sm, sh in (("h6, noise unsmoothed", dict(fast=.75, slow=.57), .0173, .040, 0, .76), ("offset .03 scale .030", dict(fast=.75, slow=.57), .03, .030, 0, .76), ("offset .05 scale .026", dict(fast=.75, slow=.57), .05, .026, 0, .9), ("offset .10 scale .022", dict(fast=.75, slow=.57), .10, .022, 0, .95), ("the same, corr .70 .50", dict(fast=.70, slow=.50), .10, .022, 0, .95), ("offset .10 share 1.0", dict(fast=.75, slow=.57), .10, .022, 0, 1.0), ("corr .65 .48 share 1.0", dict(fast=.65, slow=.48), .10, .024, 0, 1.0)):
    v = np.maximum(off + sc * field(rng, **kw), 0); a, c, g, b, m = form_all(shown(v, share=sh, smooth=sm)); print(f"{name:26s}", f(a[:4]), "|", f(a[4:]), "||", f(c), "||", f(g), f"{b:.2f} {m:.1f}")

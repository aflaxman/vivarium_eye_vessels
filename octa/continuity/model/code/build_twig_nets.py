"""Networks of this part with a rule of the thin-twigs experiment applied to their drawn pieces (the colleague's
`octa/twigs/code/twigs.py`, read only; the eye's node table comes from that experiment's cache, nothing is
written there): the design-level counterpart of the probes that leave drawn vessels out.

    python build_twig_nets.py NET RULE NAME      e.g. lobules_6001_3 T1both@20 lobulesT1_6001_3
"""
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
OCTA = HERE.parents[1]
sys.path.insert(0, str(OCTA / "twigs" / "code"))
import eyes  # noqa: E402
import twigs as T  # noqa: E402

net_name, rule, out_name = sys.argv[1:4]
nets = HERE / "work" / "nets"
net = T.load(str(nets / net_name))
seed = int(net.meta["seed"])
assert (eyes.CACHE / f"eye{seed}.pkl").exists(), "the eye is not in the cache of the twigs experiment; it would be grown and written there"
out = T.apply(net, rule)
T.save(str(nets / out_name), out)
if (nets / f"{net_name}.build.json").exists():
    shutil.copy(nets / f"{net_name}.build.json", nets / f"{out_name}.build.json")
r0 = 2000.0 * net.segments["radius"].to_numpy(float)
r1 = 2000.0 * out.segments["radius"].to_numpy(float)
role0 = net.segments["role"].to_numpy() == 0
changed = np.abs(r1 - r0) > 1e-9
print(f"{out_name}: rule {rule}; drawn pieces {int(role0.sum())}, lumens changed on {int(changed.sum())} pieces; median lumen of the changed {np.median(r0[changed]) if changed.any() else float('nan'):.1f} -> {np.median(r1[changed]) if changed.any() else float('nan'):.1f} um; roles now {out.meta['roles']}")

import numpy as np
import field as F
from scipy.spatial import cKDTree
o = F.build(2001, (4.76, 0.18), 6.0, 0.3, dict(points=dict(svp=1.0, icp=1.0, dcp=1.0), rpc_more=0.0))
net, cr = o["net"], o["crossings"]; links = net.links; tree = links["role"] == 0
kind_of = np.zeros(net.count, np.int8); kind_of[links["a"][tree]] = links["kind"][tree]; kind_of[links["b"][tree]] = links["kind"][tree]
rad_of = np.zeros(net.count); np.maximum.at(rad_of, links["a"][tree], links["radius"][tree]); np.maximum.at(rad_of, links["b"][tree], links["radius"][tree])
art, ven = np.flatnonzero(kind_of == 1), np.flatnonzero(kind_of == 2)
q = np.column_stack([cr["x"], cr["y"]])
da, ia = cKDTree(np.column_stack([net.x[art], net.y[art]])).query(q); dv, iv = cKDTree(np.column_stack([net.x[ven], net.y[ven]])).query(q)
za, zv = net.z[art[ia]], net.z[ven[iv]]; ra, rv = rad_of[art[ia]], rad_of[ven[iv]]
gap = np.abs(za - zv) - ra - rv
disc = np.asarray(o["eye"]["disc"]); dd = np.hypot(*(q - disc).T)
agree = (za < zv) == cr["artery_on_top"]
print("crossings", len(q), "agree", agree.mean().round(3), "neg gap", (gap < -1e-5).sum())
for k in np.argsort(gap)[:8]:
    print("gap um %.1f  artery r %.1f z %.1f  vein r %.1f z %.1f  from disc %.2f mm  rule artery on top %s  node dist a %.1f v %.1f um" % (1e3 * gap[k], 1e3 * ra[k], 1e3 * za[k], 1e3 * rv[k], 1e3 * zv[k], dd[k], cr["artery_on_top"][k], 1e3 * da[k], 1e3 * dv[k]))
bad = ~agree
print("disagree: median artery lumen %.1f vein %.1f; share within 1 disc radius %.2f; rule says artery on top in %.2f of them" % (2e3 * np.median(ra[bad]), 2e3 * np.median(rv[bad]), (dd[bad] < o["eye"]["disc_radius"]).mean(), cr["artery_on_top"][bad].mean()))
print("lumen at crossings: artery median %.1f um, vein %.1f; share where both under 20 um: %.2f" % (2e3 * np.median(ra), 2e3 * np.median(rv), ((2e3 * ra < 20) & (2e3 * rv < 20)).mean()))
big = (2e3 * ra >= 30) & (2e3 * rv >= 30)
print("crossings of two vessels of 30 um and more:", big.sum(), "artery on top (graph):", (za < zv)[big].mean().round(2))

out = dd > 1.05 * o["eye"]["disc_radius"]
print("outside the disc:", out.sum(), "agree", agree[out].mean().round(3), "artery on top graph", (za < zv)[out].mean().round(3), "rule", cr["artery_on_top"][out].mean().round(3), "neg gaps", (gap[out] < -1e-5).sum(), "deepest lower wall um", (1e3 * np.maximum(za + ra, zv + rv)[out]).max().round(0))
big = out & (2e3 * ra >= 30) & (2e3 * rv >= 30)
print("outside the disc, both 30 um and more:", big.sum(), "artery on top (graph):", (za < zv)[big].mean().round(2), "rule", cr["artery_on_top"][big].mean().round(2))

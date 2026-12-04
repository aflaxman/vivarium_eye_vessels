"""Does a waved vessel run into the capillaries that were laid about its straight course? Share of the length of the
drawn pieces below the cut whose lumen meets the lumen of a piece that is not drawn and does not hang on it (middle
to middle in three dimensions nearer than the two radii), before and after the rule. Eye 6001, 3 mm."""
import sys
import numpy as np
from scipy.spatial import cKDTree
import twigs as T, eyes
R2 = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2"
prefix = {"lobules": R2 + "/lobules/networks/6001_fovea3mm", "fitted": R2 + "/fitted/networks/6001_fovea3mm"}
eye = eyes.node_table(6001)
for design in ("lobules", "fitted"):
    net = T.load(prefix[design])
    for rule in sys.argv[1:]:
        cut = float(rule.split("@")[1]) if "@" in rule else 15.0
        drawn = T.drawn_of(net, eye, cut)
        out = {}
        for name, n in (("before", net), ("after", T.apply(net, rule, eye))):
            seg, nodes = n.segments, n.nodes
            p = np.c_[nodes.x.to_numpy(float), nodes.y.to_numpy(float), nodes.depth.to_numpy(float)]
            a, b = seg.a.to_numpy(), seg.b.to_numpy()
            mid = 0.5 * (p[a] + p[b]); rad = seg.radius.to_numpy(float); length = np.linalg.norm(p[a] - p[b], axis=1)
            is_drawn = np.zeros(len(seg), bool); is_drawn[drawn.index] = True
            other = np.nonzero(~is_drawn)[0]
            tree = cKDTree(mid[other])
            mine = drawn.index[drawn.pathway & (n.segments.bed.to_numpy()[drawn.index] == 1)]
            hit = np.zeros(len(mine), bool)
            near = tree.query_ball_point(mid[mine], r=0.03)
            drawn_nodes = set(np.r_[a[drawn.index], b[drawn.index]].tolist())
            for k, (i, lst) in enumerate(zip(mine, near)):
                for j in lst:
                    o = other[j]
                    if a[o] in drawn_nodes or b[o] in drawn_nodes:
                        continue  # hangs on a drawn vessel
                    if np.linalg.norm(mid[i] - mid[o]) < rad[i] + rad[o]:
                        hit[k] = True; break
            out[name] = float(length[mine][hit].sum() / max(length[mine].sum(), 1e-12))
        print(f"{design:8s} {rule:12s} share of the length below the cut that meets a capillary lumen: before {out['before']:.3f}, after {out['after']:.3f}", flush=True)

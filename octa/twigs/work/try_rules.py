import time, sys
import numpy as np
import twigs as T, eyes
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
prefixes = {"lobules": base + "/round2/lobules/networks/6001_fovea3mm", "sprouts": base + "/round2/sprouts/networks/eye6001_3mm_fovea", "fitted": base + "/round2/fitted/networks/6001_fovea3mm"}
eye = eyes.node_table(6001)
for name in sys.argv[1:] or ["lobules"]:
    net = T.load(prefixes[name])
    t = time.time(); tree = T.tree_of(eye, 15.0); print("tree", round(time.time() - t, 2), "s; pathway rows", int(tree.pathway.sum()), "twigs", int((tree.base == np.arange(len(tree.base))).sum()))
    t = time.time(); drawn = T.drawn_of(net, eye, 15.0, tree); print("drawn", round(time.time() - t, 2), "s; pieces", len(drawn.index), "pathway", int(drawn.pathway.sum()))
    seg = net.segments
    L = lambda n_, s_: np.hypot(n_.x.to_numpy()[s_.a] - n_.x.to_numpy()[s_.b], n_.y.to_numpy()[s_.a] - n_.y.to_numpy()[s_.b])
    length = L(net.nodes, seg)
    box = lambda n_, s_: (np.abs(0.5 * (n_.x.to_numpy()[s_.a] + n_.x.to_numpy()[s_.b])) <= 1.5) & (np.abs(0.5 * (n_.y.to_numpy()[s_.a] + n_.y.to_numpy()[s_.b])) <= 1.5)
    inb = box(net.nodes, seg)[drawn.index]
    print("  length in the field: kept %.2f, pathway %.2f mm/mm2" % (length[drawn.index][inb & ~drawn.pathway].sum() / 9, length[drawn.index][inb & drawn.pathway].sum() / 9))
    bases = np.unique(tree.base[drawn.row[drawn.pathway]])
    tw_len = tree.to_tip[bases] + tree.length[bases]
    print("  twigs in the network", len(bases), "length to the farthest tip um: median %.0f, p90 %.0f, max %.0f; tips per twig %.2f" % (1e3 * np.median(tw_len), 1e3 * np.percentile(tw_len, 90), 1e3 * tw_len.max(), np.mean([((tree.base == b) & (tree.children == 0)).sum() for b in bases])))
    for rule in ("T0", "T1", "T1cap", "T2", "T2fine", "T3", "T1+T2+T3", "T1+T2+T3@20"):
        t = time.time(); out = T.apply(net, rule, eye); dt = time.time() - t
        d2 = T.drawn_of(net, eye, float(rule.split("@")[1]) if "@" in rule else 15.0)
        idx = d2.index[d2.pathway]
        r0, r1 = 2000 * seg.radius.to_numpy()[idx], 2000 * out.segments.radius.to_numpy()[idx]
        moved = np.hypot(out.nodes.x.to_numpy() - net.nodes.x.to_numpy(), out.nodes.y.to_numpy() - net.nodes.y.to_numpy())
        dz = out.nodes.depth.to_numpy() - net.nodes.depth.to_numpy()
        l1 = L(out.nodes, out.segments)
        print(f"  {rule:12s} {dt:5.2f} s | pathway pieces {len(idx)} lumen {r0.mean():.1f} -> {r1.mean():.1f} um (least {r1.min():.1f}) | nodes moved {int((moved > 1e-9).sum())} rms {1e3 * np.sqrt(np.mean(moved[moved > 1e-9] ** 2)) if (moved > 1e-9).any() else 0:.1f} um max {1e3 * moved.max():.1f} | twig length x{l1[idx].sum() / length[idx].sum():.3f} | nodes lowered {int((dz > 1e-9).sum())} by up to {1e3 * dz.max():.0f} um | bed labels changed {int((out.segments.bed.to_numpy() != seg.bed.to_numpy()).sum())} | {out.meta.get('t3', '')}")

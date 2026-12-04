import sys, collections
import numpy as np
import twigs as T, eyes
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
prefixes = {"lobules": base + "/round2/lobules/networks/6001_fovea3mm", "sprouts": base + "/round2/sprouts/networks/eye6001_3mm_fovea", "fitted": base + "/round2/fitted/networks/6001_fovea3mm"}
eye = eyes.node_table(6001)
for name in sys.argv[1:] or ["lobules", "sprouts", "fitted"]:
    net = T.load(prefixes[name])
    drawn = T.drawn_of(net, eye, 15.0)
    tree = drawn.tree
    patterns = T.units_of_twigs(net, tree)
    seg = net.segments
    a, b = seg.a.to_numpy(), seg.b.to_numpy()
    is_drawn = np.zeros(len(seg), bool); is_drawn[drawn.index] = True
    # what hangs on the nodes of each twig, by bed and role
    node_twig = {}
    for n_, r_ in zip(drawn.child[drawn.pathway], drawn.row[drawn.pathway]):
        node_twig[int(n_)] = int(tree.base[r_])
    hang = collections.defaultdict(collections.Counter)
    bedc, rolec = seg.bed.to_numpy(), seg.role.to_numpy()
    for i in np.nonzero(~is_drawn)[0]:
        for n_ in (a[i], b[i]):
            tw = node_twig.get(int(n_))
            if tw is not None:
                hang[tw][(int(bedc[i]), int(rolec[i]))] += 1
    twigs_in = sorted(set(node_twig.values()))
    with_pattern = [t for t in twigs_in if t in patterns]
    print("==", name, "twigs", len(twigs_in), "with a unit", len(with_pattern), "patterns", collections.Counter(("A " if tree.vtype[t] == 1 else "V ") + patterns[t] for t in with_pattern).most_common())
    noS = [t for t in with_pattern if "S" not in patterns[t]]
    sup = [t for t in noS if any(k[0] in (0, 1) for k in hang[t])]
    print("   twigs without S:", len(noS), "of which something of bed 0 or 1 hangs on them:", len(sup))
    tot = collections.Counter()
    for t in twigs_in:
        for k, v in hang[t].items(): tot[("S-unit" if "S" in patterns.get(t, "?") else ("no-S" if t in patterns else "no unit"), k)] += v
    print("   attachments (unit kind, (bed, role)): count:", sorted(tot.items()))
    out = T.apply(net, "T3", eye)
    # one diving twig: depth along it before and after
    if noS:
        t = noS[len(noS) // 2]
        pick = drawn.pathway & (tree.base[drawn.row] == t)
        order = np.argsort(drawn.s(drawn.t_child)[pick])
        nodes_ = drawn.child[pick][order]
        s_ = drawn.s(drawn.t_child)[pick][order]
        print("   twig", t, "pattern", patterns[t], "vtype", tree.vtype[t], "s um:", np.round(1e3 * s_[::4]).astype(int).tolist())
        print("     depth before um:", np.round(1e3 * net.nodes.depth.to_numpy()[nodes_][::4]).astype(int).tolist())
        print("     depth after  um:", np.round(1e3 * out.nodes.depth.to_numpy()[nodes_][::4]).astype(int).tolist())
        print("     bed after:", out.segments.bed.to_numpy()[drawn.index[pick][order]][::4].tolist())
        tip = nodes_[-1]
        att = np.nonzero(~is_drawn & ((a == tip) | (b == tip)))[0]
        for i in att[:3]:
            # follow the chain a few pieces
            chain = [tip]; here = b[i] if a[i] == tip else a[i]; prev = i
            for _ in range(12):
                chain.append(here)
                nxt = [j for j in np.nonzero((a == here) | (b == here))[0] if j != prev and not is_drawn[j]]
                if len(nxt) != 1: break
                prev = nxt[0]; here = b[prev] if a[prev] == here else a[prev]
            print("     hangs on tip: role", rolec[i], "bed", bedc[i], "depth before", np.round(1e3 * net.nodes.depth.to_numpy()[chain]).astype(int).tolist(), "after", np.round(1e3 * out.nodes.depth.to_numpy()[chain]).astype(int).tolist())

"""A first look at what the flow columns hold in each design (not a measurement)."""
import numpy as np

import netlib as nl

for design in ("mesh", "units", "growth"):
    net = nl.load(design, "fovea3_2001")
    tree = net.tree
    print("=" * 30, design, "extra:", {k: v.dtype for k, v in net.extra.items()})
    for label, mask in (("tree arteries", tree & (net.kind == 1)), ("tree veins", tree & (net.kind == 2)), ("not drawn kind1", ~tree & (net.kind == 1)), ("not drawn kind2", ~tree & (net.kind == 2)), ("capillaries kind3", net.kind == 3)):
        f = net.flow[mask]
        s = net.speed[mask]
        fin = np.isfinite(f)
        area = np.pi * net.radius[mask] ** 2
        ratio = np.abs(f[fin]) / area[fin] / np.maximum(np.abs(s[fin]), 1e-30)
        print(f"  {label:18s} n {mask.sum():6d} finite {fin.mean():.3f} zero {np.mean(f[fin] == 0):.4f} positive {np.mean(f[fin] > 0):.3f} |flow| median {np.median(np.abs(f[fin])):.3e} mm3/s = {1e6 * np.median(np.abs(f[fin])):.2f} pL/s... speed median {np.nanmedian(np.abs(s)):.3f} mm/s; |flow|/area/|speed| median {np.median(ratio):.4f} p1 {np.quantile(ratio, 0.01):.4f} p99 {np.quantile(ratio, 0.99):.4f}; speed negative {np.mean(s[fin] < 0):.3f}")
    pr = net.pressure
    on_tree = np.zeros(net.n_nodes, bool)
    on_tree[net.a[tree]] = True
    on_tree[net.b[tree]] = True
    on_other = np.zeros(net.n_nodes, bool)
    on_other[net.a[~tree]] = True
    on_other[net.b[~tree]] = True
    print("  pressure finite: tree-only nodes", np.isfinite(pr[on_tree & ~on_other]).mean(), "attachment nodes", np.isfinite(pr[on_tree & on_other]).mean(), "other nodes", np.isfinite(pr[~on_tree & on_other]).mean(), "range", np.nanmin(pr), np.nanmax(pr), "median", np.nanmedian(pr))
    print("  attachment nodes", int((on_tree & on_other).sum()), "tree nodes", int(on_tree.sum()))
    # conservation at nodes away from trees
    net_flow = np.zeros(net.n_nodes)
    through = np.zeros(net.n_nodes)
    fin = np.isfinite(net.flow)
    np.add.at(net_flow, net.b[fin], net.flow[fin])
    np.add.at(net_flow, net.a[fin], -net.flow[fin])
    np.add.at(through, net.b[fin], np.abs(net.flow[fin]))
    np.add.at(through, net.a[fin], np.abs(net.flow[fin]))
    deg = net.degree()
    inner = ~on_tree & (deg >= 2) & (through > 0)
    rel = np.abs(net_flow[inner]) / (through[inner] / 2)
    print("  conservation off the trees: nodes", int(inner.sum()), "share with residual > 1e-6", float((rel > 1e-6).mean()), "> 1 %", float((rel > 0.01).mean()), "max", float(rel.max()))
    att = on_tree & on_other & (deg >= 2) & (through > 0)
    rel = np.abs(net_flow[att]) / (through[att] / 2)
    print("  conservation at attachment nodes:", int(att.sum()), "share > 1 %", float((rel > 0.01).mean()), "median", float(np.median(rel)))
    tr = on_tree & ~on_other & (deg >= 2) & (through > 0)
    rel = np.abs(net_flow[tr]) / (through[tr] / 2)
    print("  conservation at tree-only nodes:", int(tr.sum()), "share > 1 %", float((rel > 0.01).mean()), "median", float(np.median(rel)))

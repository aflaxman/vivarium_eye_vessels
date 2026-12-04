import sys, json
import numpy as np, pandas as pd
import eyes
base = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
prefixes = {
 "lobules": base + "/round2/lobules/networks/6001_fovea3mm",
 "sprouts": base + "/round2/sprouts/networks/eye6001_3mm_fovea",
 "fitted": base + "/round2/fitted/networks/6001_fovea3mm",
}
nt = eyes.node_table(6001)
for name, p in prefixes.items():
    n = pd.read_parquet(p + "_nodes.parquet"); s = pd.read_parquet(p + "_segments.parquet")
    m = json.load(open(p + ".json"))
    print("=====", name)
    d = s[s.role == 0]
    # in-degree as b among drawn pieces per kind
    for kind in (1, 2):
        dk = d[d.kind == kind]
        indeg = dk.b.value_counts()
        outdeg = dk.a.value_counts()
        print(" kind", kind, "pieces", len(dk), "max indegree as b", int(indeg.max()), "nodes with indegree>1:", int((indeg > 1).sum()), "max outdeg", int(outdeg.max()))
        # radius monotone: piece into node vs pieces out
        rin = dk.groupby("b").radius.max(); rout = dk.groupby("a").radius.max()
        j = pd.concat([rin.rename("rin"), rout.rename("rout")], axis=1).dropna()
        print("   nodes with out radius > in radius:", int((j.rout > j.rin + 1e-12).sum()), "of", len(j))
        lens = np.hypot(n.x.values[dk.a.values]-n.x.values[dk.b.values], n.y.values[dk.a.values]-n.y.values[dk.b.values])
        print("   piece length um: median %.1f max %.1f min %.2f" % (1e3*np.median(lens), 1e3*lens.max(), 1e3*lens.min()))
    # match network nodes to node-table nodes
    key_nt = set(zip(np.round(nt.x.values, 9), np.round(nt.y.values, 9)))
    dn = np.unique(np.r_[d.a.values, d.b.values])
    hit = np.array([(round(x, 9), round(y, 9)) in key_nt for x, y in zip(n.x.values[dn], n.y.values[dn])])
    print(" drawn nodes", len(dn), "that are node-table nodes:", int(hit.sum()))
    # what attaches to drawn nodes
    drawn_nodes = set(dn.tolist())
    other = s[s.role != 0]
    att = other[other.a.isin(drawn_nodes) | other.b.isin(drawn_nodes)]
    print(" pieces of other roles that touch a drawn node, by role:", att.role.value_counts().sort_index().to_dict())
    # degree of drawn nodes that have attachments: tips?
    deg_drawn = pd.Series(np.r_[d.a.values, d.b.values]).value_counts()
    tips = set(deg_drawn[deg_drawn == 1].index.tolist())
    att_nodes = set(att.a.tolist()) | set(att.b.tolist())
    att_nodes &= drawn_nodes
    print(" drawn nodes with attachments:", len(att_nodes), "of which drawn-degree-1 (tips or field edge):", len(att_nodes & tips))
    # depth of drawn pieces by diameter class
    dd = d.assign(diam=2000*d.radius, depth=0.5*(n.depth.values[d.a.values]+n.depth.values[d.b.values]))
    print(dd.groupby(pd.cut(dd.diam, [0, 12, 14.4, 17.2, 19.1, 25, 40, 100])).depth.describe()[["count","mean","min","max"]].to_string())
    print(" roles list:", m["roles"])
    print(" role 0 link nunique", d.link.nunique(), "role 0 unit values", d.unit.value_counts().head(3).to_dict())

"""Why does judge B's row see nothing on no way where the prototype's record has a branch left standing? (eye, field) -> what joins the branch after the removal."""
import sys, numpy as np
import field as F, wire
from beds import ARTERY, VEIN, TREE
import deadlib as DL
seed, cx, cy, side = int(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
cap = {}
orig = wire.prune_dead
def spy(net, tree_nodes, t_type, artery, vein, tree_role, **k):
    cap['pre'] = {q: v.copy() for q, v in net.links.items()}
    cap['a'] = dict(tree_nodes=tree_nodes, t_type=t_type, **k)
    return orig(net, tree_nodes, t_type, artery, vein, tree_role, **k)
wire.prune_dead = spy
orig_tie = wire.tie_bare_tips
def tie_spy(net, *a):
    # without bed 0: redo the removal on the graph without it, then the ties
    pre = cap['pre']; keep = pre['bed'] != 0
    net.links = {q: v[keep] for q, v in pre.items()}
    k = cap['a']
    orig(net, k['tree_nodes'], k['t_type'], ARTERY, VEIN, TREE, box=k['box'], save_box=k['save_box'], check_shrink=(), reach=k['reach'])
    cap['after_prune'] = {q: v.copy() for q, v in net.links.items()}
    return orig_tie(net, *a)
wire.tie_bare_tips = tie_spy
out = F.build(seed, (cx, cy), side)
net = out['net']; x, y = net.x, net.y; n = net.count
k = cap['a']; tn, tt = k['tree_nodes'], k['t_type']
for name, links in (('after the removal', cap['after_prune']), ('after the ties of bare tips', net.links)):
    a, b, bed, role = links['a'], links['b'], links['bed'], links['role']
    br = DL.branches(n, a, b, role != TREE, tn, tt, ARTERY, VEIN, x, y)
    rows = DL.table(br, a, b, bed, x, y, 0.0, k['save_box'], (cx - side/2, cy - side/2, cx + side/2, cy + side/2), k['box'], least=0.0)
    left = [r for r in rows if r['mm_saved'] > 0]
    print(name, ': dead top branches that reach what is saved:', len(left), 'mm', round(sum(r['mm_saved'] for r in left), 3), 'field', round(sum(r['mm_field'] for r in left), 3))
    for r in sorted(left, key=lambda r: -r['length_mm'])[:6]:
        print('   ', r['width_mm'], r['vessels'], r['length_mm'], r['by_bed_mm'], r['hangs_on'], r['hangs_at'][:2], r['box'])
fin = net.links
new = len(fin['a']) - len(cap['after_prune']['a'])
print('ties of bare tips made:', new)
for i in range(len(fin['a']) - new, len(fin['a'])):
    print('   tie', round(float(x[fin['a'][i]]), 4), round(float(y[fin['a'][i]]), 4), '->', round(float(x[fin['b'][i]]), 4), round(float(y[fin['b'][i]]), 4), 'bed', int(fin['bed'][i]), 'role', int(fin['role'][i]), 'kind', int(fin['kind'][i]))

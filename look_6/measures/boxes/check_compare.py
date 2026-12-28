"""Does the comparison see what it should: a network against itself with 7 nodes moved by 2 nm,
the lumens of 11 pieces changed by 1e-12 of them, 5 pieces taken out, and its pieces turned."""
import pickle

import fields_of as f
from compare import compare, pieces, told

np = f.np
net = pickle.load(open(f.OUT + "/12_0.6137_-0.4051_1.5_h1.5.pkl", "rb"))["net"]
half = 1.15
square = (0.6137 - half, 0.6137 + half, -0.4051 - half, -0.4051 + half)
one = pieces(net, square)
nodes, seg = net[0].copy(), net[1].copy()
rng = np.random.default_rng(1)
a, b = seg["a"].to_numpy().copy(), seg["b"].to_numpy().copy()
seg["a"], seg["b"] = b, a  # turned round: the same pieces
print("turned:", told(one, pieces((nodes, seg), square), compare(one, pieces((nodes, seg), square))))
moved = rng.choice(len(nodes), 7, replace=False)
x = nodes["x"].to_numpy().copy()
x[moved] += 2e-9
nodes["x"] = x
touched = int((np.isin(a, moved) | np.isin(b, moved)).sum())
r = seg["radius"].to_numpy().copy()
some = rng.choice(len(seg), 11, replace=False)
r[some] *= 1 + 1e-12
seg["radius"] = r
out = rng.choice(len(seg), 5, replace=False)
seg = seg.drop(index=seg.index[out])
two = pieces((nodes, seg), square)
print(f"moved nodes touch {touched} pieces; 11 lumens; 5 out:")
print(told(one, two, compare(one, two)))

"""The chance that rule 5.3 (2) holds when kind makes no difference (all sets are draws of one thing). No PyTorch."""
import numpy as np

rng = np.random.default_rng(1)
n = 400000
x = rng.standard_normal((n, 4))
within = np.maximum(abs(x[:, 0] - x[:, 1]), abs(x[:, 2] - x[:, 3]))
cross = np.minimum.reduce([abs(x[:, i] - x[:, j]) for i in (0, 1) for j in (2, 3)])
print("two draws per kind:", (cross > within).mean())
y = rng.standard_normal((n, 6))
w = np.maximum.reduce([abs(y[:, i] - y[:, j]) for g in ((0, 1, 2), (3, 4, 5)) for i in g for j in g if i < j])
c = np.minimum.reduce([abs(y[:, i] - y[:, j]) for i in (0, 1, 2) for j in (3, 4, 5)])
print("three draws per kind:", (c > w).mean())

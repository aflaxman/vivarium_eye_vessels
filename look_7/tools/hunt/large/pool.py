from lib import *
import glob
N = ['n1_crisp_near_far', 'n2_crisp_above_beside', 'n3_dull_edges', 'n4_outer_rows', 'n5_level_lines', 'n6_core_black', 'n7_whorls', 'n8_both_dull']
EY = [[1, 12, 13, 17], [2, 7, 3, 21], [4, 16, 11, 20], [5, 15], [6, 23, 14, 18], [8, 19, 22, 24], [9, 10]]
for n in N:
    a, b = np.load(f'rows_{n}_half1.npz'), np.load(f'rows_{n}_half2.npz'); r = np.r_[a['real'][:, 0], b['real'][:, 0]]; m = np.r_[a['made'][:, 0], b['made'][:, 0]]
    e = [a['made'][[i - 1 for i in v], 0].mean() for v in EY]
    print(f"{n:24s} both halves: real {r.mean():.4f} ({r.std(ddof=1):.4f}) made {m.mean():.4f} ({m.std(ddof=1):.4f}) AUC {auc(r, m):.3f}; seven eyes of half 1:", np.round(e, 3), ' extremes real', np.argsort(a['real'][:, 0])[[0, 1, -2, -1]] + 1, 'made', np.argsort(a['made'][:, 0])[[0, 1, -2, -1]] + 1)

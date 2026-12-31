import pickle, numpy as np
from lib import auc
d = {'real': [dict() for _ in range(34)], 'made': [dict() for _ in range(24)]}
for s in ('bat1', 'bat2', 'bat3', 'bat4', 'bat5', 'bat6'):
    q = pickle.load(open(s + '.pkl', 'rb'))
    for k in d:
        for i, f in enumerate(q[k]): d[k][i].update(f)
pickle.dump(d, open('all1.pkl', 'wb'))
N = ['K_0.05_0.3/0.5', 'C_tb/lr_same_D', 'dull_tb_edge', 'dull_largest_mm2', 'rim_rows', 'rim_rows_sd', 'dirx4_s1.5', 'len_hv', 'ground_.05_.3/.6', 'g_sD', 'corner_ridge', 'ridge_lr/corner', 'mid_circ', 'mid_area_mm2', 'neg_top10_3_15', 'neg_top10_5_20', 'spoke_n0.7_4_7', 'C_sd_12', 'under_wide_sd', 'g_slope', 'crisp_share', 'C_slope']
E = {'A': [1, 12, 13, 17], 'B': [2, 7, 3, 21], 'C': [4, 16, 11, 20], 'D': [5, 15], 'F': [6, 23, 14, 18], 'G': [8, 19, 22, 24], 'H': [9, 10]}
for n in N:
    r = np.array([f[n] for f in d['real']]); m = np.array([f[n] for f in d['made']]); 
    print(f'{n:20s} real {r.mean():.3f} ({r.std():.3f}) med {np.median(r):.3f}  AUC {auc(r, m):.2f}  eyes', ' '.join(f'{k}:' + '/'.join(f'{m[i-1]:.2f}' for i in v) for k, v in E.items()))
for k in ('real', 'made'):
    M = np.array([[f[n] for n in N] for f in d[k]]); C = np.corrcoef(M.T); print(k)
    for i, n in enumerate(N): print(f'{n:20s}', ' '.join(f'{c:5.2f}' for c in C[i]))

import numpy as np
V = {'n1_crisp_near_far': ([16, 32, 9], [3, 15, 17]), 'n2_crisp_above_beside': ([31, 32, 9], [3, 15]), 'n3_dull_edges': ([5, 8, 22], [2, 23, 24]), 'n4_outer_rows': ([7, 16, 27], [16, 23]), 'n5_level_lines': ([28, 22, 13], [1, 5, 13]), 'n6_core_black': ([10, 7], [23, 21]), 'n7_whorls': ([5, 9, 17, 24], [11, 4, 16]), 'n8_both_dull': ([5, 22, 8], [16, 21])}
for n, (r, m) in V.items():
    a = np.load(f'rows_{n}_half1.npz'); b = np.load(f'rows_{n}_half2.npz'); q = np.median(np.r_[a['real'][:, 0]])
    print(n, 'real', [(i, a['real'][i-1, 0].round(3)) for i in r], 'made', [(i, a['made'][i-1, 0].round(3)) for i in m], ' second half: made pictures under the median of the first-half real:', int((b['made'][:, 0] < q).sum()), 'of 24, real', int((b['real'][:, 0] < q).sum()), 'of 34')

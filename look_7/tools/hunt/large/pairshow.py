import pickle, numpy as np
from lib import auc
d = {'real': {}, 'made': {}}
for k in (0, 1):
    for nm, i, f in pickle.load(open(f'pair_{k}.pkl', 'rb')): d[nm][i] = f
A = {k: np.array([v[i] for i in sorted(v)]) for k, v in d.items()}; np.set_printoptions(precision=2, suppress=True, linewidth=200)
for q, nm in enumerate(['line strength there / mean', 'direction agreement cos2', 'agreement with one circle through both']):
    print(nm, ' rows: along 0,2,..24 px; columns: across 0,2,..24 px')
    print('real'); print(A['real'][:, q].mean(0)); print('made'); print(A['made'][:, q].mean(0))
    print('AUC'); print(np.array([[auc(A['real'][:, q, i, j], A['made'][:, q, i, j]) for j in range(13)] for i in range(13)]))

from beside import *
from lib import REAL1, MADE1, auc
np.set_printoptions(precision=3, suppress=True, linewidth=200); print('um to the side', U * 10)
for z in ((.1, 9), (.1, .5), (.5, 9)):
    d = {k: [number(load(p), z) for p in L] for k, L in (('real', REAL1), ('made', MADE1))}; r, m = [np.array([q[0] for q in d[k]]) for k in ('real', 'made')]
    print('zone', z, f'real {r.mean():.4f} ({r.std(ddof=1):.4f}) made {m.mean():.4f} ({m.std(ddof=1):.4f}) AUC {auc(r, m):.3f}')
    for j, nm in ((1, 'strength x agreement'), (2, 'strength')):
        a, b = [np.array([q[j] for q in d[k]]) for k in ('real', 'made')]; print('  ', nm); print('   real', a.mean(0)); print('   made', b.mean(0)); print('   AUC ', np.array([auc(a[:, i], b[:, i]) for i in range(len(U))]))
    if z == (.1, 9): print('by made picture', m.round(3)); print('real', r.round(3))

from lib import *
def f(a):
    c = lambda u, v: np.corrcoef(u, v)[0, 1]; o = []
    for A in (a, a[::-1]): o.append([A[0].mean() / A[2:6].mean(), A[0].std() / A[2:6].std(), c(A[0, 1:], A[0, :-1]), np.mean([c(A[i, 1:], A[i, :-1]) for i in range(2, 6)]), c(A[0], A[1]), np.mean([c(A[i], A[i+1]) for i in range(2, 6)]), c(A[0], A[2]), np.mean([c(A[i], A[i+2]) for i in range(2, 6)]), A[1].mean() / A[2:6].mean(), A[1].std() / A[2:6].std()])
    return np.mean(o, 0)
np.set_printoptions(precision=3, suppress=True, linewidth=200)
print('mean ratio, sd ratio, lag-1 in row 0, lag-1 inner, corr row 0-1, inner next, corr row 0-2, inner 2 apart, row 1 mean, row 1 sd')
for k, L in (('real', REAL1), ('made', MADE1)): print(k, 'rows   ', np.mean([f(load(p)) for p in L], 0)); print(k, 'columns', np.mean([f(load(p).T) for p in L], 0)); print(k, 'upper rows', np.mean([f(load(p.replace('_deep', '_upper'))) for p in L], 0))

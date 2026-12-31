from beside import *
from lib import REAL1, MADE1
for k, L in (('real', REAL1), ('made', MADE1)):
    b = [number(load(p))[0] for p in L]; w = np.load('rows_n7_whorls_half1.npz')[k][:, 0]; print(k, 'whorls with parallel neighbours, r =', np.corrcoef(b, w)[0, 1].round(2))

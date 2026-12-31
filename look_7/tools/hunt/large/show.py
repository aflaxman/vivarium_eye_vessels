from lib import *
import pickle, sys
d = pickle.load(open(sys.argv[1], 'rb')); lim = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
rows = []
for k in d['real'][0]:
    r = np.array([f.get(k, np.nan) for f in d['real']], float); m = np.array([f.get(k, np.nan) for f in d['made']], float)
    rows.append((abs(auc(r, m) - .5), k, np.nanmean(r), np.nanstd(r), np.nanmean(m), np.nanstd(m), auc(r, m)))
rows.sort(reverse=True)
for x in rows:
    if x[0] >= lim: print(f'{x[1]:28s} real {x[2]:8.3f} ({x[3]:.3f})  made {x[4]:8.3f} ({x[5]:.3f})  AUC {x[6]:.2f}')

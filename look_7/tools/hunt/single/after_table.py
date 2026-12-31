import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
g=lambda c,k: pickle.load(open(f'{W}after_{c}_{k}.pkl','rb'))
R=g('cache_eq','real'); A=g('cache_eq','made'); B=g('cache_sub','made'); rows=[]
for k in R[0]:
    r=np.array([x[k] for x in R]);a=np.array([x[k] for x in A]);b=np.array([x[k] for x in B]); rows.append((max(abs(auc(r,a)-.5),abs(auc(r,b)-.5)),k,r.mean(),r.std(),a.mean(),b.mean(),auc(r,a),auc(r,b)))
rows.sort(reverse=True)
print('AUC made eq | made eq with the upper copy taken out')
for x in rows[:75]: print(f'{x[1]:46s} real {x[2]:8.3f} +- {x[3]:6.3f} made {x[4]:8.3f} without copy {x[5]:8.3f}  AUC {x[6]:.3f} -> {x[7]:.3f}')

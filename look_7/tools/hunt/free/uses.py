# what does the machine use: its held-out score against the eight numbers, within each kind
import sys, json; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from abl import *
names=['n1_ghost','n2_spacing','n3_cells','n4_grain','n5_ring','n6_haze','n7_gaps','n8_border']
V=np.array([json.load(open(f'first_{n}.json')) for n in names]).T
S=np.zeros(len(y))
for seed in range(3):
    X=machine(A,7,36,seed)
    for s in range(3):
        for tr,te in StratifiedGroupKFold(6,shuffle=True,random_state=s).split(X,y,g): S[te]+=make_pipeline(StandardScaler(),LogisticRegression(C=.01,max_iter=3000)).fit(X[tr],y[tr]).decision_function(X[te])
print('machine, held out within the first half: auc %.3f'%roc_auc_score(y,S))
for k,n in enumerate(names):
    print(f'{n:12s} correlation with the machine score: within real {np.corrcoef(V[y==0,k],S[y==0])[0,1]:+.2f} within made {np.corrcoef(V[y==1,k],S[y==1])[0,1]:+.2f}   (made is the higher score)')
Z=V.copy()
for t in (0,1): Z[y==t]=(Z[y==t]-Z[y==t].mean(0))/Z[y==t].std(0)
print('numbers among themselves, within a kind'); print(np.round(np.corrcoef(Z.T),2))
from sklearn.linear_model import LinearRegression
Sz=S.copy(); 
for t in (0,1): Sz[y==t]=(S[y==t]-S[y==t].mean())/S[y==t].std()
print('share of the machine score explained by the eight, within kinds: %.2f'%LinearRegression().fit(Z,Sz).score(Z,Sz))
for n,k in zip(names,range(8)): o=np.argsort(V[:34,k]); q=np.argsort(V[34:,k]); print(n,'real lowest',[(int(i)+1,round(V[i,k],3)) for i in o[:2]],'highest',[(int(i)+1,round(V[i,k],3)) for i in o[-2:]],'| made lowest',[(int(i)+1,round(V[34+i,k],3)) for i in q[:2]],'highest',[(int(i)+1,round(V[34+i,k],3)) for i in q[-2:]])

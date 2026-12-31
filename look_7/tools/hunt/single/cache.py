import sys,pickle,os
sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from lines import *
H='/dev/shm/d/hunt/'
k,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
os.makedirs(H+'work_single/cache',exist_ok=True)
for i in range(a,b+1):
    assert i<=(34 if k=='real' else 24)
    I=load(f'{H}{k}/{i:02d}_deep.png'); ln,sk,br,S=lines(I)
    pickle.dump(dict(lines=ln,sk=sk,br=br,S=S.astype(np.float32),I=I),open(f'{H}work_single/cache/{k}_{i:02d}.pkl','wb'))
    print(k,i,len(ln),round(sum(l['L'] for l in ln)/9/100,2),'mm/mm2',round(np.mean([l['L'] for l in ln]),2),flush=True)

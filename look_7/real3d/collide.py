# do capillaries run through wide vessels now that both lie at one depth?
import sys,pickle; sys.path.insert(0,'SCRATCH/threed/src')
from vivarium_eye_vessels.octa import truth
for D in ('/dev/shm/d/last/Q','/dev/shm/d/z/B'):
    for e in (532,536,540):
        n,s,m,L=pickle.load(open(f'{D}/pk_{e}.pkl','rb'))[:4]; f=m['field']; t=truth.through_each_other(n,s,m,tuple(f['centre']),2.9)
        t=t if isinstance(t,dict) else dict(t); print(D[-1],e,{k:(round(v,2) if isinstance(v,float) else v) for k,v in t.items() if not isinstance(v,(dict,list))}, {k:v for k,v in t.items() if isinstance(v,dict)} if e==532 else '')

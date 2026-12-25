"""What moves a feature: python cal_moves.py BASE X.json 'FEATURE' ...  (from the kept evaluations of a round that began at X)"""
import sys,json; sys.argv,A=[sys.argv[0],sys.argv[1],sys.argv[2],"/tmp/x","0"],sys.argv; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
from cal_run import P,settings,held
if __name__=="__main__":
    base=A[1]; x=json.load(open(A[2])); x={k:float(x[k]) for k in P}; feats=A[3:]; E=(2001,2005,6001)
    def got(y):
        out=[]
        for e in E:
            k=hashlib.sha1(json.dumps([settings(y),base,str(e)],sort_keys=True).encode()).hexdigest()[:20]; f=f"{KEPT}/{k}.json"
            if not os.path.exists(f): return None
            out.append(json.load(open(f)))
        return out
    with ProcessPoolExecutor(2) as pool: T=Target(pool)
    z0=T.z(got(x)); R={}
    for k in P:
        st=P[k][0]; v=held(k,x[k]+st); v=v if abs(v-x[k])>.4*st else held(k,x[k]-st); g=got({**x,k:v})
        if g is not None: R[k]=(T.z(g)-z0)/((v-x[k])/st)
    for f in feats:
        i=T.names.index(f); o=sorted(R,key=lambda k:-abs(R[k][i]))[:9]; print(f"{f}: now {z0[i]:.1f} | a step of "+", ".join(f"{k} {R[k][i]:+.2f}" for k in o))
    n=np.array([np.sqrt((R[k]**2).mean()) for k in R]); o=np.argsort(-n); print("how much a step moves all: "+", ".join(f"{list(R)[i]} {n[i]:.2f}" for i in o))

"""Group scores and named features of changes of a settings file. python sweep5.py BASE START.json CHANGES.json [FEATURE,FEATURE]   (CHANGES: name -> {setting: value} or {"+setting": step})"""
import sys,json; A=list(sys.argv); sys.path[:0]=["/dev/shm/look2"]
import cal7
from cal7 import *
def main():
    base,x,V=A[1],json.load(open(A[2])),json.load(open(A[3])); show=(A[4] if len(A)>4 else "haze ").split(",")
    if base not in cal.BASES: cal.BASES[base]=base
    ys=[]
    for n,ch in V.items(): y={k:float(x[k]) for k in P}; [y.__setitem__(k.lstrip("+"),y[k[1:]]+v if k[0]=="+" else v) for k,v in ch.items()]; ys.append(y)
    with ProcessPoolExecutor(4) as pool:
        G=Goal(pool); r=list(pool.map(job,[(settings(y),base,e) for y in ys for e in E],chunksize=1))
        N=[n for n in G.names if any(n.startswith(q) for q in show)]
        for i,n in enumerate(V): z=G.z(r[3*i:3*i+3]); o=np.argsort(-np.abs(z)*np.sqrt(G.W))[:8]; print(f"{n:10s} {G.loss(z):.3f} {G.by(z)} | far "+"; ".join(f"{G.names[k]} {z[k]:.1f}" for k in o))
        print("shown: "+"; ".join(N))
        for i,n in enumerate(V): z=G.z(r[3*i:3*i+3]); print(f"{n:10s} "+" ".join(f"{z[G.names.index(q)]:5.1f}" for q in N))
if __name__=="__main__": main()

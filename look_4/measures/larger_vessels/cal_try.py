import sys,json,time; sys.path[:0]=["/dev/shm/look2"]
from cal import *
import cal
if __name__=="__main__":
    q=json.load(open("/dev/shm/look2/f28.json"))["Q3c"]; s={**{f"shape.{k}":v for k,v in q["shape"].items()},**q["cam"],"speckle_corr":.65,"overlap_b":.65}
    with ProcessPoolExecutor(4) as pool:
        t=time.time(); T=Target(pool); print("target",round(time.time()-t),"s",len(T.names)); E=(2001,2005,6001)
        for name,base,x in (("H0","C3",s),("L3","C3",{**s,"display.local_background":[.76,12.]}),("V5","pk",{**s,"shape.middle":1.,"shape.clot":0.,"shape.risers":.6,"speckle_corr":.6,"overlap_b":.6,"slabs.deep.top":["ZEISS_IPL",-24.],"noise.1.top":["ZEISS_IPL",-24.],"fill":{"to":25.,"lumen":.6}})):
            t=time.time(); z=T.z(list(pool.map(cal._job,[(x,base,e) for e in E]))); print(name,"deep",round(rms(z[T.deep]),3),"upper",round(rms(z[~T.deep]),3),round(time.time()-t),"s"); o=np.argsort(-np.abs(np.where(T.deep,0,z)))[:8]; print("   upper:", "; ".join(f"{T.names[k][6:]} {z[k]:.1f}" for k in o))
        for i,q in enumerate(UPPER): R=T.R; z=(R[i]-np.delete(R,i,0).mean(0))/T.s; print(q,"against the others: deep",round(rms(z[T.deep]),2),"upper",round(rms(z[~T.deep]),2))

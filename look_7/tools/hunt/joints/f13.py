from base import *
from f9 import skel
from f2 import trace
from skimage.measure import regionprops
def numbers(p):
    a=load(p); t,d=tissue(a); o={}; A=t.sum()*1e-4
    for sg in (0.7,1.0):
        sk,b=skel(a,t,sg,34,4); c=crossing(sk); j=c>=3; jd=nd.binary_dilation(j,S8)&sk; jl,nj=nd.label(jd,S8); l=(sk&t).sum()*0.0118
        ring=nd.grey_dilation(jl,footprint=S8)*(sk&~jd); st={}
        for y,x in zip(*np.nonzero(ring)): st.setdefault(ring[y,x],[]).append((y,x))
        cen=nd.center_of_mass(jd,jl,range(1,nj+1)); ang=[]; big=[]; n3=0; n4=0; dd=[]; third=[]
        g=nd.gaussian_filter(a,1.0)
        for i in range(1,nj+1):
            cy,cx=cen[i-1]
            if not t[int(round(cy)),int(round(cx))]: continue
            arms=[]; used=set()
            for s in st.get(i,[]):
                if s in used: continue
                px,why=trace(sk,jd,*s,7); used|=set(px[:3]); k=min(len(px),5)-1; arms.append((np.arctan2(-(px[k][0]-cy),px[k][1]-cx),np.mean([g[q] for q in px]),why))
            if len(arms)>=4: n4+=1
            if len(arms)==3:
                n3+=1; th=np.array([r[0] for r in arms]); best=None
                for u in range(3):
                    v,w=[q for q in range(3) if q!=u]; op=abs((th[v]-th[w]+np.pi)%(2*np.pi)-np.pi)
                    if best is None or op>best[0]: 
                        ax=np.arctan2(np.sin(th[v])-np.sin(th[w]),np.cos(th[v])-np.cos(th[w])); an=abs((th[u]-ax+np.pi/2)%np.pi-np.pi/2); best=(op,an,u,v,w)
                ang.append(np.degrees(best[1])); big.append(np.degrees(best[0])); third.append(arms[best[2]][1]/np.mean([arms[best[3]][1],arms[best[4]][1]])); dd.append(d[int(round(cy)),int(round(cx))])
        ang=np.array(ang); big=np.array(big); dd=np.array(dd); P=f's{sg}_'
        for lo,hi in ((0,35),(35,55),(55,75),(75,91)): o[P+f'branch_{lo}-{hi}']=((ang>=lo)&(ang<hi)).sum()/l
        o[P+'three']=n3/l; o[P+'four']=n4/l; o[P+'branch_angle_mean']=ang.mean(); o[P+'straight_mean']=big.mean(); o[P+'third_over_line']=np.mean(third)
    for sg,q in ((1.0,35),(0.7,34)):
        g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4); dk=(g<=np.percentile(g[t],100-q))|~t; lab,n=nd.label(dk); rp=[r for r in regionprops(lab) if r.area<3000 and t[int(r.centroid[0]),int(r.centroid[1])]]
        ar=np.array([r.area for r in rp])*100.; el=np.array([r.eccentricity for r in rp if r.area>=6]); P=f'cell{sg}_'
        o[P+'n']=len(ar)/A
        for lo,hi in ((0,400),(400,1200),(1200,3000),(3000,10000),(10000,1e9)): o[P+f'{lo}-{int(hi)}']=((ar>=lo)&(ar<hi)).sum()/A
        o[P+'ecc']=el.mean() if len(el) else np.nan
        m=t&~nd.binary_dilation(middle(a),iterations=30); nr=t&~m
        cy=np.array([r.centroid for r in rp]); w=np.array([nr[int(u),int(v)] for u,v in cy]) if len(cy) else np.zeros(0,bool); o[P+'near']=w.sum()/(nr.sum()*1e-4); o[P+'far']=(~w).sum()/(m.sum()*1e-4)
    return o

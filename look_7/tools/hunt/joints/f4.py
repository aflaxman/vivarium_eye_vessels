from ridge import *
from scipy.spatial import cKDTree
def pairs(y,x,R):
    P=cKDTree(np.c_[y,x]).query_pairs(R,output_type='ndarray'); return np.r_[P,P[:,::-1]].T
def geo(y,x,an,i,j):
    dy=-(y[j]-y[i]); dx=x[j]-x[i]; c,s=np.cos(an[i]),np.sin(an[i])
    al=np.abs(dx*c+dy*s); ac=np.abs(-dx*s+dy*c); dt=np.abs(an[j]-an[i]); return al,ac,np.degrees(np.minimum(dt,np.pi-dt))
def numbers(p):
    a0=load(p); a=a0/np.maximum(nd.gaussian_filter(a0,15),5); t,d=tissue(a0,away=5,edge=3); o={}
    A=t.sum()
    for s,fr in ((0.8,.11),(1.2,.085),(1.7,.065),(2.3,.045)):
        y,x,an,st,m,g,_=ridges(a,s,fr,t); iy=np.clip(np.round(y).astype(int),0,299); ix=np.clip(np.round(x).astype(int),0,299)
        k=t[iy,ix]; y,x,an,st,iy,ix=[v[k] for v in (y,x,an,st,iy,ix)]; n=len(y); rho=n/A
        # length of the piece a point belongs to
        lab,nl=nd.label(m&t,S8); sz=np.bincount(lab.ravel()); 
        i,j=pairs(y,x,10); al,ac,dt=geo(y,x,an,i,j); r=np.hypot(al,ac)
        cr=(dt>=60)&(r<=6); o[f's{s}_cross60']=cr.sum()/(n*rho*np.pi*36/3)
        cr3=(dt>=60)&(r<=3); o[f's{s}_cross30']=cr3.sum()/(n*rho*np.pi*9/3)
        pa=(dt<=30)&(al<=4); b=pa&(ac>=5.5)&(ac<=8); o[f's{s}_par70']=b.sum()/(n*rho*8*2.5*2/3)
        b=pa&(ac>=2)&(ac<=4.5); o[f's{s}_par30']=b.sum()/(n*rho*8*2.5*2/3)
        if s==1.2:
            dd=d[iy,ix]; br=nd.gaussian_filter(a0,1.0)[iy,ix]; q=np.median(st)
            for nm,sel in (('near',dd<30),('mid',(dd>=30)&(dd<70)),('far',dd>=70),('strong',st>q),('weak',st<=q),('hor',np.abs(np.sin(an))<.5),('ver',np.abs(np.sin(an))>.866),('top',iy<100),('low',iy>=200)):
                ns=max(sel.sum(),1); f=sel[i]
                o[f'c60_{nm}']=(cr&f).sum()/(ns*rho*np.pi*36/3); o[f'p70_{nm}']=(pa&(ac>=5.5)&(ac<=8)&f).sum()/(ns*rho*8*2.5*2/3)
            ss=st[i]>q; sj=st[j]>q; ns=(st>q).sum()
            o['c60_both_strong']=(cr&ss&sj).sum()/(ns*(ns/A)*np.pi*36/3); o['p70_both_strong']=(pa&(ac>=5.5)&(ac<=8)&ss&sj).sum()/(ns*(ns/A)*8*2.5*2/3)
            # same component or another one
            L=lab[iy,ix]; same=L[i]==L[j]; big=sz[L]>=10
            o['c60_same']=(cr&same).sum()/n; o['c60_other']=(cr&~same).sum()/n
            nb=big.sum(); f=big[i]&big[j]; o['c60_long']=(cr&f).sum()/(nb*(nb/A)*np.pi*36/3); o['p70_long']=(pa&(ac>=5.5)&(ac<=8)&f).sum()/(nb*(nb/A)*8*2.5*2/3)
            for lo in range(1,10): 
                b=(dt<=20)&(al<=4)&(ac>=lo-.5)&(ac<lo+.5); o[f'prof_par_{lo}0um']=b.sum()/(n*rho*8*2*20/90)
                b=(dt>=70)&(r>=lo-.5)&(r<lo+.5); o[f'prof_cross_{lo}0um']=b.sum()/(n*rho*2*np.pi*lo*20/90)
            o['share_long']=big.mean(); o['piece_mean']=sz[1:].mean()
    return o
if __name__=='__main__':
    # test: parallel lines 60 um apart: par70 high, cross 0; a net: cross high
    p=np.zeros((300,300)); p[::6]=200; from PIL import Image; Image.fromarray(np.clip(nd.gaussian_filter(p,1)*2,0,255).astype(np.uint8)).save('t1.png')
    p=np.zeros((300,300)); p[::12]=200; p[:,::12]=200; Image.fromarray(np.clip(nd.gaussian_filter(p,1)*2,0,255).astype(np.uint8)).save('t2.png')
    for f in ('t1.png','t2.png'): 
        q=numbers(f); print(f,{k:round(float(q[k]),2) for k in ('s1.2_cross60','s1.2_par70','s1.2_par30','prof_par_60um','prof_cross_60um')})

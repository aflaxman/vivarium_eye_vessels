from ridge import *
from f4 import pairs,geo
def numbers(p):
    a0=load(p); a=a0/np.maximum(nd.gaussian_filter(a0,15),5); t,d=tissue(a0,away=5,edge=3); o={}; A=t.sum()
    for s,fr in ((0.8,.11),(1.2,.085),(1.7,.065)):
        y,x,an,st,m,g,_=ridges(a,s,fr,t); iy=np.clip(np.round(y).astype(int),0,299); ix=np.clip(np.round(x).astype(int),0,299)
        k=t[iy,ix]; y,x,an,st,iy,ix=[v[k] for v in (y,x,an,st,iy,ix)]; n=len(y)
        sn=np.abs(np.sin(an)); H=sn<np.sin(np.pi/8); V=sn>np.cos(np.pi/8); D=~H&~V
        P=f's{s}_'
        o[P+'hor']=H.mean(); o[P+'ver']=V.mean(); o[P+'h_over_v']=H.sum()/max(V.sum(),1)
        for nm,sel in (('top',iy<100),('mid',(iy>=100)&(iy<200)),('low',iy>=200),('left',ix<100),('right',ix>=200)):
            o[P+f'hv_{nm}']=(H&sel).sum()/max((V&sel).sum(),1); o[P+f'hor_{nm}']=(H&sel).sum()/max(sel.sum(),1); o[P+f'ver_{nm}']=(V&sel).sum()/max(sel.sum(),1)
        if s!=1.7:
            i,j=pairs(y,x,24); al,ac,dt=geo(y,x,an,i,j); r=np.hypot(al,ac)
            fa=(r>=15)&(r<24); W=np.pi*(24**2-15**2)
            cr=dt>=60
            o[P+'cross60_rel']=(cr&(r<=6)).sum()/36/((cr&fa).sum()/(24**2-15**2))
            o[P+'cross30_rel']=(cr&(r<=3)).sum()/9/((cr&fa).sum()/(24**2-15**2))
            pa=dt<=30; o[P+'par70_rel']=(pa&(al<=4)&(ac>=5.5)&(ac<=8)).sum()/(8*2.5*2)/((pa&fa).sum()/W)
            for nm,sel in (('hor',H),('ver',V),('dia',D)):
                f=sel[i]; o[P+'cross60_rel_'+nm]=(f&cr&(r<=6)).sum()/36/((f&cr&fa).sum()/(24**2-15**2))
                o[P+'par70_rel_'+nm]=(f&pa&(al<=4)&(ac>=5.5)&(ac<=8)).sum()/40/((f&pa&fa).sum()/W)
                for q in ('top','mid','low'):
                    z=f&({'top':iy<100,'mid':(iy>=100)&(iy<200),'low':iy>=200}[q])[i]
                    o[P+f'par70_{nm}_{q}']=(z&pa&(al<=4)&(ac>=5.5)&(ac<=8)).sum()/40/((z&pa&fa).sum()/W)
    return o
if __name__=='__main__':
    # test: horizontal lines only give hor 1
    p=np.zeros((300,300)); p[::6]=200; from PIL import Image
    q=numbers('t1.png'); print({k:round(float(q[k]),2) for k in ('s1.2_hor','s1.2_ver','s1.2_par70_rel')})

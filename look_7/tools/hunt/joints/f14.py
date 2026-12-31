from base import *
from f2 import joints
def width(g,y,x,th,R=6,step=0.25):
    """full width at half of the top across a line that runs in direction th, in um"""
    s=np.arange(-R,R+step/2,step); v=nd.map_coordinates(g,[y+s*np.cos(th),x+s*np.sin(th)],order=1,mode='nearest'); c=len(s)//2; k=c-4+v[c-4:c+5].argmax(); h=v[k]/2
    r=np.nonzero(v[k:]<h)[0]; l=np.nonzero(v[:k+1][::-1]<h)[0]
    if not len(r) or not len(l): return np.nan
    return (r[0]+l[0])*step*10
def numbers(p):
    a=load(p); J,len_,sk,t,d,g1=joints(a,1.0,30); g=nd.gaussian_filter(a,0.5); o={}; rw=[]; rb=[]; allw=[]; side=[]; lineb=[]
    for cy,cx,dd,arms in J:
        w=[]; b=[]
        for th,br,n,why,px in arms:
            if len(px)<5: continue
            q=[width(g,*p_,th) for p_ in px[1:8]]; q=np.nanmedian(q) if np.isfinite(q).any() else np.nan; w.append(q); b.append(br)
        if len(w)==3 and np.isfinite(w).all():
            w=np.array(w); b=np.array(b); i=w.argmax(); rw.append(w[i]/np.delete(w,i).mean()); i=b.argmax(); rb.append(b[i]/np.delete(b,i).mean()); allw+=list(w); side.append(np.corrcoef(w,b)[0,1] if w.std()>0 else np.nan)
    o['widest_over_others']=np.mean(rw); o['brightest_over_others']=np.mean(rb); o['share_widest_1.4']=np.mean(np.array(rw)>1.4); o['share_brightest_1.4']=np.mean(np.array(rb)>1.4); o['arm_width_mean']=np.mean(allw); o['arm_width_cv']=np.std(allw)/np.mean(allw); o['n']=len(rw)
    o['width_goes_with_brightness']=np.nanmean(side)
    return o
if __name__=='__main__':
    z=np.zeros((60,60)); z[30,:]=100; z=nd.gaussian_filter(z,1.5); print('width of a gaussian line of sigma 15 um: ',width(z,30,30,0.0),'want 35')
    z=z.T; print(width(z,30,30,np.pi/2),'want 35')

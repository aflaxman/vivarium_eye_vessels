from base import *
def ridges(a,s=1.2,frac=0.085,t=None):
    """crest lines: places where the second derivative across is most negative and the value is a maximum across; the strongest `frac` of the pixels of the tissue. gives y,x,direction of the line (0..pi, x to the right, y up), strength"""
    g=nd.gaussian_filter(a,s)
    gyy=nd.gaussian_filter(a,s,order=(2,0)); gxx=nd.gaussian_filter(a,s,order=(0,2)); gxy=nd.gaussian_filter(a,s,order=(1,1))
    gy=nd.gaussian_filter(a,s,order=(1,0)); gx=nd.gaussian_filter(a,s,order=(0,1))
    tmp=np.sqrt(((gxx-gyy)/2)**2+gxy**2); l1=(gxx+gyy)/2-tmp  # most negative
    # normal direction: eigenvector of l1
    nx=gxy; ny=l1-gxx; f=np.abs(gxy)<1e-9
    nx=np.where(f,(gxx<=gyy)*1.0,nx); ny=np.where(f,(gxx>gyy)*1.0,ny)
    n=np.hypot(nx,ny); nx=nx/n; ny=ny/n
    # offset to the crest along the normal (Steger)
    with np.errstate(all='ignore'): off=-(gx*nx+gy*ny)/l1
    ok=(l1<0)&(np.abs(off*nx)<=0.5)&(np.abs(off*ny)<=0.5)
    st=-l1
    if t is None: t=np.ones(a.shape,bool)
    k=int(round(frac*t.sum())); v=np.sort(st[ok&t])[::-1]; th=v[min(k,len(v)-1)]
    m=ok&(st>=th)
    y,x=np.nonzero(m)
    ang=np.arctan2(nx[m],ny[m])%np.pi  # line direction = normal turned by 90 degrees: normal (nx,ny down) -> line (-ny, nx down) ; y up: angle=atan2(-nx,-ny)
    return y+off[m]*ny[m],x+off[m]*nx[m],ang,st[m],m,g,(nx,ny,l1)
if __name__=='__main__':
    a=np.zeros((100,100))
    for k in range(60): a[80-k//2,20+k]=100   # rises to the right with slope 1/2 : 26.6 degrees
    a=nd.gaussian_filter(a,1.2)
    y,x,an,*_=ridges(a,1.2,0.005); print(np.round(np.degrees(np.median(an)),1),'want 26.6',len(y))
    b=np.zeros((100,100)); b[50,10:90]=100; print(np.round(np.degrees(np.median(ridges(nd.gaussian_filter(b,1.2),1.2,.007)[2]))),'want 0 or 180')

HEAD='''"""{doc}
call: python -B {name}.py PATH_deep.png [PATH_deep.png ...]   -> one row a picture: path, number
picture: 300 x 300 pixels of 10 um, 8-bit grey, rows = fast direction x"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
S8=np.ones((3,3),int)
def load(p): return np.array(Image.open(p)).astype(float)
def middle(a):
    """the dark middle: piece about the centre where the excess over the local mean, spread over 70 um, lies below 0.45 of its median farther out than 0.8 mm"""
    g=nd.gaussian_filter(a,1.0); s=nd.gaussian_filter(np.maximum(g-nd.gaussian_filter(a,10),0),7)
    yy,xx=np.mgrid[:a.shape[0],:a.shape[1]]; r=np.hypot(yy-a.shape[0]/2,xx-a.shape[1]/2)
    low=s<0.45*np.median(s[r>80]); lab,n=nd.label(low); c=lab[(r<60)&low]
    if c.size==0: return np.zeros(a.shape,bool)
    return nd.binary_fill_holes(nd.binary_opening(lab==np.bincount(c)[1:].argmax()+1,iterations=4))
def tissue(a,away=5,edge=4):
    """all farther than `away` pixels from the dark middle and `edge` from the border of the picture"""
    m=middle(a); d=nd.distance_transform_edt(~m) if m.any() else np.full(a.shape,999.); e=np.zeros(a.shape,bool); e[edge:-edge,edge:-edge]=True
    return (d>away)&e
'''
SK='''from skimage.morphology import skeletonize
def crossing(sk):
    p=np.pad(sk.astype(int),1); r=[p[:-2,1:-1],p[:-2,2:],p[1:-1,2:],p[2:,2:],p[2:,1:-1],p[2:,:-2],p[1:-1,:-2],p[:-2,:-2]]
    return sum(((r[i]==0)&(r[(i+1)%8]==1)).astype(int) for i in range(8))*sk
def prune(sk,L):
    """cut free twigs shorter than L pixels, once"""
    sk=sk.copy(); c=crossing(sk); jd=nd.binary_dilation(c>=3,S8)&sk; seg=sk&~jd; lab,n=nd.label(seg,S8)
    if n==0: return sk
    size=np.bincount(lab.ravel(),minlength=n+1); end=np.bincount(lab[(c==1)&seg].ravel(),minlength=n+1)>0
    touch=np.zeros(n+1,bool); touch[np.unique(lab[(nd.grey_dilation(np.where(jd,1,0),footprint=S8)>0)&seg])]=True
    kill=end&touch&(size<L); kill[0]=False; sk[kill[lab]]=False; return skeletonize(sk)
def lines(a,t,sg=0.7,share=34,L=4):
    """middle lines of the brightest `share` percent of the tissue (picture smoothed by sg pixels, over its mean about the place, sigma 120 um), twigs below L pixels cut, pieces below 6 pixels left out"""
    g=nd.gaussian_filter(a,sg); g=g/np.maximum(nd.gaussian_filter(a,12),4); sk=prune(skeletonize(g>np.percentile(g[t],100-share)),L)
    lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); k=sz>=6; k[0]=False; return k[lab]
'''
RI='''from scipy.spatial import cKDTree
def ridges(a,s,frac,t):
    """crest points: second derivative across the line most negative, maximum across within the pixel; the strongest `frac` of the tissue pixels; y, x, direction 0..pi (x right, y up)"""
    f=lambda o: nd.gaussian_filter(a,s,order=o)
    gyy,gxx,gxy,gy,gx=f((2,0)),f((0,2)),f((1,1)),f((1,0)),f((0,1)); l=(gxx+gyy)/2-np.sqrt(((gxx-gyy)/2)**2+gxy**2)
    nx=gxy; ny=l-gxx; z=np.abs(gxy)<1e-9; nx=np.where(z,(gxx<=gyy)*1.0,nx); ny=np.where(z,(gxx>gyy)*1.0,ny); n=np.hypot(nx,ny); nx=nx/n; ny=ny/n
    with np.errstate(all='ignore'): off=-(gx*nx+gy*ny)/l
    ok=(l<0)&(np.abs(off*nx)<=0.5)&(np.abs(off*ny)<=0.5); k=int(round(frac*t.sum())); v=np.sort(-l[ok&t])[::-1]; m=ok&(-l>=v[min(k,len(v)-1)])
    y,x=np.nonzero(m); an=np.arctan2(nx[m],ny[m])%np.pi; y=y+off[m]*ny[m]; x=x+off[m]*nx[m]
    q=t[np.clip(np.round(y).astype(int),0,299),np.clip(np.round(x).astype(int),0,299)]; return y[q],x[q],an[q]
def pairs(y,x,an,R):
    P=cKDTree(np.c_[y,x]).query_pairs(R,output_type='ndarray'); i,j=np.r_[P,P[:,::-1]].T; dy=-(y[j]-y[i]); dx=x[j]-x[i]; c,s=np.cos(an[i]),np.sin(an[i])
    dt=np.abs(an[j]-an[i]); return np.abs(dx*c+dy*s),np.abs(-dx*s+dy*c),np.degrees(np.minimum(dt,np.pi-dt))
def flat(a): return a/np.maximum(nd.gaussian_filter(a,15),5)
'''
AC='''def ac(f,m,dy,dx):
    """correlation of f with itself moved by dy rows and dx columns, over places where both lie in m"""
    H,W=f.shape; A=(slice(max(0,dy),H+min(0,dy)),slice(max(0,dx),W+min(0,dx))); B=(slice(max(0,-dy),H+min(0,-dy)),slice(max(0,-dx),W+min(0,-dx)))
    k=m[A]&m[B]; mu=f[m].mean(); return ((f[A][k]-mu)*(f[B][k]-mu)).mean()/f[m].var()
'''
MAIN='''if __name__=='__main__':
    for p in sys.argv[1:]: print(p,'%.4f'%number(load(p)))
'''
N={
'joints_per_mm':('joints a millimetre of line',SK,'''def number(a):
    t=tissue(a); sk=lines(a,t); j=crossing(sk)>=3; jl,n=nd.label(nd.binary_dilation(j,S8)&sk,S8)
    y,x=np.round(np.array(nd.center_of_mass(j,jl,range(1,n+1)))).astype(int).T; return t[y,x].sum()/((sk&t).sum()*0.0118)
'''),
'alone_lines':('lines of 160 um or more without any joint (both ends free), wholly in the tissue, a square millimetre',SK,'''def number(a):
    t=tissue(a); sk=lines(a,t); lab,n=nd.label(sk,S8); sz=np.bincount(lab.ravel(),minlength=n+1); j=np.bincount(lab[crossing(sk)>=3],minlength=n+1)>0
    ins=np.asarray(nd.minimum(t.astype(int),lab,range(n+1)))>0; k=(~j)&ins&(sz>=16); k[0]=False; return k.sum()/(t.sum()*1e-4)
'''),
'closed_cells':('closed dark cells a square millimetre: pieces of the darker 65 percent of the tissue (picture smoothed by 10 um, over its mean about the place) that are shut in by brighter pixels all round','','''def number(a):
    t=tissue(a); g=nd.gaussian_filter(a,1.0); g=g/np.maximum(nd.gaussian_filter(a,12),4); dk=(g<=np.percentile(g[t],65))&t; lab,n=nd.label(dk)
    ok=np.ones(n+1,bool); ok[0]=False; ok[np.unique(lab[nd.binary_dilation(~t)&dk])]=False; return ok.sum()/(t.sum()*1e-4)
'''),
'crosswise_near':('line pieces that stand crosswise (60 to 90 degrees) within 60 um of a line piece, a unit of area, over the same at 150 to 240 um',RI,'''def number(a):
    t=tissue(a,5,3); y,x,an=ridges(flat(a),1.2,0.085,t); al,ac,dt=pairs(y,x,an,24); r=np.hypot(al,ac); c=dt>=60
    return ((c&(r<=6)).sum()/36)/((c&(r>=15)&(r<24)).sum()/(24**2-15**2))
'''),
'parallel_beside':('parallel line pieces (within 30 degrees) 55 to 80 um to the side of a line piece (at most 40 um along), over the number expected by chance at the same density',RI,'''def number(a):
    t=tissue(a,5,3); y,x,an=ridges(flat(a),0.8,0.11,t); al,ac,dt=pairs(y,x,an,10); n=len(y)
    return ((dt<=30)&(al<=4)&(ac>=5.5)&(ac<=8)).sum()/(n*(n/t.sum())*8*2.5*2/3)
'''),
'dark_surround':('correlation of the grey (over its mean about the place) with the grey 40 um up or down and 20 um to the side, in the tissue',AC,'''def number(a):
    t=tissue(a,5,3); f=a/np.maximum(nd.gaussian_filter(a,12),4); return (ac(f,t,4,2)+ac(f,t,4,-2))/2
'''),
'dark_surround_middle':('correlation of the grey (over its mean about the place) with the grey 30 um up or down and 30 um to the side, inside the dark middle, 60 um away from its outline',AC,'''def number(a):
    m=nd.binary_erosion(middle(a),iterations=6); f=a/np.maximum(nd.gaussian_filter(a,12),4); return (ac(f,m,3,3)+ac(f,m,3,-3))/2 if m.sum()>1500 else float('nan')
'''),
'rows_over_columns':('line pieces within 22.5 degrees of the rows over those within 22.5 degrees of the columns (picture smoothed by 17 um)',RI,'''def number(a):
    t=tissue(a,5,3); y,x,an=ridges(flat(a),1.7,0.065,t); s=np.abs(np.sin(an)); return (s<np.sin(np.pi/8)).sum()/max((s>np.cos(np.pi/8)).sum(),1)
'''),
}
for k,(doc,extra,body) in N.items(): open(k+'.py','w').write(HEAD.replace('{doc}',doc).replace('{name}',k)+extra+body+MAIN)
print(list(N))

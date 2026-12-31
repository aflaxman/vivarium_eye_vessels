import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from PIL import ImageDraw
r,m=first(); P=r+m; A=[read(p) for p in P]; D=[outline(a) for a in A]
def narrow(a,d):
    """map of crest pixels whose next line is 40 to 55 um away; the same for 70 to 110 um; all crests"""
    R,th,st=ridges(a,1.6); K=R&(d>.15); K[:26]=K[-26:]=False; K[:,:26]=K[:,-26:]=False; i,j=np.nonzero(K); nx,ny=-np.sin(th[i,j]),np.cos(th[i,j]); W=ni.binary_dilation(R,np.array([[0,1,0],[1,1,1],[0,1,0]],bool)); N=np.zeros(a.shape); F=np.zeros(a.shape)
    for t in (1,-1):
        f=np.full(len(i),np.nan)
        for q in np.arange(3,26,.5):
            h=W[np.round(i+t*q*ny).astype(int),np.round(j+t*q*nx).astype(int)]&np.isnan(f); f[h]=q+1
        np.add.at(N,(i,j),(f>=4)&(f<5.5)); np.add.at(F,(i,j),(f>=7)&(f<11))
    return N,F,K
w=64; got=[]
for i in range(58):
    N,F,K=narrow(A[i],D[i]); u=lambda z: ni.uniform_filter(z.astype(float),w)*w*w; q=u(N)/np.maximum(u(F),20); ok=np.zeros((300,300),bool); ok[34:266,34:266]=True; ok&=ni.minimum_filter(D[i],w)>.1; v=np.where(ok,q,np.nan); lo,hi=np.nanargmin(v),np.nanargmax(v); got.append((np.nanmedian(v),v.flat[hi],np.unravel_index(hi,v.shape),v.flat[lo],np.unravel_index(lo,v.shape),N))
mk=sorted(range(34,58),key=lambda i:-got[i][1])[:3]; re=sorted(range(34),key=lambda i:got[i][3])[:3]
def tile(i,c,z=9):
    cy,cx=c; x0,y0=cx-w//2,cy-w//2; I=Image.fromarray(np.clip(A[i]*1.5,0,255).astype(np.uint8)[y0:y0+w,x0:x0+w]).resize((w*z,w*z),Image.BICUBIC).convert('RGB'); dr=ImageDraw.Draw(I)
    for yy,xx in zip(*np.nonzero(got[i][5][y0:y0+w,x0:x0+w])): dr.ellipse((xx*z+3,yy*z+3,xx*z+6,yy*z+6),fill=(255,60,60))
    dr.rectangle((0,0,170,12),fill=(0,0,0)); dr.text((2,1),P[i][-17:-9]+f' x{x0} y{y0}',fill=(255,255,0)); return I
S=Image.new('RGB',(3*(w*9+4),2*(w*9+4)))
for k,i in enumerate(re): S.paste(tile(i,got[i][4]),(k*(w*9+4),0)); print('real',P[i][-17:],'ratio %.2f window x0 %d y0 %d'%(got[i][3],got[i][4][1]-w//2,got[i][4][0]-w//2))
for k,i in enumerate(mk): S.paste(tile(i,got[i][2]),(k*(w*9+4),w*9+4)); print('made',P[i][-17:],'ratio %.2f window x0 %d y0 %d'%(got[i][1],got[i][2][1]-w//2,got[i][2][0]-w//2))
S.save('e2.png')
# border: the strongest real and an ordinary made one, rows 0-11, 70 columns, 12 times
v=[(a[0].mean()/a[5:25].mean()) for a in A]; i=int(np.argmax(v[:34])); j=34+int(np.argsort(v[34:])[12]); print('border row 0:',P[i][-17:],round(v[i],3),P[j][-17:],round(v[j],3))
T=Image.new('RGB',(100*10,2*(24*10+6)))
for k,q in enumerate((i,j)): T.paste(Image.fromarray(np.clip(A[q]*1.5,0,255).astype(np.uint8)[:24,100:200]).resize((1000,240),Image.NEAREST),(0,k*246))
T.save('e3.png')

import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from PIL import ImageDraw
r,m=first(); P=r+m; A=[read(p) for p in P]; U=[read(p.replace('_deep','_upper')) for p in P]; D=[outline(a) for a in A]; hp=lambda a:a-ni.gaussian_filter(a,3)
w=48; best=[]
for i,(a,u,d) in enumerate(zip(A,U,D)):
    x,z=hp(a),hp(u); f=lambda q: ni.uniform_filter(q.astype(np.float64),w); c=(f(x*z)-f(x)*f(z))/np.sqrt((f(x*x)-f(x)**2)*(f(z*z)-f(z)**2)); ok=np.zeros((300,300),bool); ok[25:275,25:275]=True; ok&=ni.minimum_filter(d,w)>.05; c=np.where(ok,c,np.nan)
    str_=f(z*z)/np.mean(z*z); 
    k=np.nanargmax(np.where(str_>1.0,c,np.nan)) if i>=34 else np.nanargmax(np.where(ok,str_*(np.abs(c)<.03),np.nan)); cy,cx=np.unravel_index(k,c.shape); best.append((c[cy,cx],cx,cy,str_[cy,cx]))
o=sorted(range(34,58),key=lambda i:-best[i][0])[:3]; q=sorted(range(34),key=lambda i:-best[i][3])[:3]
for i in o+q: print(P[i][-17:],'corr %.2f at x %d y %d  strength %.2f'%best[i])
def tile(a,cx,cy,t,g=1.5,z=6):
    x0,y0=cx-w//2,cy-w//2; I=Image.fromarray(np.clip(a*g,0,255).astype(np.uint8)[y0:y0+w,x0:x0+w]).resize((w*z,w*z),Image.BICUBIC).convert('RGB'); dr=ImageDraw.Draw(I); dr.rectangle((0,0,170,12),fill=(0,0,0)); dr.text((2,1),t+f' x{x0} y{y0}',fill=(255,255,0)); return I
S=Image.new('RGB',(6*292,2*292))
for k,i in enumerate(o): S.paste(tile(U[i],best[i][1],best[i][2],P[i][-17:-9]+' upper',1.),(k*584,0)); S.paste(tile(A[i],best[i][1],best[i][2],P[i][-17:-9]+' deep'),(k*584+292,0))
for k,i in enumerate(q): S.paste(tile(U[i],best[i][1],best[i][2],P[i][-17:-9]+' upper',1.),(k*584,292)); S.paste(tile(A[i],best[i][1],best[i][2],P[i][-17:-9]+' deep'),(k*584+292,292))
S.save('e1.png')

import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_free')
from head_part import *
from load import first
from PIL import ImageDraw
r,m=first(); P=r+m; A=[read(p) for p in P]; D=[outline(a) for a in A]; w=110
k=np.hypot(np.fft.fftfreq(300,.01)[:,None],np.fft.rfftfreq(300,.01)[None]); bp=lambda a,lo,hi: np.fft.irfft2(np.fft.rfft2(a-a.mean())*((k>=lo)&(k<hi)),a.shape)
res=[]
for a,d in zip(A,D):
    q=ni.uniform_filter(bp(a,4,6)**2,w)/ni.uniform_filter(bp(a,10,15)**2,w); ok=np.zeros((300,300),bool); ok[56:244,56:244]=True; ok&=ni.minimum_filter(d,w)>-.15; v=np.where(ok,q,np.nan); 
    if not ok.any(): res.append((np.nan,(0,0),np.nan,(0,0))); continue
    res.append((np.nanmax(v),np.unravel_index(np.nanargmax(v),v.shape),np.nanmin(v),np.unravel_index(np.nanargmin(v),v.shape)))
mk=sorted([i for i in range(34,58) if np.isfinite(res[i][0])],key=lambda i:-res[i][0])[:3]; re=sorted([i for i in range(34) if np.isfinite(res[i][2])],key=lambda i:res[i][2])[:3]
def tile(i,c,z=5):
    cy,cx=c; x0,y0=cx-w//2,cy-w//2; I=Image.fromarray(np.clip(A[i]*1.5,0,255).astype(np.uint8)[y0:y0+w,x0:x0+w]).resize((w*z,w*z),Image.BICUBIC).convert('RGB'); dr=ImageDraw.Draw(I); dr.rectangle((0,0,170,12),fill=(0,0,0)); dr.text((2,1),P[i][-17:-9]+f' x{x0} y{y0}',fill=(255,255,0)); return I
S=Image.new('RGB',(3*(w*5+4),2*(w*5+4)))
for n,i in enumerate(re): S.paste(tile(i,res[i][3]),(n*(w*5+4),0)); print('real',P[i][-17:],'%.3f'%res[i][2],'x0',res[i][3][1]-w//2,'y0',res[i][3][0]-w//2)
for n,i in enumerate(mk): S.paste(tile(i,res[i][1]),(n*(w*5+4),w*5+4)); print('made',P[i][-17:],'%.3f'%res[i][0],'x0',res[i][1][1]-w//2,'y0',res[i][1][0]-w//2)
S.save('e4.png')

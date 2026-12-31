from base import *
from PIL import Image
W=64; w=np.hanning(W)[:,None]*np.hanning(W)[None]
def pw(a,t):
    f=a/np.maximum(nd.gaussian_filter(a,12),4); P=np.zeros((W,W)); n=0
    for y in range(4,300-W-4,24):
        for x in range(4,300-W-4,24):
            if t[y:y+W,x:x+W].mean()>0.9:
                q=f[y:y+W,x:x+W]; P+=np.abs(np.fft.fft2((q-q.mean())*w))**2; n+=1
    return P/max(n,1)
def match(b,a):
    r=np.argsort(np.argsort(b.ravel(),kind='stable'),kind='stable'); return np.sort(a.ravel())[r].reshape(a.shape)
if __name__=='__main__':
    import os
    os.makedirs('fix',exist_ok=True); os.makedirs('spoil',exist_ok=True)
    PR=np.mean([pw(load(path('real',n)),tissue(load(path('real',n)))[0]) for n in range(1,35)],0); PM=np.mean([pw(load(path('made',n)),tissue(load(path('made',n)))[0]) for n in range(1,25)],0)
    H=np.sqrt(PR/PM); fy,fx=np.meshgrid(np.fft.fftfreq(W),np.fft.fftfreq(W),indexing='ij'); fr=np.hypot(fx,fy)
    H=np.fft.ifft2(np.fft.fft2(np.fft.fftshift(H))*0+np.fft.fft2(np.fft.fftshift(H))).real; H=np.fft.ifftshift(nd.gaussian_filter(H,0.7)); H[fr<0.03]=1; H=np.clip(H,.3,2.5)
    np.set_printoptions(linewidth=200,precision=2,suppress=True)
    print('factor on the amplitude, rows fy 0,.06,.. ; columns fx 0,.06,..'); print(H[0:33:4,0:33:4])
    def app(a,H):
        k=np.fft.fftshift(np.fft.ifft2(H).real); from scipy.signal import fftconvolve
        b=fftconvolve(np.pad(a,W,mode='reflect'),k,mode='same')[W:-W,W:-W]
        # centre of an even kernel lies at W//2: shift by one pixel is checked below
        return b
    z=np.zeros((101,101)); z[50,50]=1; e=app(np.pad(z,0),np.ones((W,W))); print('impulse goes to',np.unravel_index(e.argmax(),e.shape))
    s=np.array(np.unravel_index(e.argmax(),e.shape))-50
    k=np.fft.fftshift(np.fft.ifft2(H).real); c=np.unravel_index(k.argmax(),k.shape); print('kernel, centre row and column'); print(k[c[0]-6:c[0]+7,c[1]-6:c[1]+7])
    for n in range(1,25):
        a=load(path('made',n)); b=np.roll(app(a,H),tuple(-s),(0,1)); Image.fromarray(np.round(match(b,a)).astype(np.uint8)).save(f'fix/{n:02d}_deep.png')
    for n in range(1,35):
        a=load(path('real',n)); b=np.roll(app(a,1/H),tuple(-s),(0,1)); Image.fromarray(np.round(match(b,a)).astype(np.uint8)).save(f'spoil/{n:02d}_deep.png')

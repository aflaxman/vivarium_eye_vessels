import sys; sys.path[:0]=["/dev/shm/look2"]
from es import *  # noqa
K=load("dn20_kept_F3",["2001"]); k=K["2001"]
print({n:(np.shape(v) if np.ndim(v) else round(v,3)) for n,v in k.items()})
def ac(z): z=z-z.mean(); f=np.fft.fft2(z); c=np.real(np.fft.ifft2(np.abs(f)**2)); c/=c[0,0]; return [round(c[0,i],3) for i in range(5)],[round(c[i,0],3) for i in range(5)]
for n in ("q","z2"): z=k[n]; print(n,round(z.mean(),3),round(z.std(),3),[round(v,2) for v in np.percentile(z,(1,25,50,75,95,99,99.9))],ac(z))

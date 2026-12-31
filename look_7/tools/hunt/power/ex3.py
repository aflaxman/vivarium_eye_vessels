"""power by direction, by sector and by distance; and the 2D power by wavelength with the greys as they are and with one histogram"""
import sys, numpy as np
from common import *
from bank import *
from battery_eq import equal
from scipy import ndimage as ndi
out={}
def put(k,v): out.setdefault(k,[]).append(float(v))
which=range(int(sys.argv[1]),int(sys.argv[2]))
y=[]
n=300; yy,xx=np.mgrid[:n,:n]; inner=np.zeros((n,n),bool); inner[12:-12,12:-12]=True
for i in which:
    h=HALF1[i]; y.append(h.startswith('made'))
    a=load(ROOT+h+'_deep.png'); d=distance(a); w=inner&(d>10)
    m=d<0; cy,cx=yy[m].mean(),xx[m].mean()
    ang=np.degrees(np.arctan2(-(yy-cy),xx-cx))%180                      # direction from the middle of the dark, 0 = left or right
    side=w&((ang<30)|(ang>150)); top=w&(ang>60)&(ang<120)
    for nm,b in (('raw',a),('eq',equal(a))):
        R=respond(b); A2={k:np.abs(r)**2 for k,r in R.items()}
        P=np.array([[A2[s,o][w].mean() for o in range(NO)] for s in range(len(LAM))])
        for s in range(len(LAM)): put('%s pow %5.1f'%(nm,LAM[s]),P[s].sum()/P[1:9].sum())
        put('%s 2D power 14.8..42 over 5.2..10.5'%nm,P[5:9].sum()/P[2:5].sum())
        for s in range(0,9):
            put('%s share of lines along x, %5.1f, all'%(nm,LAM[s]),P[s,0]/P[s].sum())
            put('%s share of lines along y, %5.1f, all'%(nm,LAM[s]),P[s,3]/P[s].sum())
        if nm=='raw':
            for s in (0,2,4,5,6,7):
                for sn,sm in (('left and right',side),('above and below',top),('d 0.1-0.4 mm',w&(d<40)),('d 0.4-0.8 mm',w&(d>=40)&(d<80)),('d > 0.8 mm',w&(d>=80))):
                    q=np.array([A2[s,o][sm].mean() for o in range(NO)])
                    put('lines along x, %5.1f, %s'%(LAM[s],sn),q[0]/q.sum()); put('lines along y, %5.1f, %s'%(LAM[s],sn),q[3]/q.sum())
np.savez('ex3_%02d.npz'%which[0],y=np.array(y),names=np.array(list(out)),X=np.array([out[k] for k in out]))
print('done',which)

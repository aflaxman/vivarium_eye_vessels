import sys; sys.path.insert(0,'/dev/shm/d/hunt/work_single')
from feat1 import *
from prof import faz
from scipy import ndimage as nd
from PIL import Image
H='/dev/shm/d/hunt/'
def fn(D,Up):
    f={}; I=D['I']; L=D['lines']; M=faz(I); d=nd.distance_transform_edt(~M); out=d>5; U=Up.astype(float); us=nd.gaussian_filter(U,1.0)
    q=np.concatenate([l['q'] for l in L]); pq=np.concatenate([l['prof'][:,C0-1:C0+2].max(1) for l in L]); w=(nd.map_coordinates(d,q.T,order=1)>5); lu=nd.map_coordinates(us,q.T,order=1)
    e=np.quantile(us[out],np.linspace(0,1,11)); base=pq[w].mean(); f['_c']=[pq[w&(lu>=e[k])&(lu<=e[k+1])].mean()/base for k in range(10)]; f['_g']=[I[out&(us>=e[k])&(us<=e[k+1])].mean()/I[out].mean() for k in range(10)]; f['_e']=list(e)
    # wide and narrow upper vessels by the tracer-free rule: opening of the upper picture
    op=nd.grey_opening(nd.gaussian_filter(U,0.7),footprint=np.hypot(*np.mgrid[-3:4,-3:4])<=2.6); wide=op>np.percentile(op[out],90); wide=nd.binary_opening(wide,iterations=1); dw=nd.distance_transform_edt(~wide)
    lw=nd.map_coordinates(dw,q.T,order=1); f['upper wide share']=wide[out].mean()
    f['deep line level under wide upper / far']=pq[w&(lw<0.5)].mean()/pq[w&(lw>6)].mean(); f['deep line level 1-3px beside wide / far']=pq[w&(lw>=1)&(lw<3)].mean()/pq[w&(lw>6)].mean()
    far=w&(lw>5); hp=lambda a: nd.gaussian_filter(a,0.8)-nd.gaussian_filter(a,4.0); hu=nd.map_coordinates(hp(U),q.T,order=1); hi=np.quantile(hu[far],.85); lo=np.quantile(hu[far],.4)
    f['deep line level under a thin upper line / between']=pq[far&(hu>hi)].mean()/pq[far&(hu<lo)].mean()
    ofar=out&(dw>5); hU=hp(U); h2=np.quantile(hU[ofar],.85); l2=np.quantile(hU[ofar],.4); f['deep grey under a thin upper line / between']=I[ofar&(hU>h2)].mean()/I[ofar&(hU<l2)].mean(); f['deep grey under wide / far']=I[out&(dw<0.5)].mean()/I[ofar].mean()
    f['line mm per mm2 under thin upper / between']=((far&(hu>h2)).sum()/(ofar&(hU>h2)).sum())/((far&(hu<l2)).sum()/(ofar&(hU<l2)).sum())
    a=hp(I)[ofar]; b=hU[ofar]; f['fine corr deep-upper far from wide']=np.corrcoef(a,b)[0,1]
    m=out&(dw<=2); f['fine corr at wide']=np.corrcoef(hp(I)[m],hU[m])[0,1]
    # shift test: is it at the same place? correlation of the fine detail at shifts of 0..8 px
    hI=hp(I); z=lambda s:np.corrcoef(hI[20:280,20:280][ofar[20:280,20:280]],np.roll(hU,s,(0,1))[20:280,20:280][ofar[20:280,20:280]])[0,1]
    for s in ((0,0),(1,0),(-1,0),(0,1),(0,-1),(2,0),(0,2),(3,0),(0,3),(8,8)): f[f'fine corr shift y{s[0]} x{s[1]}']=z(s)
    return f
if __name__=='__main__':
    F={}
    for k,n in (('real',34),('made',24)):
        F[k]=[fn(pickle.load(open(f'{W}cache/{k}_{i:02d}.pkl','rb')),np.array(Image.open(f'{H}{k}/{i:02d}_upper.png'))) for i in range(1,n+1)]
    p={k:[np.mean([x.pop(z) for x in F[k]],0) for z in ('_c','_g','_e')] for k in F}
    table(F)
    for k in p: print(k,'deep LINE level by decile of the upper grey',np.round(p[k][0],2)); print(k,'deep PIXEL grey by decile',np.round(p[k][1],2)); print(k,'upper grey decile edges',np.round(p[k][2]))

from base import *
from f9 import skel
from PIL import Image, ImageDraw
def draw(kind,n,box,sc,sg=1.0,L=4):
    assert (kind=='real' and n<=34) or (kind=='made' and n<=24)
    a=load(path(kind,n)); t,d=tissue(a); sk,b=skel(a,t,sg,34,L); c=crossing(sk); comp,m=nd.label(sk,S8); csz=np.bincount(comp.ravel(),minlength=m+1); hasj=np.bincount(comp[c>=3],minlength=m+1)>0
    j=c>=3; jd=nd.binary_dilation(j,S8)&sk; seg=sk&~jd; lab,k=nd.label(seg,S8); e=np.bincount(lab[(c==1)&seg],minlength=k+1)
    x0,y0,w,h=box; I=Image.fromarray(np.clip(a[y0:y0+h,x0:x0+w]*1.6,0,255).astype(np.uint8)).resize((w*sc,h*sc),Image.BICUBIC); R=Image.merge('RGB',(I,I,I)); R2=R.copy(); dr=ImageDraw.Draw(R2)
    for yy,xx in zip(*np.nonzero(sk[y0:y0+h,x0:x0+w])):
        Y,X=yy+y0,xx+x0; cc=comp[Y,X]
        if not hasj[cc]: col=(0,230,120) if csz[cc]>=16 else (0,120,70)
        elif jd[Y,X]: col=(255,230,0)
        else: col=(255,70,70) if e[lab[Y,X]]==0 else (255,150,60)
        dr.rectangle([xx*sc+sc//2-1,yy*sc+sc//2-1,xx*sc+sc//2+1,yy*sc+sc//2+1],fill=col)
    return R,R2
def places(kind,n):
    a=load(path(kind,n)); t,d=tissue(a); sk,b=skel(a,t,0.7,34,4); c=crossing(sk); comp,m=nd.label(sk,S8); csz=np.bincount(comp.ravel(),minlength=m+1); hasj=np.bincount(comp[c>=3],minlength=m+1)>0
    al=np.nonzero(~hasj)[0]; al=al[al>0]; al=al[np.argsort(-csz[al])][:4]; g=nd.gaussian_filter(a,1.0)
    out=[(csz[k]*11.8,)+tuple(int(v) for v in np.round(nd.center_of_mass(comp==k)))[::-1] for k in al]
    jl,nj=nd.label(nd.binary_dilation(c>=3,S8)&sk&t,S8); J=np.zeros(a.shape); cy,cx=np.round(np.array(nd.center_of_mass(jl>0,jl,range(1,nj+1)))).astype(int).T; J[cy,cx]=1
    dens=nd.uniform_filter(J,30)*900/nd.uniform_filter(np.maximum((sk&t)*1.0,0),30).clip(1e-3)/900/0.0118; w=nd.uniform_filter(t*1.0,30)>.99; dens[~w]=0; i=np.unravel_index(dens.argmax(),dens.shape)
    return 'longest alone (um, x, y): '+str(out)+'  densest joints 0.3 mm box at x,y '+str((int(i[1]),int(i[0])))+' %.1f/mm'%dens.max()+' ; joints/mm %.2f'%(nj/((sk&t).sum()*0.0118))
if __name__=='__main__':
    for k,ns in (('real',(1,9,20,14)),('made',(1,6,10,20))):
        for n in ns: print(k,n,places(k,n))
    sc=7; b=(200,60,85,85); its=[('real',1),('made',1),('real',20),('made',6)]; S=Image.new('RGB',(2*(85*sc+6),4*(85*sc+16)),(90,90,90)); dr=ImageDraw.Draw(S)
    for r,(k,n) in enumerate(its):
        for c_,I in enumerate(draw(k,n,b,sc)): S.paste(I,(c_*(85*sc+6),r*(85*sc+16)+14))
        dr.text((4,r*(85*sc+16)+1),f'{k} {n:02d} {b}: green = stands alone (bright green 160 um or more), red = link between two joints, orange = twig, yellow = joint',fill=(255,255,255))
    S.save('o2.png'); print(S.size)

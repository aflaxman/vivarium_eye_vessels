import pickle,sys,numpy as np,warnings; warnings.filterwarnings("ignore")
R=((.75,.9),(.9,1.05),(1.05,1.2),(1.2,1.35),(1.35,1.5),(1.5,1.75),(1.75,2.05))
for f in sys.argv[1:]:
    nd,sg,m,_=pickle.load(open(f,"rb")); x,y=nd.x.to_numpy(),nd.y.to_numpy(); a,b=sg.a.to_numpy(),sg.b.to_numpy(); L=np.hypot(x[a]-x[b],y[a]-y[b]); cx,cy=m["field"]["centre"]; mx,my=.5*(x[a]+x[b])-cx,.5*(y[a]+y[b])-cy; r=np.hypot(mx,my); inn=(abs(mx)<1.5)&(abs(my)<1.5); bed=sg.bed.to_numpy(); rad=sg.radius.to_numpy()*1e3
    yy,xx=np.mgrid[-1.495:1.5:.01,-1.495:1.5:.01]; rr=np.hypot(xx,yy)
    for k in (2,3):
        out=[]
        for lo,hi in R: q=(r>=lo)&(r<hi)&inn&(bed==k); A=((rr>=lo)&(rr<hi)).sum()*1e-4; out.append((L[q].sum()/A,np.average(rad[q],weights=L[q])))
        print(f.split("/")[-1][:-4],"bed",k,"mm/mm2 "+" ".join("%5.1f"%v[0] for v in out)," lumen radius um "+" ".join("%4.2f"%v[1] for v in out))

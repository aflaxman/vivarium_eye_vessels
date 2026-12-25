"""Thin capillaries across the largest meshes of the deep bed of kept networks, and pictures of them: python fill_try.py VARIANTS.json OUT EYES NETS_PREFIX PROCESSES   (VARIANTS: name -> {"to": um, no empty circle of the deep bed is left larger; "lumen": of a filler in lumens of a capillary; "sd": of its logarithm; "beds": the beds that count as filling; "bend": um, how far a filler bows; "drop": share of the lines of the bed that go first, thinnest first})"""
import os, sys, json, pickle, time, zlib
os.environ["LOOK2_SRC"]=os.environ.get("LOOK2_SRC","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); L="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0]=[L,os.environ["LOOK2_SRC"],"/dev/shm/look2"]
from whole_camera import camera_of, pictures
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
V,O,EYES,N,W=json.load(open(sys.argv[1])),Path(sys.argv[2]),sys.argv[3].split(","),sys.argv[4],int(sys.argv[5]); P=2.5
def drawn(m,x0,y0,x1,y1):
    n=m.shape[0]; L=np.hypot(x1-x0,y1-y0)
    if not len(L): return m
    for t in np.linspace(0,1,int(np.ceil(L.max()/.5))+1): i=np.round(x0+t*(x1-x0)).astype(int); j=np.round(y0+t*(y1-y0)).astype(int); k=(i>=0)&(j>=0)&(i<n)&(j<n); m[j[k],i[k]]=True
    return m
def filled(net,to=30.,lumen=.6,sd=.25,beds=(3,),bend=8.,edge=None,seed=1):
    nd_,sg,meta,grid=net; cx,cy=meta["field"]["centre"]; h=1600.; n=int(2*h/P); g=np.random.default_rng(seed); X,Y=(nd_.x.to_numpy()-cx)*1e3+h,(nd_.y.to_numpy()-cy)*1e3+h
    s=sg[sg.bed.isin(list(beds))]; m=drawn(np.zeros((n,n),bool),X[s.a.to_numpy()]/P,Y[s.a.to_numpy()]/P,X[s.b.to_numpy()]/P,Y[s.b.to_numpy()]/P); d3=sg[sg.bed==3]; own=np.unique(np.r_[d3.a.to_numpy(),d3.b.to_numpy()]); D=nd_.depth.to_numpy(); cap=float(d3.radius[d3.role==7].median())
    # the inside of the rim is no mesh: the hole that holds the fovea
    r=nd.distance_transform_edt(~m)*P; lab,_=nd.label(r>55); a,b=int((h-cy*1e3)/P),int((h-cx*1e3)/P); inside=nd.binary_dilation(lab==lab[a,b],iterations=int(60/P)) if lab[a,b] else np.zeros_like(m)
    tree=cKDTree(np.c_[X[own],Y[own]]); nx,ny,nz,sa,sb,sr=[],[],[],[],[],[]; base=len(nd_); made=0
    for turn in range(12):
        r=nd.distance_transform_edt(~m)*P; pk=(r==nd.maximum_filter(r,5))&(r>to)&~inside; j,i=np.nonzero(pk); o=np.argsort(-r[j,i],kind="stable"); j,i=j[o],i[o]; keep=[]
        T=cKDTree(np.c_[i,j]*P) if len(i) else None; gone=np.zeros(len(i),bool)
        for q in range(len(i)):
            if gone[q]: continue
            keep.append(q); gone[T.query_ball_point([i[q]*P,j[q]*P],2.2*r[j[q],i[q]])]=True
        if not keep: break
        for q in keep:
            c=np.array([i[q]*P,j[q]*P]); k=tree.query_ball_point(c,3.2*r[j[q],i[q]]+10); 
            if len(k)<2: continue
            k=np.array(k); v=tree.data[k]-c; dist=np.hypot(*v.T); u=v/np.maximum(dist,1e-9)[:,None]; one=int(np.argmin(dist+g.uniform(0,6,len(k)))); opp=(u@u[one])<-.5
            if not opp.any(): opp=(u@u[one])<0
            if not opp.any(): continue
            two=int(np.nonzero(opp)[0][np.argmin(dist[opp]+g.uniform(0,6,int(opp.sum())))]); p,z=tree.data[k[one]],tree.data[k[two]]; mid=c+g.normal(0,bend/2,2); t=np.linspace(0,1,max(4,int(np.hypot(*(z-p))/12)))[:,None]; w=(1-t)**2*p+2*t*(1-t)*(2*mid-.5*(p+z))+t**2*z; w[1:-1]+=nd.gaussian_filter1d(g.normal(0,1,(len(w),2)),1.0,axis=0)[1:-1]*bend*.6; A,B=own[k[one]],own[k[two]]; za,zb=D[A],D[B]; f=float(np.exp(g.normal(0,sd)))
            first=base+len(nx); nx+=list(w[1:-1,0]); ny+=list(w[1:-1,1]); nz+=list(za+(zb-za)*t[1:-1,0]); ids=[A]+list(range(first,base+len(nx)))+[B]; sa+=ids[:-1]; sb+=ids[1:]; sr+=[cap*lumen*f]*(len(ids)-1); drawn(m,w[:-1,0]/P,w[:-1,1]/P,w[1:,0]/P,w[1:,1]/P); made+=1
    new=pd.DataFrame({c:np.zeros(len(nx),nd_[c].dtype) if nd_[c].dtype.kind!="f" else np.full(len(nx),np.nan,nd_[c].dtype) for c in nd_.columns}); new["x"]=(np.array(nx)-h)*1e-3+cx; new["y"]=(np.array(ny)-h)*1e-3+cy; new["depth"]=np.array(nz); new["tree_node"]=-1
    add=pd.DataFrame({c:np.repeat(d3[c].to_numpy()[d3.role.to_numpy()==7][:1],len(sa)) for c in sg.columns}); add["a"],add["b"],add["radius"]=np.array(sa),np.array(sb),np.array(sr)
    add["strand"]=np.uint64(np.arange(len(sa))+7) if sg.strand.dtype.kind=="u" else (np.arange(len(sa))+7)
    out=(pd.concat([nd_,new.astype(nd_.dtypes.to_dict())],ignore_index=True),pd.concat([sg,add.astype(sg.dtypes.to_dict())],ignore_index=True),meta,grid); L=np.hypot(out[0].x.to_numpy()[add.a]-out[0].x.to_numpy()[add.b],out[0].y.to_numpy()[add.a]-out[0].y.to_numpy()[add.b]).sum()/(2*h*1e-3)**2
    return out,made,L
def relaxed(net,rounds=40,reach=55.,step=1.2,ease=.15,far=25.,crowns=0.,power=2.,together=12,seed=0):
    """The lines of the deep bed spread evenly: every node of a line moves square to its line away from the nearer of its neighbours, as those within ``reach`` (um) push it, by at most ``step`` a round, and no farther than ``far`` from where it was laid; a line is eased a little in every round. Nodes of crowns move by the share ``crowns`` of that; ends on other vessels stay."""
    nd_,sg,meta,grid=net; nd_=nd_.copy(); cx,cy=meta["field"]["centre"]; X=np.c_[(nd_.x.to_numpy()-cx)*1e3,(nd_.y.to_numpy()-cy)*1e3]; bed=sg.bed.to_numpy(); role=sg.role.to_numpy(); A,B=sg.a.to_numpy(),sg.b.to_numpy(); d3=bed==3; own=np.unique(np.r_[A[d3],B[d3]]); num=np.full(len(nd_),-1); num[own]=np.arange(len(own)); a,b=num[A[d3]],num[B[d3]]; P0=X[own].copy(); Q=P0.copy(); n=len(own); crown=np.zeros(n,bool); k=role[d3]==3; crown[a[k]]=crown[b[k]]=True; other=np.zeros(len(nd_),bool); other[A[~d3]]=other[B[~d3]]=True; held=other[own]; share=np.where(held,0.,np.where(crown,crowns,1.)); deg=np.bincount(np.r_[a,b],minlength=n)
    for turn in range(rounds):
        t=np.zeros((n,2)); v=Q[b]-Q[a]; L=np.maximum(np.hypot(*v.T),1e-9)[:,None]; c2,s2=(v[:,:1]**2-v[:,1:]**2)/L**2,2*v[:,:1]*v[:,1:]/L**2; C2,S2=np.zeros(n),np.zeros(n)
        for e in (a,b): np.add.at(C2,e,(c2*L)[:,0]); np.add.at(S2,e,(s2*L)[:,0])
        th=.5*np.arctan2(S2,C2); N=np.c_[-np.sin(th),np.cos(th)]; T=np.c_[np.cos(th),np.sin(th)]
        ij=cKDTree(Q).query_pairs(reach,output_type="ndarray"); i,j=ij.T; w=Q[i]-Q[j]; d=np.maximum(np.hypot(*w.T),1e-6); f=(1-d/reach)**power; ok=(d>4); 
        # a neighbour counts by how square to the line it lies
        F=np.zeros(n); W=np.zeros(n)
        for p_,q_,sg_ in ((i,j,1.),(j,i,-1.)):
            across=sg_*(w*N[p_]).sum(1)/d; z=f*across*np.abs(across)*ok; F+=np.bincount(p_,z,n); W+=np.bincount(p_,f*np.abs(across)**2*ok,n)
        move=np.clip(F/np.maximum(W,1e-3),-1,1)[:,None]*N*step*share[:,None]
        for _t in range(together): g_=np.zeros((n,2)); np.add.at(g_,a,move[b]); np.add.at(g_,b,move[a]); move=(.5*move+.5*g_/np.maximum(deg,1)[:,None])*(share[:,None]>0)
        Q=Q+move
        mean=np.zeros((n,2)); np.add.at(mean,a,Q[b]); np.add.at(mean,b,Q[a]); mean/=np.maximum(deg,1)[:,None]; e=(deg==2)&~held&~crown; Q[e]+=ease*(mean[e]-Q[e])
        off=Q-P0; far_=np.hypot(*off.T); m=far_>far; Q[m]=P0[m]+off[m]*(far/far_[m])[:,None]
    x,y=nd_.x.to_numpy().copy(),nd_.y.to_numpy().copy(); x[own]=Q[:,0]*1e-3+cx; y[own]=Q[:,1]*1e-3+cy; nd_["x"],nd_["y"]=x,y; return nd_,sg,meta,grid
def filled_along(net,to=25.,lumen=.7,sd=.2,longest=130.,smooth=30.,near=9.,seed=1,**_):
    """Fine strands that run with their neighbours: from the middle of every empty circle of the deep bed larger than ``to`` (um) both ways along the direction that the vessels about it have, until another vessel is near, but no farther than ``longest``; each end goes on to the nearest node ahead."""
    nd_,sg,meta,grid=net; cx,cy=meta["field"]["centre"]; h=1600.; n=int(2*h/P); g=np.random.default_rng(seed); X,Y=(nd_.x.to_numpy()-cx)*1e3+h,(nd_.y.to_numpy()-cy)*1e3+h; D=nd_.depth.to_numpy(); d3=sg[(sg.bed==3)]; A3,B3=d3.a.to_numpy(),d3.b.to_numpy(); m=drawn(np.zeros((n,n),bool),X[A3]/P,Y[A3]/P,X[B3]/P,Y[B3]/P); own=np.unique(np.r_[A3,B3]); cap=float(d3.radius[d3.role==7].median())
    q=5.; k=int(2*h/q); mx,my=.5*(X[A3]+X[B3]),.5*(Y[A3]+Y[B3]); L=np.hypot(X[A3]-X[B3],Y[A3]-Y[B3]); th=np.arctan2(Y[B3]-Y[A3],X[B3]-X[A3]); ok=(mx>0)&(my>0)&(mx<2*h)&(my<2*h); I,J=(my[ok]/q).astype(int),(mx[ok]/q).astype(int); c2,s2=np.zeros((k,k)),np.zeros((k,k)); np.add.at(c2,(I,J),L[ok]*np.cos(2*th[ok])); np.add.at(s2,(I,J),L[ok]*np.sin(2*th[ok])); c2,s2=nd.gaussian_filter(c2,smooth/q),nd.gaussian_filter(s2,smooth/q); way=.5*np.arctan2(s2,c2)
    r=nd.distance_transform_edt(~m)*P; lab,_n=nd.label(r>55); a,b=int((h-cy*1e3)/P),int((h-cx*1e3)/P); inside=nd.binary_dilation(lab==lab[a,b],iterations=int(60/P)) if lab[a,b] else np.zeros_like(m)
    nodes=[np.c_[X[own],Y[own]]]; ids=[own]; nx,ny,nz,sa,sb,sr=[],[],[],[],[],[]; base=len(nd_); made=0; closed=np.zeros_like(m)
    at=lambda f,x,y,e: f[min(max(int(y/e),0),f.shape[0]-1),min(max(int(x/e),0),f.shape[1]-1)]
    for turn in range(14):
        r=nd.distance_transform_edt(~m)*P; pk=(r==nd.maximum_filter(r,5))&(r>to)&~inside&~closed; j,i=np.nonzero(pk); o=np.argsort(-r[j,i],kind="stable"); j,i=j[o],i[o]
        if not len(i): break
        T=cKDTree(np.c_[i,j]*P); gone=np.zeros(len(i),bool); keep=[]
        for z in range(len(i)):
            if gone[z]: continue
            keep.append(z); gone[T.query_ball_point([i[z]*P,j[z]*P],longest*1.2+2.2*r[j[z],i[z]])]=True
        tree=cKDTree(np.vstack(nodes)); idn=np.concatenate(ids)
        for z in keep:
            c=np.array([i[z]*P,j[z]*P]); arms=[]; phi=at(way,*c,q)
            for sign in (1,-1):
                p,u,path,ln=c.copy(),sign*np.array([np.cos(phi),np.sin(phi)]),[],0.
                while ln<longest:
                    f=at(way,*p,q); v=np.array([np.cos(f),np.sin(f)]); v=v if v@u>=0 else -v; u=.7*u+.3*v; u/=np.hypot(*u); p=p+8*u; ln+=8
                    if not (20<p[0]<2*h-20 and 20<p[1]<2*h-20): break
                    if at(r,*p,P)<near: break
                    path.append(p.copy())
                last=path[-1] if path else c; w=np.array(tree.query_ball_point(last,60.)); 
                if not len(w): arms.append(None); continue
                v=tree.data[w]-last; ds=np.hypot(*v.T); cost=ds*(1+1.2*(1-(v@u)/np.maximum(ds,1e-9))); arms.append((path,int(w[np.argmin(cost)])))
            if arms[0] is None or arms[1] is None or arms[0][1]==arms[1][1]: closed[j[z],i[z]]=True; continue
            pts=np.array(arms[1][0][::-1]+[c]+arms[0][0]); A,B=idn[arms[1][1]],idn[arms[0][1]]; pa,pb=tree.data[arms[1][1]],tree.data[arms[0][1]]; za=D[A] if A<base else nz[A-base]; zb=D[B] if B<base else nz[B-base]; t=np.linspace(0,1,len(pts)+2)[1:-1]; first=base+len(nx); nx+=list(pts[:,0]); ny+=list(pts[:,1]); nz+=list(za+(zb-za)*t); chain=[A]+list(range(first,first+len(pts)))+[B]; sa+=chain[:-1]; sb+=chain[1:]; f=float(np.exp(g.normal(0,sd))); sr+=[cap*lumen*f]*(len(chain)-1); al=np.vstack([pa,pts,pb]); drawn(m,al[:-1,0]/P,al[:-1,1]/P,al[1:,0]/P,al[1:,1]/P); nodes.append(pts); ids.append(np.arange(first,first+len(pts))); made+=1
    new=pd.DataFrame({c:np.zeros(len(nx),nd_[c].dtype) if nd_[c].dtype.kind!="f" else np.full(len(nx),np.nan,nd_[c].dtype) for c in nd_.columns}); new["x"]=(np.array(nx)-h)*1e-3+cx; new["y"]=(np.array(ny)-h)*1e-3+cy; new["depth"]=np.array(nz); new["tree_node"]=-1
    add=pd.DataFrame({c:np.repeat(d3[c].to_numpy()[d3.role.to_numpy()==7][:1],len(sa)) for c in sg.columns}); add["a"],add["b"],add["radius"]=np.array(sa),np.array(sb),np.array(sr); add["strand"]=np.uint64(np.arange(len(sa))+7) if sg.strand.dtype.kind=="u" else (np.arange(len(sa))+7)
    out=(pd.concat([nd_,new.astype(nd_.dtypes.to_dict())],ignore_index=True),pd.concat([sg,add.astype(sg.dtypes.to_dict())],ignore_index=True),meta,grid); L=np.hypot(out[0].x.to_numpy()[add.a]-out[0].x.to_numpy()[add.b],out[0].y.to_numpy()[add.a]-out[0].y.to_numpy()[add.b]).sum()/(2*h*1e-3)**2
    return out,made,L
def shaped(net,seed,arms=1.,feeders=1.,risers=1.,middle=1.,deep=1.,clot=0.,clot_um=45.,bend=0.,bend_um=70.,beads=0.,beads_um=50.,lines_bend=0.,lines_beads=0.):
    """Crowns with other lumens, bends and beads, and lines with bends and beads: bend, the spread (um) of a displacement whose wavelength is about bend_um; beads, the spread of the logarithm of the lumens over about beads_um."""
    nd_,sg,meta,grid=net; nd_=nd_.copy(); sg=sg.copy(); cx,cy=meta["field"]["centre"]; h=1700.; q=5.; n=int(2*h/q); g=np.random.default_rng([seed,5]); X,Y=(nd_.x.to_numpy()-cx)*1e3+h,(nd_.y.to_numpy()-cy)*1e3+h
    def noise(wave): f=nd.gaussian_filter(g.normal(size=(n,n)),wave/4.4/q,mode="wrap"); return f/f.std()
    at=lambda f,x,y: nd.map_coordinates(f,[y/q,x/q],order=1,mode="nearest"); of=sg.bed.to_numpy()==3; crown=of&(sg.role.to_numpy()==3); line=of&~crown; ic,il=np.zeros(len(nd_),bool),np.zeros(len(nd_),bool); ic[sg.a.to_numpy()[crown]]=ic[sg.b.to_numpy()[crown]]=True; il[sg.a.to_numpy()[line]]=il[sg.b.to_numpy()[line]]=True
    mx,my=.5*(X[sg.a]+X[sg.b]),.5*(Y[sg.a]+Y[sg.b]); r=sg.radius.to_numpy().copy(); r[crown]*=arms; role=sg.role.to_numpy(); r[role==4]*=feeders; r[role==5]*=risers; r[sg.bed.to_numpy()==2]*=middle; r[line]*=deep
    if clot:
        k5=np.flatnonzero(role==5); ends=np.unique(np.r_[sg.a.to_numpy()[k5],sg.b.to_numpy()[k5]]); feet=ends[ic[ends]]; far=cKDTree(np.c_[X[feet],Y[feet]]).query(np.c_[mx,my])[0]; r=np.where(of|(role==5),r*(1-clot*np.exp(-(far/clot_um)**2)),r)
    if beads or lines_beads: f=noise(beads_um); v=at(f,mx,my); r[crown]*=np.exp(beads*v[crown]); r[line]*=np.exp(lines_beads*v[line])
    sg["radius"]=r
    if bend or lines_bend: dx,dy=at(noise(bend_um),X,Y),at(noise(bend_um),X,Y); m=np.where(ic,bend,np.where(il,lines_bend,0.)); nd_["x"]=nd_.x+1e-3*m*dx; nd_["y"]=nd_.y+1e-3*m*dy
    return nd_,sg,meta,grid
def eye(e):
    from numbers14 import as_print
    net=pickle.load(open(f"{N}{e}.pkl","rb")); out=[]
    for v,s in V.items():
        if (O/f"{v}_{e}_deep.png").exists(): continue
        s=dict(s); cam=s.pop("cam",{}); thin=s.pop("lumen_all",None); by=s.pop("spread",None); t=time.time(); shape=s.pop("shape",None); even=s.pop("even",None); start=relaxed(net,**even) if even is not None else net; base=shaped(start,zlib.crc32(f"{e}".encode()),**shape) if shape else start; fill=filled_along if s.pop("along",False) else filled; q,made,L=fill(base,seed=zlib.crc32(f"{e}".encode()),**s) if s else (base,0,0.)
        if thin: q[1].loc[(q[1].bed==3)&(q[1].role==7),"radius"]*=thin
        if by is not None: k=(q[1].bed==3)&(q[1].role==7); r=q[1].radius[k].to_numpy(); md=np.median(net[1].radius[(net[1].bed==3)&(net[1].role==7)]); q[1].loc[k,"radius"]=np.where(np.arange(len(q[1]))[k.to_numpy()]<len(net[1]),md*(r/md)**by,r)
        p=pictures(q,camera_of(cam),7000+int(e),slabs=("superficial","deep")); Image.fromarray(as_print(p["deep"])).save(O/f"{v}_{e}_deep.png"); Image.fromarray(p["deep"]).save(O/f"{v}_{e}_deep.export.png"); Image.fromarray(as_print(p["superficial"])).save(O/f"{v}_{e}_superficial.png") if os.environ.get("UPPER") else None; out.append(f"{e} {v}: {made} fillers, {L:.2f} mm a mm2, {time.time()-t:.0f} s")
        if os.environ.get("KEEP"): pickle.dump(q,open(O/f"{v}_{e}.pkl","wb"))
    return out
if __name__=="__main__":
    O.mkdir(exist_ok=True,parents=True); t=time.time()
    with ProcessPoolExecutor(W) as pool: [print("\n".join(q),flush=True) for q in pool.map(eye,EYES) if q]
    print(round(time.time()-t),"s")

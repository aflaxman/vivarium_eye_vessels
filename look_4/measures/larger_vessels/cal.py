"""Calibration of the camera and of the lumens of vessels on kept networks against the texture of four published pairs of pictures (a guide between tests by readers, no measure of likeness). Library: evaluate(settings, base, eyes) gives the features of both layers; everything is kept by its settings."""
import os,sys,json,hashlib,pickle,zlib
os.environ.setdefault("LOOK2_SRC","/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src"); os.environ.setdefault("OMP_NUM_THREADS","1")
S="/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look"; sys.path[:0]=["/dev/shm/look2",S+"/look2p",S+"/tiles",os.environ["LOOK2_SRC"]]
import numpy as np
from concurrent.futures import ProcessPoolExecutor
KEPT="/dev/shm/look2/cal_kept"; os.makedirs(KEPT,exist_ok=True)
BASES={"Ob":"lay1/Ob_","Na":"lay1/Na_","Cg":"lay1/Cg7_","P4":"p2/P4_","P3":"p1/P3_","M1":"h7/M1_","M2":"h7/M2_","A1":"k2/A1_","A2":"k2/A2_","A3":"k2/A3_","C3":"h9/C3_","C1":"h9/C1_","pk":"pk2/pk_","E1":"k1/E1_"}
SHAPE=("arms","feeders","risers","middle","deep","clot","clot_um","bend","bend_um","beads","beads_um","lines_bend","lines_beads")
UPPER={"sacconi":S+"/look10_reader_kit/real/real_1.png","singer":S+"/look10_reader_kit/real/real_2.png","terheyden":S+"/controls_19/terheyden.png","zheng":S+"/controls_19/zheng.png"}
DEEP={q:S+f"/controls_deep/{q}.png" for q in UPPER}
_nets={}
def _net(base,eye,fill):
    from shape_lib import filled
    k=(base,eye,json.dumps(fill,sort_keys=True))
    if k not in _nets:
        if len(_nets)>5: _nets.pop(next(iter(_nets)))
        f=f"{KEPT}/net_{base.replace(chr(47),chr(43))}_{eye}_{hashlib.sha1(k[2].encode()).hexdigest()[:10]}.pkl"
        if fill and os.path.exists(f): _nets[k]=pickle.load(open(f,"rb"))
        else:
            n=pickle.load(open("/dev/shm/look2/"+BASES[base]+f"{eye}.pkl","rb"))
            if fill: n0=len(n[1]); n,_,_=filled(n,seed=zlib.crc32(f"{eye}".encode()),**fill); n[2]["first_filler"]=n0; pickle.dump(n,open(f+f".{os.getpid()}","wb")); os.replace(f+f".{os.getpid()}",f)
            _nets[k]=n
    return _nets[k]
def picture(settings,base,eye,only_deep=False):
    """Both pictures as prints. settings: 'shape.X' numbers of the shaping, 'fill' its fillers, 'fillers' the factor of their lumens, 'spread' a power on the lumens of the deep lines over their median, 'cap' the most a crown's arm is in medians of the deep lines; all others places of the preset."""
    from shape_lib import shaped; from whole_camera import camera_of, pictures; from numbers14 import as_print
    s=dict(settings); fill=s.pop("fill",None) or {}; net=_net(base,eye,fill); sg=net[1].copy(); first=net[2].get("first_filler",len(sg)); r=sg.radius.to_numpy().copy(); bed,role=sg.bed.to_numpy(),sg.role.to_numpy(); line=(bed==3)&(role!=3)&(np.arange(len(sg))<first); md=np.median(r[line&(role==7)]); by=s.pop("spread",1.); r[line]=md*(r[line]/md)**by; r[np.arange(len(sg))>=first]*=s.pop("fillers",1.); cap=s.pop("cap",None)
    shape={k[6:]:s.pop(k) for k in list(s) if k.startswith("shape.")}; sg["radius"]=r; q=shaped((net[0],sg,net[2],net[3]),zlib.crc32(f"{eye}".encode()),**shape)
    if cap: g=q[1]; x=g.radius.to_numpy().copy(); k=(g.bed.to_numpy()==3)&(g.role.to_numpy()==3); x[k]=np.minimum(x[k],cap*md); g["radius"]=x
    if only_deep: return as_print(pictures(q,camera_of(s),7000+int(eye),slabs=("deep",))["deep"])
    p=pictures(q,camera_of(s),7000+int(eye),slabs=("superficial","deep")); return as_print(p["superficial"]),as_print(p["deep"])
def features(sup,deep):
    from tex_now import feats
    a=feats(np.asarray(deep,float)); a={"deep "+k:v for k,v in a.items()}; b=feats_upper(np.asarray(sup,float)); a.update({"upper "+k:v for k,v in b.items()}); 
    from scipy import ndimage as nd; from grain_mid import middle
    yy,xx=np.mgrid[:300,:300]
    for name,d in (("deep",deep),("upper",sup)):
        d=np.asarray(d,float); m,um=middle(d/255.); f=(nd.distance_transform_edt(~m)*um>300)&~((yy<45)&(xx<45))
        if name=="upper": f&=~wide_about(d)
        w=d[f]; mean=w.mean()/255; a[f"{name} mean grey"]=float(np.log(mean))
        for q in (25,50,75,90,95,99): a[f"{name} grey {q}"]=float(np.percentile(w,q)/w.mean())
        a[f"{name} black"]=float((w<8).mean())
    return a
def wide_about(d):
    from scipy import ndimage as nd
    s=nd.gaussian_filter(d,1.6); wide=nd.binary_opening(s>.62*np.percentile(d,99.5),iterations=1); lab,k=nd.label(wide); big=np.isin(lab,1+np.flatnonzero(nd.sum_labels(wide,lab,range(1,k+1))>60)) if k else wide; return nd.distance_transform_edt(~big)<=9
def feats_upper(d):
    import tex_now as t; from haze_get import get; from greys2 import at_the_tissue
    old_ref,old_middle=t.REF,t.middle; ref=np.clip(np.rint(get(UPPER["terheyden"])),0,255).astype(np.uint8); w=wide_about(d)
    # the wide vessels are left out by way of the mask of the corner
    old=t.CORNER; t.CORNER=old|w; t.REF=ref
    try: return t.feats(d)
    finally: t.CORNER,t.REF=old,old_ref
def deep_features(settings,base,eye):
    """The features of the deep picture alone."""
    from tex_now import feats; from scipy import ndimage as nd; from grain_mid import middle
    d=picture(settings,base,eye,only_deep=True); a={"deep "+k:v for k,v in feats(np.asarray(d,float)).items()}; yy,xx=np.mgrid[:300,:300]; d=np.asarray(d,float); m,um=middle(d/255.); f=(nd.distance_transform_edt(~m)*um>300)&~((yy<45)&(xx<45)); w=d[f]; a["deep mean grey"]=float(np.log(w.mean()/255))
    for q in (25,50,75,90,95,99): a[f"deep grey {q}"]=float(np.percentile(w,q)/w.mean())
    a["deep black"]=float((w<8).mean()); return a
def _deep_job(a):
    settings,base,eye=a; k=hashlib.sha1(json.dumps(["deep",settings,base,str(eye)],sort_keys=True).encode()).hexdigest()[:20]; f=f"{KEPT}/{k}.json"
    if os.path.exists(f): return json.load(open(f))
    v=deep_features(settings,base,eye); json.dump(v,open(f+f".{os.getpid()}","w")); os.replace(f+f".{os.getpid()}",f); return v
def _job(a):
    settings,base,eye=a; k=hashlib.sha1(json.dumps([settings,base,str(eye)],sort_keys=True).encode()).hexdigest()[:20]; f=f"{KEPT}/{k}.json"
    if os.path.exists(f): return json.load(open(f))
    v=features(*picture(settings,base,eye)); json.dump(v,open(f+f".{os.getpid()}","w")); os.replace(f+f".{os.getpid()}",f); return v
def _print_job(a):
    from haze_get import get
    sup,deep=a; k=hashlib.sha1((sup+deep).encode()).hexdigest()[:20]; f=f"{KEPT}/print_{k}.json"
    if os.path.exists(f): return json.load(open(f))
    v=features(get(sup),get(deep)); json.dump(v,open(f,"w")); return v
class Target:
    def __init__(self,pool):
        r=list(pool.map(_print_job,[(UPPER[q],DEEP[q]) for q in UPPER])); p=list(pool.map(_print_job,[(f"/dev/shm/look2/pk2/pk_{e}.png",f"/dev/shm/look2/pk2/pk_{e}_deep.png") for e in (127,168,169,170,171,172,173,174,175,176)])); self.names=list(r[0]); R=self.x(r); P=self.x(p); self.R=R; self.mean=R.mean(0); self.s=np.maximum(np.sqrt((R.var(0,ddof=1)*3+P.var(0,ddof=1)*9)/12),1e-6); self.deep=np.array([n.startswith("deep") for n in self.names])
    def z_deep(self,v): N=[n for n in self.names if n.startswith("deep")]; k=self.deep; return (np.array([[q[n] for n in N] for q in v]).mean(0)-self.mean[k])/self.s[k]
    def x(self,v): return np.array([[q[n] for n in self.names] for q in v])
    def z(self,v): return (self.x(v).mean(0)-self.mean)/self.s
def rms(z,clip=4.): return float(np.sqrt((np.clip(z,-clip,clip)**2).mean()))

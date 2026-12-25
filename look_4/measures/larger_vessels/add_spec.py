from pathlib import Path
F=Path("/dev/shm/look2/cam_fit2.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''import grain_deep, ghost_mid, stars_now''','''import grain_deep, ghost_mid, stars_now, psd''')
put('''*(f"star {a}" for a in (20,50,80,120))]; W=np.r_[W3,2.,2.,[.7]*6,[.7]*6,[1.]*4]''','''*(f"star {a}" for a in (20,50,80,120)),*(f"{w} {h} {a}" for w in ("field","middle") for h in ("rows","cols") for a in psd.P[:8])]; W=np.r_[W3,2.,2.,[.7]*6,[.7]*6,[1.]*4,[.6]*32]''')
put('''def stats(s,d): return np.r_[stats3(s,d),middle_of(s,d)]''','''def stats(s,d): z=psd.row(d); return np.r_[stats3(s,d),middle_of(s,d),*(100*z[i,j,:8] for i in (0,1) for j in (1,2))]''')
put('''def scale(P): m=P.mean(0); return m,np.maximum(P.std(0,ddof=1),.04*np.abs(m)+.01)''','''def scale(P): m=P.mean(0); return m,np.maximum(P.std(0,ddof=1),.05*np.abs(m)+.01)''')
F.write_text(s)
F=Path("/dev/shm/look2/cam_search.py"); s=F.read_text()
put('''b0=(.5,1.),b1=(9.,24.))''','''b0=(.5,1.),b1=(9.,24.),c0=(.3,1.),c1=(.2,.9),s0=(.3,.65),s1=(.45,.85))''')
put('''background=(p["b0"],p["b1"]))''','''background=(p["b0"],p["b1"]),corr=(p["c0"],p["c1"]),smooth=(p["s0"],p["s1"]))''')
F.write_text(s)

from pathlib import Path
F=Path("/dev/shm/look2/cam_lab2.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''corr=None,smooth=None):''','''corr=None,smooth=None,mix="max",more=(0.,0.,.7,.2),deep_smooth=None):''')
put('''    own=F*(1-loss''','''    if deep_smooth is not None: F=nd.gaussian_filter(k["raw flow"].astype(float),deep_smooth,mode="nearest")
    own=F*(1-loss''')
put('''pic=np.maximum.reduce([k["gain"]*own*(own>residue*T),residue*T,N])+grey''','''pic=np.maximum.reduce([k["gain"]*own*(own>residue*T),residue*T,N]) if mix=="max" else k["gain"]*own+N if mix=="sum" else np.sqrt((k["gain"]*own)**2+N**2)
    if more[0] or more[1]: z=nd.gaussian_filter(np.random.default_rng(int(1e6*float(k["white1"][0,0]))%2**32).standard_normal(F.shape),(more[3],more[2]),mode="wrap"); z/=z.std(); pic=np.maximum(pic*(1+more[1]*z)+more[0]*z,0.)
    pic=pic+grey''')
F.write_text(s)

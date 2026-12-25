from pathlib import Path
F=Path("/dev/shm/look2/cam_lab2.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''    own=F*(1-loss''','''    if more[1]: z=nd.gaussian_filter(np.random.default_rng(int(1e6*float(k["white1"][0,0]))%2**32).standard_normal(F.shape),(more[3],more[2]),mode="wrap"); z/=z.std(); F=F*np.maximum(1+more[1]*z,0.)
    own=F*(1-loss''')
put('''    if more[0] or more[1]: z=''','''    if more[0]: z=''')
put('''pic=np.maximum(pic*(1+more[1]*z)+more[0]*z,0.)''','''pic=np.maximum(pic+more[0]*z,0.)''')
F.write_text(s)

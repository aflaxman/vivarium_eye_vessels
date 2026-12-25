from pathlib import Path
F=Path("/dev/shm/look2/cam_lab2.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''more=(0.,0.,.7,.2),deep_smooth=None):''','''more=(0.,0.,.7,.2),deep_smooth=None,sub=None):''')
put('''    if more[0] or more[1]: z=''','''    if sub is not None:   # the removal subtracts: (tail at 35 um, its rise with the calibre, share of the upper picture that is taken away)
        A2=k["tail"].astype(float) if smooth is None else nd.gaussian_filter(k["raw tail"].astype(float),smooth,mode="nearest"); A2=A2/k["tail_weight"]
        pic=np.maximum(k["gain"]*F+sub[0]*weight(cal,sub[1])*A2-sub[2]*A,N); grey=0.
    if more[0] or more[1]: z=''')
put('''for n in ("flow","above"): got["raw "+n]''','''got["tail_weight"]=cam.tail_weight
    for n in ("flow","above","tail"): got["raw "+n]''')
F.write_text(s)

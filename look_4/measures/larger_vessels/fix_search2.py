from pathlib import Path
F=Path("/dev/shm/look2/cam_search.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''s0=(.3,.65),s1=(.45,.85))''','''s0=(.3,.65),s1=(.45,.85),m1=(.02,.5),g0=(.2,1.2),g1=(.05,.7))''')
put('''smooth=(p["s0"],p["s1"]))''','''smooth=(p["s0"],p["s1"]) if p["s0"] else None,more=(0.,p["m1"],p["g0"],p["g1"]))''')
put('''q[k]+size*.006*r.normal()''','''q[k]+size*.004*r.normal()''')
F.write_text(s)

from pathlib import Path
F=Path("/dev/shm/look2/cam_search.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''p=json.load(open(start))[name]; P=''','''p=json.load(open(start))[name]; fixed=p.pop("fixed",[]); P=''')
put('''keys=list(BOX)''','''keys=[k for k in BOX if k not in fixed]''')
F.write_text(s)

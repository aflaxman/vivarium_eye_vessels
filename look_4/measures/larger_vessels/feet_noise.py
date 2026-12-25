from pathlib import Path
F=Path("/dev/shm/look2/cam_lab2.py"); s=F.read_text()
def put(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
put('''deep_smooth=None,sub=None):''','''deep_smooth=None,sub=None,feet_noise=(0.,90.),feet_flat=1.5):''')
put('''N=np.maximum(k["zone0"],noise[1]+noise[0]*(1+noise[2]*k["held"])*q1); N=np.maximum(N,0.)''','''near=1.+feet_noise[0]*np.minimum(feet_map(k,feet_noise[1]),feet_flat) if feet_noise[0] else 1.; N=np.maximum(k["zone0"],(noise[1]+noise[0]*(1+noise[2]*k["held"])*q1)*near); N=np.maximum(N,0.)''')
F.write_text(s)

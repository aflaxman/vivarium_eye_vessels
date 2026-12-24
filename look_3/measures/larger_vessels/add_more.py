import json,sys; sys.path.insert(0,'/dev/shm/look2')
from pathlib import Path
from deep_more import more
from cs_fit2 import rings
f=Path(sys.argv[1])
for p in sorted(Path(str(f)+"_deep").glob('*.json')):
    r=json.loads(p.read_text())
    if "rim run" in r["numbers"]: continue
    b=f/f"{p.stem}_deep.png"; r["numbers"].update({**more(str(f/f"{p.stem}.png"),str(b)),"rings":rings(b,"deep").tolist()}); r["numbers"].setdefault("length",[0.0]); p.write_text(json.dumps(r))

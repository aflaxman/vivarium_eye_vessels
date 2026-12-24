"""Pictures of the centre of a design for the page: python page_now.py DESIGN.json OUT EYE,EYE [ANSWER.json]  -> OUT/EYE_print.png, EYE_export.png"""
import os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_p")
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from search32 import *
design = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[2]); out.mkdir(exist_ok=True, parents=True); x = {n: plain(q, 0.0) for n, q in design["vary"].items()}
if len(sys.argv) > 4: x.update(json.load(open(sys.argv[4])))
p, c = split15(design, x)
for e in sys.argv[3].split(","):
    state, nodes = any_eye(e); state = {**state, "params": {**state["params"], "fine_axes": (3.0, 3.0)}}; made = upper_net(state, nodes, p); pic = pictured(made, camera(c), 1); Image.fromarray(pic).save(out / f"{e}_export.png"); Image.fromarray(as_print(pic)).save(out / f"{e}_print.png"); print(e, pic.shape, flush=True)

"""Deep pictures of a design at its centre (or an answer) for eyes: python deep_centre.py DESIGN.json EYE,EYE FOLDER [ANSWER.json]  -> FOLDER/EYE_deep.png and .export.png, the net in FOLDER/EYE.pkl"""
import sys
sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from deep_search_q import *
design = json.loads(Path(sys.argv[1]).read_text()); out = Path(sys.argv[3]); out.mkdir(exist_ok=True); x = {n: v[1] for n, v in design["vary"].items()}
if len(sys.argv) > 4: x.update(json.load(open(sys.argv[4])))
p, c = split(x)
for e in sys.argv[2].split(","):
    began = time.time(); net, said = built(e, p, design["above"]) if above(e, design["above"]) else None; pickle.dump(net, open(out / f"{e}.pkl", "wb")); pic = pictures(net, camera_of(c), 300, ("deep",))["deep"]; Image.fromarray(pic).save(out / f"{e}_deep.export.png"); Image.fromarray(as_print(pic)).save(out / f"{e}_deep.png")
    r = net[1].role.to_numpy(); print(e, round(time.time() - began), "s; pieces by role", {int(k): int((r == k).sum()) for k in np.unique(r)}, "deep mm per mm2", round(length_of(net), 1), flush=True)

"""Changes of the deep bed on the same eyes under a camera with the veil: python deep_try2.py DESIGN.json VARIANTS.json EYE,EYE FOLDER CAMERA_X.json WORKER WORKERS [nets]  -> FOLDER/VARIANT_EYE.png, _deep.png and FOLDER_num/VARIANT_EYE.json
"above": {...} numbers of the beds above, "middle_edge": mm; x:top the top of the deep slab, um above ZEISS_IPL
a variant: p:NAME, s:NAME, P:NAME as in deep_try.py; "fade": [least, mm, more, mm]; x:NAME a number of the camera"""
import os, sys
os.environ["LOOK2_SRC"] = "/dev/shm/look2/src_x"; sys.path[:0] = ["/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p", "/dev/shm/look2"]
from deep_search_s import *  # noqa: F401,F403
from vs_runs import shot, all_numbers
from vivarium_eye_vessels.retina import lines
LAST = None
if __name__ == "__main__":
    design, V, eyes, folder, cam, worker, workers = json.loads(Path(sys.argv[1]).read_text()), json.loads(Path(sys.argv[2]).read_text()), sys.argv[3].split(","), Path(sys.argv[4]), json.loads(Path(sys.argv[5]).read_text()), int(sys.argv[6]), int(sys.argv[7]); d = Path(str(folder) + "_num"); folder.mkdir(exist_ok=True); d.mkdir(exist_ok=True)
    for i, e in enumerate(eyes):
        if i % workers != worker: continue
        for v, change in V.items():
            if (d / f"{v}_{e}.json").exists(): continue
            up = json.dumps([e, change.get("above"), change.get("middle_edge", 0.0)]); capillaries.MIDDLE_EDGE = change.get("middle_edge", 0.0)
            if up != LAST: KEPT.clear(); LAST = up
            above(e, {**design["above"], **change.get("above", {})}); began = time.time(); x = {**{n: q[1] for n, q in design["vary"].items()}, **{k: q for k, q in change.items() if k[:2] in ("p:", "s:")}}; lines.FADE = change.get("fade")
            try:
                p, _ = split(x); p.update({k[2:]: tuple(q) if isinstance(q, list) else q for k, q in change.items() if k[:2] == "P:"}); net, said = built(e, p); two = shot(net, {**cam, **{k[2:]: q for k, q in change.items() if k[:2] == "x:"}}, 300 + int(e), ("superficial", "deep")); a, b = folder / f"{v}_{e}.png", folder / f"{v}_{e}_deep.png"
                Image.fromarray(two["superficial"]).save(a); Image.fromarray(two["deep"]).save(b); (d / f"{v}_{e}.json").write_text(json.dumps({**all_numbers(a, b), "length": [length_of(net)]})); print(v, e, round(time.time() - began), "s", round(length_of(net), 1), "mm a mm2", flush=True)
                if "nets" in sys.argv: pickle.dump(net, open(folder / f"{v}_{e}.pkl", "wb"))
            except Exception:  # noqa: BLE001
                print(v, e, traceback.format_exc()[-900:], flush=True)

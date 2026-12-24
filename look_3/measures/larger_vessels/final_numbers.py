"""The numbers of an answer in the package's form: python final_numbers.py DESIGN.json ANSWER.json|centre OUT_PREFIX [DEEP_ANSWER.json]
-> OUT_PREFIX_params.json for set_numbers.py (three digits) and OUT_PREFIX_camera.json for set_anew.py. An answer is {setting: value} as fit33.py and deep_fit15.py write it."""
import json, os, sys
os.environ.setdefault("LOOK2_SRC", "/dev/shm/look2/src_q"); L = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p"; sys.path[:0] = [L, "/dev/shm/look2"]
from search15 import split15
from vivarium_eye_vessels.retina import bed_params, layers
three = lambda v: [three(q) for q in v] if isinstance(v, (list, tuple)) else v if isinstance(v, (str, bool, int)) else float(f"{v:.3g}")
design = json.load(open(sys.argv[1])); x = {n: v[1] for n, v in design["vary"].items()}
if sys.argv[2] != "centre": x.update(json.load(open(sys.argv[2])))
p, c = split15(design, x); c = dict(c); border = c.pop("border", 18.0); camera = {**{k: three(v) for k, v in c.items()}, "slabs.superficial.bottom": ["IPL_INL", -three(border)], "noise.0.bottom": ["IPL_INL", -three(border)]}
if len(sys.argv) > 4:
    def split(x):
        p, c = {}, {}
        for n, v in x.items():
            kind, name = n.split(":", 1); name = "crown_fork_again" if name == "crown_second" else name
            if kind == "c":
                c[name] = ("ZEISS_IPL", -v) if name == "slabs.deep.top" else v
                if name == "slabs.deep.top": c["noise.1.top"] = c[name]
            elif kind == "s": p[name] = tuple(v * q for q in bed_params.PARAMS[name])
            elif name == "crown_arms": p[name] = (max(3.0, float(round(v - 2.5))), float(round(v + 2.5)))
            else: p[name] = v
        return p, c
    dp, dc = split(json.load(open(sys.argv[4]))); p.update(dp); p.setdefault("middle_line_amount", 1.7)
    camera.update({k: [v[0], three(v[1])] if isinstance(v, tuple) else three(v) for k, v in dc.items()})
out = {}
for n, v in p.items():
    v = three(v); old = bed_params.PARAMS[n]
    if (tuple(v) if isinstance(v, list) else v) != old: out[n] = v
json.dump(out, open(sys.argv[3] + "_params.json", "w"), indent=1); json.dump(camera, open(sys.argv[3] + "_camera.json", "w"), indent=1); print(len(out), "parameters differ from the defaults;", len(camera), "places of the camera"); print({k: out[k] for k in list(out)[:6]})

"""What becomes of the lines in a window near the rim, step by step of a build.
   python lost_lines.py EYE SETTINGS x0 x1 y0 y1"""
import json, sys
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/tiles/port")
import chain
import numpy as np
from vivarium_eye_vessels.retina import capillaries as c, lines
eye, s = sys.argv[1], json.load(open(sys.argv[2])); box = [float(v) for v in sys.argv[3:7]]
s = {**s, "line_edge_sides": 1.0}
def mm(x, y, a, b):
    mx, my = 0.5 * (x[a] + x[b]), 0.5 * (y[a] + y[b])
    q = (mx > box[0]) & (mx < box[1]) & (my > box[2]) & (my < box[3])
    return round(float(np.hypot(x[a] - x[b], y[a] - y[b])[q].sum()), 3)
for name in ("_traced", "_without_the_short", "_left_out", "_eased", "_thinned", "_joined"):
    f = getattr(lines, name)
    def wrapped(*a, _f=f, _n=name, **k):
        out = _f(*a, **k)
        l = out if isinstance(out, lines._Lines) else a[0]
        print(_n, mm(l.x, l.y, l.a, l.b), flush=True)
        return out
    setattr(lines, name, wrapped)
steps = []
for f in c._STEPS:
    def g(build, _f=f):
        out = _f(build)
        gr = out.graph
        if len(gr.a):
            print("step", _f.__name__, "graph mm", mm(gr.x, gr.y, gr.a, gr.b), "of the bed", mm(gr.x, gr.y, gr.a[gr.role == 7], gr.b[gr.role == 7]), flush=True)
        return out
    steps.append(g)
c._STEPS = tuple(steps)
made = chain.built(eye, s)
print({k: v for k, v in made[2]["fine_trees"]["field"].get("lines", {}).items()})

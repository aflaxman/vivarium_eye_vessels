import sys, time
sys.path.insert(0, "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/look2p")
from search15 import *
steps = capillaries._STEPS; took = {}
def timed(f):
    def g(b):
        t = time.time(); r = f(b); took[f.__name__] = round(time.time() - t, 1); return r
    g.__name__ = f.__name__; return g
capillaries._STEPS = tuple(timed(s) for s in steps)
design = json.loads(open("design17.json").read()); x = drawn15(design, 0, 0); p, c = split15(design, x); t = time.time(); state, nodes = eye("12"); print("eye", round(time.time() - t, 1))
t = time.time(); made = capillaries.network(state, nodes, (0.0, 0.0), 3.0, {"side_trees": 1, **p}); print("network", round(time.time() - t, 1)); print(took, "in steps", round(sum(took.values()), 1))
t = time.time(); pic = as_print(pictured(made, camera(c), 1)); print("picture", round(time.time() - t, 1)); t = time.time(); numbers14(pic, "tt"); print("numbers", round(time.time() - t, 1)); t = time.time(); about_the_middle(pic); print("cells", round(time.time() - t, 1))

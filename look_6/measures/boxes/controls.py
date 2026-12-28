"""Is a pair of fields a test of the feet outside a box? The two pairs of eye 12 where feet are
few, built once more without what a field is told of these feet (an experiment, not the package):
"nothing" - no foot outside the box is told, "no crowns" - the feet are told, so that the crowns of
the box are those of the eye, and no crown is grown about them for the lines to read."""
import os
import pickle
import sys
import time
import traceback

import fields_of as f
from compare import compare, pieces, told

np, c = f.np, f.capillaries
of_eye, of_plan = f.eye(12), f.plan(12, 1.5)
with np.errstate(all="ignore"):
    c._side_trees_of_the_eye(
        c._plan_of_the_eye(c._begin(*of_eye, (9.53, -0.6), 1.0, None, None, of_plan, False, None))
    )
ALL = {
    "a": ((-8.97, 1.4), (-8.97, 2.3)),
    "b": ((9.53, -0.6), (9.53, 0.3)),
}


def without(what):
    whole = c._with_crowns
    if what == "nothing":
        c.places.feet_of_others = lambda *_: (np.zeros(0, np.int64), np.zeros((0, 2)))
    else:
        c._with_crowns = lambda *given: (*whole(*given)[:2], None)


for word in sys.argv[1:]:
    pair, what = word.split(":")
    paths = []
    for centre in ALL[pair]:
        path = f"{f.OUT}/control_{pair}_{what.replace(' ', '_')}_{centre[0]:g}_{centre[1]:g}.pkl"
        paths.append(path)
        if os.path.exists(path):
            continue
        child = os.fork()
        if child == 0:
            try:
                without(what)
                net = c.network(*of_eye, centre, 1.0, plan=of_plan)
                pickle.dump(net, open(path, "wb"), protocol=5)
            except BaseException:
                print(word, centre, "FAILED", traceback.format_exc(), flush=True)
            os._exit(0)
        os.waitpid(child, 0)
    nets = [pickle.load(open(path, "rb")) for path in paths]
    squares = [(x - 0.9, x + 0.9, y - 0.9, y + 0.9) for x, y in ALL[pair]]
    both = tuple(pick(q[k] for q in squares) for k, pick in enumerate((max, min, max, min)))
    one, two = (pieces(net, both) for net in nets)
    print(f"{ALL[pair]}, told {what}: {told(one, two, compare(one, two))}", flush=True)
    for centre, net in zip(ALL[pair], nets):
        kept = pickle.load(open(f"{f.OUT}/{f.name_of(12, centre, 1.0, 1.5)}.pkl", "rb"))["net"]
        square = (centre[0] - 0.9, centre[0] + 0.9, centre[1] - 0.9, centre[1] + 0.9)
        p, q = (pieces(n, square, edge=-1.0) for n in (net, kept))
        print(f"   {centre} against the package's: {told(p, q, compare(p, q))}", flush=True)
print("ended", time.strftime("%H:%M:%S"), flush=True)

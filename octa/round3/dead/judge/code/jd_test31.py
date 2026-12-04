"""The hand-made graphs of test 31 as the amended text has them (8.3), run through the COPY's own decision
(wire._decide, "remove", bound 1.0), through the prototype's own function with the bound 1.0 (wire._no_blood), and
through the judge's function written from the text, in both readings of a strand with a free end. And one graph more
that tells the two readings apart: a net just under 1.0 mm across that hangs on one node, with a strand with a free
end that reaches 0.3 mm beyond its box.

    python jd_test31.py PROTO_M PROTO_0 OUT.json
"""
import importlib, json, sys
from pathlib import Path
import numpy as np

proto_m, proto_0, out = sys.argv[1:4]
import text_rule

ARTERY, VEIN = 1, 2


def graph(with_twig: bool):
    xs = [0.0, 1.0, 0.3, 0.7, 0.5]
    ys = [0.0, 0.0, 0.0, 0.0, 0.1]
    aa = [0, 2, 3, 2, 4]
    bb = [2, 3, 1, 4, 3]
    names = {"way": [0, 1, 2, 3, 4]}

    def add_net(at, x0, y0, size):
        first = len(xs)
        for j in range(3):
            for i in range(3):
                xs.append(x0 + i * size / 2)
                ys.append(y0 + j * size / 2)
        pieces = []
        for j in range(3):
            for i in range(3):
                q = first + 3 * j + i
                if i < 2:
                    aa.append(q); bb.append(q + 1); pieces.append(len(aa) - 1)
                if j < 2:
                    aa.append(q); bb.append(q + 3); pieces.append(len(aa) - 1)
        aa.append(at); bb.append(first); pieces.append(len(aa) - 1)
        return pieces, first

    names["net of 0.8 mm on one node"], _ = add_net(2, 0.30, 0.02, 0.8 / np.sqrt(2.0) * 0.99)
    side12 = 1.2 / np.sqrt(2.0)
    names["net of 1.2 mm on one node"], first12 = add_net(3, 0.7, -0.05 - side12, side12)
    names["small net on the wide one"], _ = add_net(first12 + 8, xs[first12 + 8] + 0.01, ys[first12 + 8] + 0.01, 0.1)
    if with_twig:
        # a net 0.95 mm across on node 4, and a strand with a free end of three pieces that leaves its far corner
        names["net of 0.95 mm on one node"], first95 = add_net(4, 0.5, 0.15, 0.95 / np.sqrt(2.0) * 0.99)
        corner = first95 + 8
        twig = []
        for k in range(3):
            xs.append(xs[corner] + 0.1 * (k + 1)); ys.append(ys[corner] + 0.1 * (k + 1))
            aa.append(corner if k == 0 else len(xs) - 2); bb.append(len(xs) - 1); twig.append(len(aa) - 1)
        names["strand with a free end on that net"] = twig
    return np.array(xs), np.array(ys), np.array(aa), np.array(bb), names


result = {}
for with_twig in (False, True):
    x, y, a, b, names = graph(with_twig)
    n, m = len(x), len(a)
    drawn = np.zeros(n, bool); drawn[:2] = True
    vtype = np.zeros(n, np.int64); vtype[0], vtype[1] = ARTERY, VEIN
    may_go, stays = np.ones(m, bool), np.zeros(m, bool)
    bed = np.ones(m, np.int64)
    answers = {}
    for reading in ("edge", "alone"):
        goes, record = text_rule.dead_branches(n, a, b, may_go, stays, drawn, vtype, x, y, 1.0, reading)
        answers[f"text, '{reading}'"] = (goes, record["left"])
    for label, folder in (("the copy (wire._decide, remove, 1.0)", proto_m), ("the prototype's function (wire._no_blood, 1.0)", proto_0)):
        sys.path.insert(0, folder)
        for name in ("wire", "sprout", "hashing"):
            sys.modules.pop(name, None)
        wire = importlib.import_module("wire")
        t_type = np.array([ARTERY, VEIN])
        if hasattr(wire, "_decide"):
            found = wire._decide(n, a, b, bed, may_go, stays, 2, t_type, np.array([0.01, 0.01]), ARTERY, VEIN, x, y, 0.5, "remove", 1.0, 0.045, 0.08, "lack", None, None, None, 0.0)
            answers[label] = (found["goes"], found["left"])
        else:
            dead, stats = wire._no_blood(n, a, b, may_go, stays, np.arange(n) < 2, 2, t_type, ARTERY, VEIN, x, y, 1.0)
            answers[label] = (dead, stats["left"])
        sys.path.pop(0)
    block = {}
    for label, (goes, left) in answers.items():
        block[label] = {name: ("goes" if goes[idx].all() else "stays" if not goes[idx].any() else f"{int(goes[idx].sum())} of {len(idx)} go") + ("; counted as left standing" if left[idx].all() else "") for name, idx in names.items()}
    result["with the strand with a free end" if with_twig else "the graphs of test 31"] = block
Path(out).parent.mkdir(parents=True, exist_ok=True)
Path(out).write_text(json.dumps(result, indent=1) + "\n")
print(json.dumps(result, indent=1))

"""Where two builds of a field differ: every piece of the saved square with two lumens or that one
of them has not, with what drains through it in either."""
import pickle
import sys

import fields_of as f
from compare import compare, pieces

from vivarium_eye_vessels.retina import drains

np = f.np


def main(name):
    done = [pickle.load(open(f"{f.OUT}/{name}_h{h}.pkl", "rb")) for h in ("1.5", "2")]
    square = done[0]["saved"]
    one, two = (pieces(d["net"], square) for d in done)
    found = compare(one, two)
    i, j = found["same"][0][found["differs"]], found["same"][1][found["differs"]]
    for k, m in zip(i.tolist(), j.tolist()):
        print("two lumens", one["middle"][k].round(4), "bed", one["key"][k, 7], "um", 2000 * one["radius"][k], 2000 * two["radius"][m], "inside", round(float(one["off"][k]), 4))
    for tag, of, some in (("only 1.5", one, found["alone"][0]), ("only 2.0", two, found["alone"][1])):
        for k in some[:40].tolist():
            print(tag, of["middle"][k].round(4), "bed", of["key"][k, 7], "role", of["key"][k, 8], "um", 2000 * of["radius"][k], "inside", round(float(of["off"][k]), 4))


if __name__ == "__main__":
    main(sys.argv[1])

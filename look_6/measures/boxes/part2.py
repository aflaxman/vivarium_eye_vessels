"""Part 2: six pairs of fields of one eye that overlap by a half, piece by piece in the square
that both save."""
import json
import os
import pickle

import fields_of as f
from build_all import PAIRS
from compare import compare, numbers, pieces, told

DONE = f.HERE + "/part2.json"
done = json.load(open(DONE)) if os.path.exists(DONE) else {}
for pair in PAIRS:
    names = [f.name_of(*one, 1.5) for one in pair]
    name = " and ".join(names)
    paths = [f"{f.OUT}/{one}.pkl" for one in names]
    if name in done or not all(map(os.path.exists, paths)):
        continue
    nets = [pickle.load(open(path, "rb"))["net"] for path in paths]
    squares = [
        (c[0] - s / 2 - 0.4, c[0] + s / 2 + 0.4, c[1] - s / 2 - 0.4, c[1] + s / 2 + 0.4)
        for _, c, s in pair
    ]
    both = (
        max(q[0] for q in squares),
        min(q[1] for q in squares),
        max(q[2] for q in squares),
        min(q[3] for q in squares),
    )
    one, two = (pieces(net, both) for net in nets)
    found = compare(one, two)
    text = told(one, two, found)
    done[name] = dict(text=text, whole=[len(net[1]) for net in nets], square=both, numbers=numbers(one, two, found))
    with open(DONE, "w") as file:
        json.dump(done, file, indent=1)
    print(
        f"{name}: {done[name]['whole']} saved; in the square of {both[1] - both[0]:.2f} by "
        f"{both[3] - both[2]:.2f} mm that both save {text}",
        flush=True,
    )

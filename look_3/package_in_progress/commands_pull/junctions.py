"""junctions.py NAME: at the junctions of the lines of three beds, how many strands meet, how many go on in each other, and which strands count as ties."""
import pickle
import sys

import numpy as np

from vivarium_eye_vessels.retina import beds, lines

with open(f"/dev/shm/pull_g/builds/strands_{sys.argv[1]}.pkl", "rb") as file:
    kept = pickle.load(file)
for bed, one in enumerate(kept["beds"], start=1):
    whole = one["whole"]
    held = np.zeros(len(whole.x), bool)
    held[: len(whole.places.xy)] = True
    strand, strands = beds.chains(len(whole.x), whole.a, whole.b, held)[:2]
    go = lines._GoingOn.of(whole, held, strand, strands)
    count = np.bincount(np.r_[whole.a, whole.b], minlength=len(whole.x))
    # the node of every end
    through = (count == 2) & ~held
    nodes = np.r_[whole.a, whole.b]
    at_end = np.flatnonzero(~through[nodes])
    node, piece = nodes[at_end], at_end % len(whole.a)
    order = np.lexsort((at_end, strand[piece]))
    node, piece = node[order], piece[order]
    second = np.r_[False, strand[piece][1:] == strand[piece][:-1]]
    end = 2 * strand[piece] + second
    of_end = np.full(2 * strands, -1)
    of_end[end] = node
    free = (of_end >= 0) & ~held[np.maximum(of_end, 0)]
    joined = np.bincount(of_end[free & (go.on >= 0)], minlength=len(whole.x)) // 2
    junction = ~held & (count >= 3)
    table = {}
    for c, j in zip(count[junction], joined[junction]):
        table[(int(c), int(j))] = table.get((int(c), int(j)), 0) + 1
    print(f"bed {bed}: strands {strands}, junctions by (pieces, pairs that go on): {dict(sorted(table.items()))}")
    ties = go.ties()
    passes = np.zeros(2 * strands, bool)
    passes[free] = joined[of_end[free]] > 0
    strict = ties & passes[0::2] & passes[1::2]
    of_lines = np.bincount(strand, np.arange(len(whole.a)) >= len(one["links"]), strands) > 0
    long = go.long
    print(f"   strands of lines {of_lines.sum()}, long {long[of_lines].sum():.1f} mm; ties {ties.sum()} ({long[ties].sum():.1f} mm), of them on lines that pass at both ends {strict.sum()} ({long[strict].sum():.1f} mm)")
    print("   length of the strands of lines um", np.round(1000 * np.quantile(long[of_lines], [0, .1, .5, .9, .99, 1])).tolist(), "; of the ties", np.round(1000 * np.quantile(long[ties], [0, .1, .5, .9, 1])).tolist())
    parallel = 0
    for n in np.flatnonzero(junction):
        pass

"""compare_lines.py NAME: how the lines go on by the code of the tree (wt) beside the patch as it was, on the beds of strands_NAME.pkl: the pairs, the shared
numbers, the ties, how far a strand reads, and the spread of the lumens."""
import importlib.util
import pickle
import sys
import time

import numpy as np

from vivarium_eye_vessels.retina import beds, lines, tissue

spec = importlib.util.spec_from_file_location("patched_lines", "/dev/shm/pull_g/patched/src/vivarium_eye_vessels/retina/lines.py")
old = importlib.util.module_from_spec(spec)
sys.modules["patched_lines"] = old
spec.loader.exec_module(old)

with open(f"/dev/shm/pull_g/builds/strands_{sys.argv[1]}.pkl", "rb") as file:
    kept = pickle.load(file)
np.seterr(all="raise")
for bed, one in enumerate(kept["beds"], start=1):
    whole = one["whole"]
    held = np.zeros(len(whole.x), bool)
    held[: len(whole.places.xy)] = True
    strand, strands = beds.chains(len(whole.x), whole.a, whole.b, held)[:2]
    begin = time.time()
    new = lines._Strands.of(whole, held, strand, strands)
    took = time.time() - begin
    was = old._GoingOn.of(whole, held, strand, strands)
    x, y = 0.5 * (whole.x[whole.a] + whole.x[whole.b]), 0.5 * (whole.y[whole.a] + whole.y[whole.b])
    name = tissue.hash_u64(one["key"], tissue.STREAMS["lumen"], *tissue.cell_names(x, y))
    least = np.full(strands, np.iinfo(np.uint64).max, np.uint64)
    np.minimum.at(least, strand, name)
    number = tissue.normal_of(tissue.rehash(least))
    begin = time.time()
    a = new.shared(number, 0.15)
    took_2 = time.time() - begin
    b = was.shared(number, 0.15)
    of_lines = np.bincount(strand, np.arange(len(whole.a)) >= len(one["links"]), strands) > 0
    ties = new.ties()
    print(f"bed {bed}: the same pairs {np.array_equal(new.on, was.on)} ({(new.on != was.on).sum()} ends), the same length {np.array_equal(new.long, was.long)}; "
          f"{took:.2f} and {took_2:.2f} s; numbers that differ by more than 1e-12: {(np.abs(a - b) > 1e-12).sum()}; ties {ties.sum()} of {was.ties().sum()} (all among them {not (ties & ~was.ties()).any()})")
    w = new.long[of_lines]
    for title, v in (("own", number), ("shared", a), ("shared by the patch", b)):
        v = v[of_lines]
        mean = (w * v).sum() / w.sum()
        print(f"   {title}: standard deviation by strand {v.std():.3f}, by length {np.sqrt((w * (v - mean) ** 2).sum() / w.sum()):.3f}, mean {v.mean():+.3f}")
    # closed lines
    closed = 0
    seen = np.zeros(strands, bool)
    for s in range(strands):
        if seen[s] or new.on[2 * s] < 0 or new.on[2 * s + 1] < 0:
            continue
        e, chain = 2 * s + 1, [s]
        while True:
            into = new.on[e]
            if into < 0 or into // 2 == s:
                break
            chain.append(into // 2)
            e = into ^ 1
            if len(chain) > strands:
                break
        if into >= 0 and into // 2 == s:
            seen[chain] = True
            closed += 1
            print("   a line closes on itself:", len(chain), "strands,", round(float(new.long[chain].sum()), 3), "mm")
    # how far a strand reads: the farthest node of the strands whose numbers it shares, in the plane, from its own farthest node
    of_strand = [[] for _ in range(strands)]
    order = np.argsort(strand, kind="stable")
    bounds = np.searchsorted(strand[order], np.arange(strands + 1))
    nodes_of = [np.unique(np.r_[whole.a[order[bounds[s]:bounds[s + 1]]], whole.b[order[bounds[s]:bounds[s + 1]]]]) for s in range(strands)]
    long = np.maximum(new.long, 1e-6)
    far, ways = np.zeros(strands), np.zeros(strands)
    for side in (0, 1):
        of, end, gone = np.arange(strands), 2 * np.arange(strands) + side, 0.5 * long
        while len(of):
            goes = (new.on[end] >= 0) & (gone < 0.45)
            of, end, gone = of[goes], new.on[end[goes]], gone[goes]
            keep = end // 2 != of
            of, end, gone = of[keep], end[keep], gone[keep]
            for s, t in zip(of.tolist(), (end // 2).tolist()):
                p, q = nodes_of[s], nodes_of[t]
                d = np.hypot(whole.x[p][:, None] - whole.x[q], whole.y[p][:, None] - whole.y[q]).max()
                far[s] = max(far[s], d)
            np.maximum.at(ways, of, 0.5 * long[of] + gone + long[end // 2])
            end, gone = end ^ 1, gone + long[end // 2]
    print("   how far a strand reads, mm in the plane: median, 90 %, 99 %, most", np.round(np.quantile(far[of_lines], [0.5, 0.9, 0.99, 1.0]), 3).tolist(), "; along the line at the most", round(float(ways.max()), 3))
    print("   the longest strand", round(float(new.long[of_lines].max()), 3))

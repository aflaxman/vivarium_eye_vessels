"""nearest.py KEEP ...: at what share of the places of the field proper outside the inner edge of the lines of the deep bed a node beyond the
96 that lie the nearest costs less than each of them, and by how much (docs/model.md, 12.15). Every cost that the rule asks for is asked again
of all nodes within reach."""
from kit import *
for keep in sys.argv[1:]:
    b0 = pickle.load(open(f"{HOME}/out/{keep}.pkl", "rb"))
    true, seen = downhill._costs, []
    def costs(x, y, parent, places, rule, around):
        cost, near = true(x, y, parent, places, rule, around)
        most, at_once = downhill._NEAREST, downhill._AT_ONCE
        downhill._NEAREST, downhill._AT_ONCE = 10**6, 400
        inside = (np.abs(places[:, 0] - b0.centre[0]) < b0.side / 2) & (np.abs(places[:, 1] - b0.centre[1]) < b0.side / 2)
        try: whole, _ = true(x, y, parent, places[inside], rule, around)
        finally: downhill._NEAREST, downhill._AT_ONCE = most, at_once
        seen.append((around, places[inside], cost[inside], whole, near[inside], len(x)))
        return cost, near
    downhill._costs = costs
    try: b, (given, bed) = deep(b0)
    finally: downhill._costs = true
    for around, places, cost, whole, near, nodes in seen:
        out = near & (given["outside"](places[:, 0], places[:, 1]) > 0)
        less = (cost - whole)[out]; hit = less > 1e-9
        print(keep, "a mm round the fovea counts", around, "| places", int(out.sum()), "nodes", nodes, "| a cheaper one farther off: %.1f %% of them, by %.3f mm in the median, %.3f at the most" % (100 * hit.mean(), np.median(less[hit]) if hit.any() else 0, less.max()), flush=True)

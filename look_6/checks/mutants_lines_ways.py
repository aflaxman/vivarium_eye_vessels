F, T = "retina/lines.py", "test_retina_lines.py"
SOME = ["-k", "is_a_way or ways or drains or crown_beyond or no_vein_is_near or cannot_use"]
def m(name, old, new): return (name, F, old, new, T, SOME)
MUTANTS = [
    m("nothing changed", "    if flow is not None:\n        angle", "    if flow is not None: \n        angle"),
    m("directions of the bed without ways", "        angle = np.where(flow.runs, flow.angle, angle)\n", "        pass\n"),
    m("directions of the flow everywhere", "        angle = np.where(flow.runs, flow.angle, angle)\n", "        angle = flow.angle\n"),
    m("steering of the bed without ways", "        steer = np.where(flow.runs, rule.steer, steer)\n", "        pass\n"),
    m("one steering everywhere", "        steer = np.where(flow.runs, rule.steer, steer)\n", "        steer = np.full(fine.shape, rule.steer)\n"),
    m("ways alone", "        line = np.where(flow.drains, way, line)\n", "        line = way\n"),
    m("ways and ridges", "        line = np.where(flow.drains, way, line)\n", "        line = way | line\n"),
    m("ridges alone", "        line = np.where(flow.drains, way, line)\n", "        pass\n"),
    m("where it runs, not where it drains", "np.where(flow.drains, way, line)", "np.where(flow.runs, way, line)"),
    m("arteries are feet too", "known.taken(known.vtype == VEIN) if drains", "known.taken(known.vtype > 0) if drains"),
    m("the veins of the box alone", "known.taken(known.vtype == VEIN) if drains", "banks.taken(banks.vtype == VEIN) if drains"),
    m("thick veins alone", "known.taken(known.vtype == VEIN) if drains", "guides.taken(guides.vtype == VEIN) if drains"),
    m("0 lays ways too", "drains = ways is not None and ways.from_mm2 > 0.0", "drains = ways is not None"),
    m("no inner edge", "downhill.towards_the_feet(*at, outside, ways)", "downhill.towards_the_feet(*at, None, ways)"),
    m("every node a foot", "veins.x, veins.y, veins.parent)", "veins.x, veins.y, np.full(len(veins.x), -1))"),
    m("ways where no line may stand", "downhill.streams(flow, angle, height, allowed, fine.side, ways, off)", "downhill.streams(flow, angle, height, np.ones(fine.shape, dtype=bool), fine.side, ways, off)"),
    m("ways without their straying", "downhill.streams(flow, angle, height, allowed, fine.side, ways, off)", "downhill.streams(flow, flow.angle, height, allowed, fine.side, ways, off)"),
    m("lines at the edge as elsewhere", "off = None if edge is None else edge.outside", "off = None"),
    m("any ways taken", "    if ways is not None and not isinstance(ways, downhill.Rule):\n", "    if False:\n"),
    m("no skeleton of ways", "    line = skeletonize(line)\n    open_", "    open_"),
]
MUTANTS.append(("ends within two cells", "retina/downhill.py", "_ENDS_WITHIN = 1", "_ENDS_WITHIN = 2", T, SOME))
MUTANTS.append(("ends within three cells", "retina/downhill.py", "_ENDS_WITHIN = 1", "_ENDS_WITHIN = 3", T, SOME))

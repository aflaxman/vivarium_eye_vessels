import runpy, os
F, T = "retina/downhill.py", "test_retina_downhill.py"
def m(name, old, new): return (name, F, old, new, T, [])
E = "np.exp(-(np.clip(outside / wide, 0.0, 16.0) ** 2))"
NEW = [
    m("nothing changed (new)", "_COARSER = 4\n", "_COARSER = 4 \n"),
    # the ways round the origin
    m("round the origin as elsewhere", "    if around == 1.0:\n        return _least", "    if True:\n        return _least"),
    m("no node on the other way round", "there = np.abs(angle) <= 1.5 * math.pi", "there = np.abs(angle) <= 1.0 * math.pi"),
    m("nodes from too far round", "there = np.abs(angle) <= 1.5 * math.pi", "there = np.abs(angle) <= 9.0 * math.pi"),
    m("one side alone", "for ours, turned in ((right, 1.0), (~right, -1.0)):", "for ours, turned in ((right, 1.0), (~right, 1.0)):"),
    m("the strength is lost round the origin", "np.tile(of_node, 3)[there], flat", "0.0 * np.tile(of_node, 3)[there], flat"),
    m("only nodes are laid flat", "flat = _laid_flat(np.hypot(px, py), np.arctan2(py, px), around)", "flat = np.column_stack([px, py])"),
    m("the slope is not turned back", "/ around**2", "/ 1.0"),
    m("the slope is turned back by half", "/ around**2", "/ around"),
    m("the slope is turned the other way", "slope_x, slope_y = out * out_x - round_it * out_y, out * out_y + round_it * out_x", "slope_x, slope_y = out * out_x + round_it * out_y, out * out_y - round_it * out_x"),
    m("the edge has no number of its own", "        if rule.around_edge != rule.around:\n", "        if False:\n"),
    m("the edge number everywhere", "at_the_edge = _bell(off, rule.around_edge_mm)", "at_the_edge = np.ones(off.shape)"),
    m("the other bell", "at_the_edge = _bell(off, rule.around_edge_mm)", "at_the_edge = _bell(off, rule.edge_mm)"),
    m("reach from the edge number", "return *_of_length_1(-slope_x, -slope_y), near", "return *_of_length_1(-slope_x, -slope_y), near | True"),
    m("inside the edge the bell falls", E, "np.exp(-(np.clip(np.abs(outside) / wide, 0.0, 16.0) ** 2))"),
    m("the bell is not held", E, "np.exp(-(np.maximum(outside / wide, 0.0) ** 2))"),
    m("the bell is no square", E, "np.exp(-(np.clip(outside / wide, 0.0, 16.0)))"),
    # the lines at the edge
    m("no more at the edge", "    if outside is None or rule.from_edge == 1.0:", "    if True:"),
    m("the line does not go on", "line = _on_to_the_end(begins, onto).reshape(allowed.shape)", "line = begins"),
    m("as much as at the edge everywhere", "more = (rule.from_edge - 1.0) * _bell(outside, rule.from_edge_mm)", "more = (rule.from_edge - 1.0) * np.ones(outside.shape)"),
    m("the needs are not rounded", "needs = np.rint(enough * (1.0 + more))", "needs = enough * (1.0 + more)"),
    m("counted no farther than elsewhere", "_gathered(onto, allowed, int(needs.max()))", "_gathered(onto, allowed, enough)"),
    m("the other bell for the lines", "_bell(outside, rule.from_edge_mm)", "_bell(outside, rule.edge_mm)"),
    m("one step alone", "        line[front] = True\n    return line", "        line[front] = True\n        break\n    return line"),
    # how far is read
    m("upstream as elsewhere", "most = math.ceil(self.from_edge * _enough(self, side))", "most = _enough(self, side)"),
    m("reads as elsewhere", "return self.reach / min(self.around, self.around_edge) + self.upstream(side)", "return self.reach + self.upstream(side)"),
    m("reads by the number of the bed", "min(self.around, self.around_edge)", "self.around"),
    m("reads by the number of the edge", "min(self.around, self.around_edge)", "self.around_edge"),
    m("any share round the origin", '"around": (0.2, 1.0,', '"around": (0.0, 1.0,'),
    m("less at the edge is taken", '"from_edge": (1.0, 20.0,', '"from_edge": (0.0, 20.0,'),
]
old = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mutants_downhill.py"))["MUTANTS"]
CHANGED = {
    "cost, _SMOOTH_COST / wide": ("cost, _SMOOTH_COST / side", "cost, 0.01 * _SMOOTH_COST / side"),
    "    if outside is not None:\n        way_x": ("        way_x, way_y = _of_length_1(*_along_the_edge(way_x, way_y, off, wide, rule))\n", ""),
    "np.clip(outside / rule.edge_mm, 0.0, 16.0)": (E, "np.exp(-(np.clip(np.abs(outside) / wide, 0.0, 16.0) ** 2))"),
    "(-slope for slope in": ("_of_length_1(-slope_x, -slope_y), near", "_of_length_1(slope_x, slope_y), near"),
    ">= enough\n    # two ways": ("_gathered(onto, allowed, enough) >= enough", "_gathered(onto, allowed, enough) > enough"),
    "math.sqrt(2.0) * side * _enough": ("math.sqrt(2.0) * side * most", "side * most"),
    "_enough(self, side) + smoothed": ("side * most + smoothed", "side * most"),
    "return self.reach + self.upstream(side)": ("return self.reach / min(self.around, self.around_edge) + self.upstream(side)", "return self.upstream(side)"),
}
MUTANTS = NEW + [(n, f, *CHANGED.get(o, (o, w)), t, a) for n, f, o, w, t, a in old]

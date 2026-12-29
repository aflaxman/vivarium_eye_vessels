E = [
('''CHANGED = {
    "cost, _SMOOTH_COST / wide": ("cost, _SMOOTH_COST / side", "cost, 0.01 * _SMOOTH_COST / side"),
}
''', '''CHANGED = {
    "cost, _SMOOTH_COST / wide": ("cost, _SMOOTH_COST / side", "cost, 0.01 * _SMOOTH_COST / side"),
    "    if outside is not None:\\n        way_x": ("        way_x, way_y = _of_length_1(*_along_the_edge(way_x, way_y, off, wide, rule))\\n", ""),
    "np.clip(outside / rule.edge_mm, 0.0, 16.0)": (E, "np.exp(-(np.clip(np.abs(outside) / wide, 0.0, 16.0) ** 2))"),
    "(-slope for slope in": ("_of_length_1(-slope_x, -slope_y), near", "_of_length_1(slope_x, slope_y), near"),
    ">= enough\\n    # two ways": ("_gathered(onto, allowed, enough) >= enough", "_gathered(onto, allowed, enough) > enough"),
    "math.sqrt(2.0) * side * _enough": ("math.sqrt(2.0) * side * most", "side * most"),
    "_enough(self, side) + smoothed": ("side * most + smoothed", "side * most"),
    "return self.reach + self.upstream(side)": ("return self.reach / min(self.around, self.around_edge) + self.upstream(side)", "return self.upstream(side)"),
}
'''),
]

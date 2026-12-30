"""One rule after another taken out of the crossing of the gaps that the removal opened in the superficial bed of a field with side trees."""
LINES, CAPILLARIES = "retina/lines.py", "retina/capillaries.py"
OF_LINES, OF_FIELD = "test_retina_lines.py", "test_retina_capillaries_side_trees.py"
NEAR = ["-k", "gap or crossed or keeps"]
MUTANTS = [
    ("the step does nothing", CAPILLARIES, "    if trees.gaps is None:\n        # no gap of the bed", "    if True:\n        # no gap of the bed", OF_FIELD, NEAR),
    ("at the depth of the bed at once", CAPILLARIES, "graph.add_nodes(fine.x, fine.y, fine.depth, fine.warp)", "graph.add_nodes(fine.x, fine.y, build.layers.bed_depth(_SUPERFICIAL, fine.x, fine.y), fine.warp)", OF_FIELD, NEAR),
    ("a branch that is gone gives its depth", CAPILLARIES, "stands[: len(of_vessels)] = left[of_vessels]", "stands[: len(of_vessels)] = True", OF_FIELD, NEAR),
    ("every bank counts, gone or not", LINES, "bears = self.bears & np.asarray(stands, dtype=bool)", "bears = self.bears", OF_LINES, ["-k", "gap or crossed or keeps or crosses"]),
    ("a bank that bears no line counts", LINES, "bears = self.bears & np.asarray(stands, dtype=bool)", "bears = np.asarray(stands, dtype=bool)", OF_LINES, ["-k", "gap or crossed or keeps or crosses"]),
    ("the dead branches count as standing", CAPILLARIES, "own, at = of_bed & ~vessel, np.column_stack([graph.x, graph.y])", "own, at = of_bed & ~vessel, np.column_stack([graph.x, graph.y]) + 1e-3", OF_FIELD, NEAR),
    ("the factor of the place is not taken", CAPILLARIES, "lumen = build.lumen * fine.lumens * _patches_of_the_superficial_bed(build)(*middle)", "lumen = build.lumen * fine.lumens", OF_FIELD, NEAR),
    ("not counted", CAPILLARIES, 'trees.record["gaps_crossed_after_the_removal"] = fine.count', 'trees.record["gaps_crossed_after_the_removal"] = 0', OF_FIELD, NEAR),
    ("the lumen of a line", LINES, "lumens = self.rule.gap_lumen * _strays(least, self.rule)[strand]", "lumens = self.rule.lumen * _strays(least, self.rule)[strand]", OF_LINES, NEAR),
    ("no lumen of its own", LINES, "lumens = self.rule.gap_lumen * _strays(least, self.rule)[strand]", "lumens = self.rule.gap_lumen * np.ones(len(strand))", OF_LINES, NEAR),
    ("the vessels beside the bed do not count", LINES, "_Standing(np.vstack([nodes[a], begin]), np.vstack([nodes[b], end])),", "_Standing(nodes[a], nodes[b]),", OF_LINES, NEAR),
    ("what stayed open is crossed", LINES, "                self.stays_open,\n", "                lambda at: np.zeros(len(at), dtype=bool),\n", OF_LINES, NEAR),
]

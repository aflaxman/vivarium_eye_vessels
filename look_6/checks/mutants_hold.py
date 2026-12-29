"""One rule after another taken out of the hold of the feet on the lines of the deep bed, and of the directions beyond it."""
DOWNHILL, LINES, CAPILLARIES = (f"retina/{n}.py" for n in ("downhill", "lines", "capillaries"))
OF_WAYS, OF_LINES, OF_FIELD = "test_retina_downhill.py", "test_retina_lines.py", "test_retina_capillaries_side_trees.py"
NEAR = ["-k", "ways or foot or way or drains or hold"]
MUTANTS = [
    ("every foot holds as far", DOWNHILL, "holds = np.r_[least + (most - least) * of_foot**_FEW_HOLD_FAR, 0.0]", "holds = np.r_[least + (most - least) * 0.0 * of_foot, 0.0]", OF_WAYS, []),
    ("as many hold far as near", DOWNHILL, "of_foot**_FEW_HOLD_FAR", "of_foot", OF_WAYS, []),
    ("no going over", DOWNHILL, "out[near] = part * part * (3.0 - 2.0 * part)", "out[near] = part > 0.0", OF_WAYS, []),
    ("a corner in the going over", DOWNHILL, "out[near] = part * part * (3.0 - 2.0 * part)", "out[near] = part", OF_WAYS, []),
    ("held where no foot is near", DOWNHILL, "out = np.ones(int(np.prod(shape)))", "out = np.zeros(int(np.prod(shape)))", OF_WAYS, []),
    ("the share not in it", DOWNHILL, "share = rule.free * out * np.abs(down) ** _ACROSS", "share = out * np.abs(down) ** _ACROSS", OF_WAYS, []),
    ("across the way as well", DOWNHILL, "share = rule.free * out * np.abs(down) ** _ACROSS", "share = rule.free * out", OF_WAYS, []),
    ("uphill as well", DOWNHILL, "sense = np.where(down < 0.0, -1.0, 1.0)", "sense = np.ones_like(down)", OF_WAYS, []),
    ("turned where nothing drains", DOWNHILL, "return np.where(flow.runs, np.arctan2(way_y, way_x), angle)", "return np.arctan2(way_y, way_x)", OF_WAYS, []),
    ("sine for cosine", DOWNHILL, "way_y = share * sense * np.sin(free) + (1.0 - share) * np.sin(angle)", "way_y = share * sense * np.sin(free) + (1.0 - share) * np.cos(angle)", OF_WAYS, []),
    ("the hold not in what is read", DOWNHILL, "return max(reach, self.hold_mm[1] + self.hold_over_mm) + self.upstream(side)", "return reach + self.upstream(side)", OF_WAYS, []),
    ("the going over not in what is read", DOWNHILL, "return max(reach, self.hold_mm[1] + self.hold_over_mm) + self.upstream(side)", "return max(reach, self.hold_mm[1]) + self.upstream(side)", OF_WAYS, []),
    ("no foot holds", LINES, "return downhill.let_go(flow, angle, own + wander + wiggle + more, out, ways)", "return downhill.let_go(flow, angle, own + wander + wiggle + more, np.ones_like(out), ways)", OF_LINES, NEAR),
    ("every foot holds for ever", LINES, "return downhill.let_go(flow, angle, own + wander + wiggle + more, out, ways)", "return angle", OF_LINES, NEAR),
    ("no noise of its own", LINES, "own + wander + wiggle + more, out, ways", "own + wander + wiggle, out, ways", OF_LINES, NEAR),
    ("without what they stray", LINES, "own + wander + wiggle + more, out, ways", "own + more, out, ways", OF_LINES, NEAR),
    ("the noise of another use", LINES, '_noise_over(key, "way_free", ways.free_lengths, fine)', '_noise_over(key, "line_wander", ways.free_lengths, fine)', OF_LINES, NEAR),
    ("the wavelengths of another noise", LINES, '_noise_over(key, "way_free", ways.free_lengths, fine)', '_noise_over(key, "way_free", rule.wander_lengths, fine)', OF_LINES, NEAR),
    ("the number of a foot by another use", LINES, 'tissue.STREAMS["way_hold"], *tissue.cell_names(x, y)', 'tissue.STREAMS["way_free"], *tissue.cell_names(x, y)', OF_LINES, NEAR),
    ("every node holds and not the feet", LINES, "feet = veins.parent < 0", "feet = veins.parent < len(veins.parent)", OF_LINES, NEAR),
    ("free 0 lets go", LINES, "if veins is None or ways is None or ways.free == 0.0:", "if veins is None or ways is None:", OF_LINES, NEAR),
    ("what is read upstream is not in it", CAPILLARIES, "along = ways.upstream(of_lines.cell) if ways.free > 0.0 else 0.0", "along = 0.0", OF_FIELD, ["-k", "halo or reads or parameters or refused"]),
]

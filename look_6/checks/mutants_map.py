"""One rule after another taken out of the easing of the map by which the drawn vessels of an eye wind."""
WIRING = "retina/wiring.py"
OF_TABLE = "test_retina_drawn_table.py"
NEAR = ["-k", "could_come_to_cross or takes_the_rule_with_its_places"]
MUTANTS = [
    ("nothing is eased", WIRING, "        if most <= _MOST_CHANGE:\n            return self\n", "        if True:\n            return self\n", OF_TABLE, NEAR),
    ("eased by the share and not to it", WIRING, "smaller.um = self.um * _MOST_CHANGE / most", "smaller.um = self.um * _MOST_CHANGE", OF_TABLE, NEAR),
    ("eased farther than it has to be", WIRING, "smaller.um = self.um * _MOST_CHANGE / most", "smaller.um = self.um * _MOST_CHANGE / most * 0.99", OF_TABLE, NEAR),
    ("every eye is eased", WIRING, "        if most <= _MOST_CHANGE:\n            return self\n", "        if most <= 0.0:\n            return self\n", OF_TABLE, NEAR),
    ("read at every row and not on the fine mesh", WIRING, "    some = np.flatnonzero((x / axis_x) ** 2 + (y / axis_y) ** 2 <= 1.0)\n    return meander.eased(x[some], y[some])", "    return meander.eased(x, y)", OF_TABLE, NEAR),
    ("the rule of the table is told what was asked", WIRING, '            of_the_rule["side_tree_meander_um"] = meander.um\n', "", OF_TABLE, NEAR),
    ("the bound is 1", WIRING, "_MOST_CHANGE = 0.95", "_MOST_CHANGE = 1.0", OF_TABLE, NEAR),
]

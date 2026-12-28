E = [
    ("    deep_line_steer 2.78\n", "    deep_line_steer 4.0\n"),
    ("    deep_line_wander_deg 31.0\n    deep_line_wander_lengths 0.15 0.40\n    deep_line_wiggle_deg 10.0\n",
     "    deep_line_wander_deg 26.0\n    deep_line_wander_lengths 0.15 0.45\n    deep_line_wiggle_deg 3.0\n"),
    ("    deep_line_gap 0.9\n", "    deep_line_gap 0.75\n"),
    ("    deep_drain_power 0.10\n    deep_drain_unit 0.1\n    deep_drain_held 0.65 1.6\n",
     "    deep_drain_power 0.18\n    deep_drain_unit 0.1\n    deep_drain_held 0.55 1.9\n\n"
     "    downhill_from_mm2 0.0016\n    downhill_road 0.7\n    downhill_reach 0.9\n"
     "    downhill_weak 0.3\n    downhill_weak_mm 0.3 1.2\n    downhill_edge_mm 0.16\n"),
    ("    crown_arms 9 13\n", "    crown_arms 2 4\n"),
    ("    crown_long 0.32\n", "    crown_long 0.16\n"),
    ("    crown_unequal 0.45\n", "    crown_unequal 0.8\n"),
    ("    crown_trunk 0.12 0.35\n", "    crown_trunk 0.12 0.4\n"),
    ("    assert len(defaults) == 434\n", "    assert len(defaults) == 440\n"),
    ("    lines differ from it, those of the drainage of the deep bed, those of the crowns, and the\n"
     "    share of their lumens that the vessels between the beds have. The four rules know no\n"
     "    parameters, and their numbers stand here a second time: every number of ``side_trees.Rule``\n"
     "    under ``side_tree_`` and its name, every number of ``lines.Rule`` under ``line_`` and its\n"
     "    name, every number of ``drains.Rule`` under ``deep_drain_`` and its name and every number\n"
     "    of ``crowns.Rule`` under ``crown_`` and its name, with the defaults of the rules and in\n"
     "    their kinds.\"\"\"\n",
     "    lines differ from it, those of the drainage of the deep bed, those of the ways by which\n"
     "    its lines run to the feet, those of the crowns, and the share of their lumens that the\n"
     "    vessels between the beds have. The five rules know no parameters, and their numbers stand\n"
     "    here a second time: every number of ``side_trees.Rule`` under ``side_tree_`` and its name,\n"
     "    every number of ``lines.Rule`` under ``line_`` and its name, every number of\n"
     "    ``drains.Rule`` under ``deep_drain_`` and its name, every number of ``downhill.Rule``\n"
     "    under ``downhill_`` and its name and every number of ``crowns.Rule`` under ``crown_`` and\n"
     "    its name, with the defaults of the rules and in their kinds.\"\"\"\n"),
    ("    prefixes += (\"deep_rim_\", \"deep_sway_\", \"deep_held_\", \"deep_drain_\")\n"
     "    prefixes += (\"superficial_patch_\", \"crown_\", \"pathway_lumen\")\n",
     "    prefixes += (\"deep_rim_\", \"deep_sway_\", \"deep_held_\", \"deep_drain_\", \"downhill_\")\n"
     "    prefixes += (\"superficial_patch_\", \"crown_\", \"pathway_lumen\")\n"),
    ("        (drains.Rule(), \"deep_drain_\", 3),\n        (crowns.Rule(), \"crown_\", 23),\n",
     "        (drains.Rule(), \"deep_drain_\", 3),\n        (downhill.Rule(), \"downhill_\", 6),\n"
     "        (crowns.Rule(), \"crown_\", 23),\n"),
    ("    assert len(part) == 1 + 18 + 6 + 79 + 71 + 2 + len(of_the_deeper_beds) + 23 + 2\n",
     "    assert len(part) == 1 + 18 + 6 + 79 + 71 + 2 + len(of_the_deeper_beds) + 6 + 23 + 2\n"),
]
E += [
    ("    drains,\n    geometry,\n", "    downhill,\n    drains,\n    geometry,\n"),
    ("that are of none of the three rules: those of its\n", "that are of none of the five rules: those of its\n"),
]

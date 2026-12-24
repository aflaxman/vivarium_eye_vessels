from vivarium_eye_vessels.retina import capillaries

for name, value in (("side_tree_eddy", 1.6), ("side_tree_eddy_mm", 0.1), ("side_tree_eddy_mm", 9.0), ("side_tree_eddy_every", 0.0), ("side_tree_eddy_within", 17.0),
                    ("side_tree_bend_within", -0.01), ("side_tree_bend_within", 8.1), ("line_edge_calm", 1.1), ("line_edge_calm", -0.1), ("line_edge_calm_mm", 0.0), ("deep_line_edge_calm", 1.1)):
    try:
        capillaries.check_parameters({"side_trees": 1, name: value})
        print(name, value, "TAKEN")
    except ValueError as said:
        print(name, value, "|", said)

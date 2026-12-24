from vivarium_eye_vessels.retina import bed_params, capillaries as c, crowns, lines
p = bed_params.parameters({"side_trees": 1})
c.check_parameters(p)
print(c._crown_rule(p) == crowns.Rule(), c._line_rule(p) == lines.Rule())
for bed in (1, 2, 3):
    r = c._line_rule(p, bed)
    print(bed, r.amount, r.edge_level, r.lean, r.sight, r.cell)
for more in ({"middle_line_amount": -1}, {"deep_line_edge_between": 0.2}, {"halo": 1.45}, {"crown_arms": (6, 40)}, {"crown_fork": (0.5, 1.2)}, {"crown_venule": 0.0}, {"deep_patch_lengths": (0.9, 0.3)}, {"line_between": (0.07, 0.13)}, {"crown_longest": 0.5}):
    try:
        c.check_parameters({"side_trees": 1, **more}); print("taken", more)
    except ValueError as e:
        print(e)

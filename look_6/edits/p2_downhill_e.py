E = [
('''   The plane with such ways is a cone about the origin, on which the shortest way to a branch
   is a straight line where the cone is laid flat; ``reach`` is measured on it as well.
''', '''   The plane with such ways is a cone about the origin, on which the shortest way to a branch
   is a straight line where the cone is laid flat; ``reach`` is measured on it as well. Near
   the origin a node can be among the 96 twice, once for each way round it.
'''),
('''   of it ends where it is. A line runs where ``from_mm2`` of the bed or more drain through a
   cell; it begins where so much has come together. At the inner edge a line begins only where
   ``from_edge`` times as much has, the less the farther outside it, as a bell of
   ``from_edge_mm``: so the vessels at the edge are fewer and lie farther apart. A line that has
   begun goes on to the end of its way.
''', '''   of it ends where it is. A line runs where ``from_mm2`` of the bed or more drain through a
   cell; it begins where so much has come together. At the inner edge it begins only where
   ``from_edge`` times as much has, and the less the farther outside it, as a bell of
   ``from_edge_mm``: so the vessels at the edge are fewer and lie farther apart. A line that has
   begun goes on to the end of its way, also where it comes to the edge.
'''),
('''    enough = _enough(rule, side)
    way_x, way_y =''', '''    enough = _enough(rule, side)
    way_x, way_y ='''),
('''        needs = enough * (1.0 + (rule.from_edge - 1.0) * _bell(outside, rule.from_edge_mm))
        begins = _gathered(onto, allowed, math.ceil(rule.from_edge * enough)) >= needs
        line = _on_to_the_end(begins, onto).reshape(allowed.shape)
''', '''        more = (rule.from_edge - 1.0) * _bell(outside, rule.from_edge_mm)
        needs = np.rint(enough * (1.0 + more))
        begins = _gathered(onto, allowed, int(needs.max())) >= needs
        line = _on_to_the_end(begins, onto).reshape(allowed.shape)
'''),
]

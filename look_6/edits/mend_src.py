E = [
(
"""    \"\"\"The directions of a lattice of ``side`` mm, turned along the inner edge of the bed near
    it. ``outside`` is how far (mm) the cells lie outside that edge.\"\"\"
""",
"""    \"\"\"The directions of a lattice of ``side`` mm, turned along the inner edge of the bed near
    it; a cell without one is given none. ``outside`` is how far (mm) the cells lie outside
    that edge.\"\"\"
""",
),
(
"""    turned = np.where(beside < 0.0, -1.0, 1.0) * np.sqrt(np.maximum(1.0 - away**2, 0.0))
    beside = about_it * turned + (1.0 - about_it) * beside
""",
"""    turned = np.where(beside < 0.0, -1.0, 1.0) * np.sqrt(np.maximum(1.0 - away**2, 0.0))
    turned = np.where(np.hypot(way_x, way_y) > 0.0, turned, 0.0)
    beside = about_it * turned + (1.0 - about_it) * beside
""",
),
]

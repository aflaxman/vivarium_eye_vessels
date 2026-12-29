E = [
('''t = np.minimum(d / np.median(d[far]), 1.5)''', '''t = np.clip(2.0 * d / np.median(d[far]) - 1.0, 0.0, 1.0)  # none at a straight edge of the vessels, where half of what lies about a place is empty'''),
('''  # as much of it as the slab has flow of its own about the place, 1 where it has as much as in the middle of all places beyond 1 mm''', '''  # by how much flow of its own the slab has about the place, all of it where it has as much as in the middle of all places beyond 1 mm'''),
]

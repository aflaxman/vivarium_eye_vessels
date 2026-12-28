E = [
    ("""    are, and what is found about it is a few small trees and not many pieces. Each of these
    stands on a branch, by one node, and holds no ring but where two ways ran so near to each
    other that they were taken for one.\"\"\"
""", """    are, and what is found about it is a few small trees and not many pieces. Nearly each of
    these stands on a branch, and none holds a ring but where two ways ran so near to each other
    that they were taken for one.\"\"\"
"""),
    ("""            int(((off[a] < far) != (off[b] < far)).sum()) for far in (0.10, 0.20, 0.30, 0.37)
        ]
        if ways is not None:
            assert across == sorted(across) and across[-1] > 2 * across[0] > 20
""", """            int(((off[a] < far) != (off[b] < far)).sum()) for far in (0.10, 0.20, 0.30)
        ]
        if ways is not None:
            assert across[2] > 1.3 * across[1] > 1.5 * across[0] > 20
"""),
]

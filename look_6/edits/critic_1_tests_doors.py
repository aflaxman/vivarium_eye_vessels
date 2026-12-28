E = [
("""    between: tuple[float, float] = (1.0, 2.0)  # two numbers above 0 that do not fall


""",
"""    between: tuple[float, float] = (1.0, 2.0)  # two numbers above 0 that do not fall
    near: tuple[float, float] = (0.2, 0.4)  # and two that have bounds as well


"""),
("""    within={"share": (0.0, 1.0, "a share from 0 to 1")},
)
NO_NUMBER""",
"""    within={
        "share": (0.0, 1.0, "a share from 0 to 1"),
        "near": (0.1, 3.0, "two lengths from 0.1 to 3 mm"),
    },
)
NO_NUMBER"""),
("""            r"two finite numbers above 0, the first not above the second, like \\(1.0, 2.0\\)",
        ),
    ),
)
""",
"""            r"two finite numbers above 0, the first not above the second, like \\(1.0, 2.0\\)",
        ),
        (
            "near",
            ((0.4, 0.2), (0.0, 0.2)),
            r"two finite numbers above 0, the first not above the second, like \\(0.2, 0.4\\)",
        ),
        ("near", ((0.09, 0.2), (0.2, 3.1), (4.0, 5.0)), "two lengths from 0.1 to 3 mm"),
    ),
)
"""),
("""    assert DOOR.check(at_the_bounds) is None and DOOR.check(Rule(rounds=5, share=0.0)) is None
""",
"""    assert DOOR.check(at_the_bounds) is None
    assert DOOR.check(Rule(rounds=5, share=0.0, near=(0.1, 3.0))) is None
"""),
("""        between=np.array([1.5, 2.5], dtype=np.float32),
    )
    taken = DOOR.taken(of_numpy, Rule)
    assert taken == Rule(4, float(np.float32(0.1)), 1.0, 0.5, 3.0, (1.5, 2.5))
    kinds = [type(getattr(taken, entry.name)) for entry in dataclasses.fields(Rule)]
    assert kinds == [int, float, float, float, float, tuple]
""",
"""        between=np.array([1.5, 2.5], dtype=np.float32),
        near=[0.25, 0.5],
    )
    taken = DOOR.taken(of_numpy, Rule)
    assert taken == Rule(4, float(np.float32(0.1)), 1.0, 0.5, 3.0, (1.5, 2.5), (0.25, 0.5))
    kinds = [type(getattr(taken, entry.name)) for entry in dataclasses.fields(Rule)]
    assert kinds == [int, float, float, float, float, tuple, tuple]
"""),
]

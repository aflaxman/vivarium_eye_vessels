E = [
("""    # the drift hides nearly two thirds of the breaks that the events leave without it, and the
    # entry has what the line detector finds with it and without it""",
"""    # the drift hides seven tenths of the breaks that the events leave without it, and the entry
    # has what the line detector finds with it and without it"""),
("""        r"Under the drift of this preset the line detector finds a good third of these breaks: \"""",
"""        r"Under the drift of this preset the line detector finds three in ten of these breaks: \""""),
("""    assert 1 / 3 < under_the_drift / without_it < 0.4 and under_the_drift < 0.58""",
"""    assert 0.27 < under_the_drift / without_it < 0.33 and under_the_drift < 0.58"""),
]

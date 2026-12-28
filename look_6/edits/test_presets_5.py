E = [
("""    assert in_the_median == 0.94
""",
"""    assert in_the_median == 0.92
"""),
("""        ("ridge_brightness_rel", "the brightness of its ridges varies {:.1f} times as much"),
    ):
        assert words.format(quotients[name, "deep"]) in said, name
    assert max(quotients, key=quotients.__getitem__) == ("gap_distance_p90_um", "deep")
    assert min(quotients, key=quotients.__getitem__) == ("ridge_brightness_rel", "deep")
""",
"""        (
            "ridge_brightness_rel",
            "the brightness of its ridges varies {:.1f} times as much, and so does the width of "
            "the superficial ones",
        ),
    ):
        assert words.format(quotients[name, "deep"]) in said, name
    assert max(quotients, key=quotients.__getitem__) == ("gap_distance_p90_um", "deep")
    least_of_them = ("ridge_fwhm_um", "superficial")
    assert min(quotients, key=quotients.__getitem__) == least_of_them
    of_the_two = (quotients[least_of_them], quotients["ridge_brightness_rel", "deep"])
    assert len({f"{quotient:.1f}" for quotient in of_the_two}) == 1
"""),
]

E = [
(
'''    slabs both spreads are known and what the one is over the other in the median, which the
    evidence of the spreads says; the greatest and the least of these quotients that the text
    names; how much of the dark ground closed cells hold, which the preset does not claim to be
    like a real picture; and which rows are not near by the rule of 7.1, two robust standard
    deviations or a tenth of the real median. The rows are those that 7.8 has."""
''',
'''    slabs both spreads are known and what the one is over the other in the median, which the
    evidence of the spreads says; the greatest and the least of these quotients that the text
    names; how much of the dark ground closed cells hold, which the preset does not claim to be
    like a real picture; which rows are not near by the rule of 7.1, two robust standard
    deviations or a tenth of the real median, on the eyes of the fit and on the twelve others;
    and which are near by little. The rows are those that 7.8 has."""
''',
),
(
'''    assert shares
    of_the_fit, of_others, real, least, most = (int(share) for share in shares.groups())
    assert (of_the_fit, of_others) == (round(100 * closed[0]), round(100 * closed[1]))
    assert real == round(100 * closed[2])
    assert "The five published superficial pictures have 1, 2, 3, 4 and 8 %" in said
    assert (least, most) == (1, 8)

    def is_near(value: float, real: float, spread: float) -> bool:
        return abs(value - real) <= max(0.1 * abs(real), 2.0 * spread)

    not_near = [
        (name, slab)
        for name, slab, (of_the_fit, _, real, _, spread) in rows
        if not math.isnan(spread) and not is_near(of_the_fit, real, spread)
    ]
    assert sorted(not_near) == [
        ("density", "whole retina"),
        ("grey_mean_rel", "whole retina"),
        ("pair_correlation", "deep"),
        ("zone_black_share", "whole retina"),
    ]
    assert "At the border, as in 7.8, is the mean grey of the whole retina over V" in said
    # the closed cells are near on the eyes of the fit alone, by the spread of the real scans
    assert is_near(closed[0], closed[2], closed[4]) and not is_near(
        closed[1], closed[2], closed[4]
    )
    assert (
        "0.128 of the dark ground for 0.073, are near by the wide spread of the real" in said
    )
''',
'''    assert shares
    fewer, more, real, least, most = (int(share) for share in shares.groups())
    assert [fewer, more] == sorted(round(100 * share) for share in closed[:2])
    assert real == round(100 * closed[2])
    assert f"At equal length of line {fewer} to {more} % of its dark ground lies in" in said
    assert "The five published superficial pictures have 1, 2, 3, 4 and 8 %" in said
    assert (least, most) == (1, 8)

    # the two columns of the model: the eyes of the fit, and the twelve others
    of_both = {}
    for column in (0, 1):
        distances = {
            (name, slab): (abs(of[column] - of[2]) / of[4], abs(of[column] - of[2]) / of[2])
            for name, slab, of in rows
            if not math.isnan(of[4]) and of[2] != 0.0
        }
        # a median of 0 has no tenth: the one such row whose spread is known and not alike
        distances["zone_black_share", "whole retina"] = (
            next(
                of[column] / of[4]
                for name, slab, of in rows
                if (name, slab) == ("zone_black_share", "whole retina")
            ),
            math.inf,
        )
        of_both[column] = distances
    far = [
        {row for row, (spreads, share) in of_both[column].items() if min(spreads / 2, share * 10) > 1}
        for column in (0, 1)
    ]
    closed_cells, black = ("closed_share", "superficial"), ("zone_black_share", "whole retina")
    assert far[0] == {closed_cells, black}
    assert far[1] == {
        closed_cells,
        ("closed_share", "whole retina"),
        black,
        ("ends_per_mm", "whole retina"),
        ("spectrum_band_0_2", "whole retina"),
        ("spectrum_band_10_12.5", "whole retina"),
        ("spectrum_band_12.5_15", "whole retina"),
        ("largest_piece_share", "deep"),
        ("zone_area_mm2", "superficial"),
        ("zone_area_mm2", "whole retina"),
        ("gap_distance_p90_um", "deep"),
    }
    by_little = {
        row: spreads
        for row, (spreads, share) in of_both[0].items()
        if share > 0.1 and 1.75 < spreads <= 2.0
    }
    assert set(by_little) == {
        ("density", "whole retina"),
        ("grey_mean_rel", "whole retina"),
        ("ridge_brightness_rel", "whole retina"),
        ("ring_black_share", "superficial"),
    }
    assert (
        f"Four rows are near by little, {min(by_little.values()):.1f} to "
        f"{max(by_little.values()):.1f} standard deviations off" in said
    )
    # and the numbers of the text are those of the table
    table = {(name, slab): of for name, slab, of in rows}
    for words, *of_the_table in (
        (
            "Closed cells hold {:.3f} of the dark ground of the superficial slab, for {:.3f} in",
            (*closed_cells, 0),
            (*closed_cells, 2),
        ),
        (
            "In the slab of the whole retina {:.3f} of the background of the dark middle is",
            (*black, 0),
        ),
        (
            "is vessel by the fixed rule ({:.3f} for {:.3f})",
            ("density", "whole retina", 0),
            ("density", "whole retina", 2),
        ),
        (
            "its mean grey over V ({:.3f} for {:.3f})",
            ("grey_mean_rel", "whole retina", 0),
            ("grey_mean_rel", "whole retina", 2),
        ),
        (
            "capillary ridges over V ({:.2f} for {:.2f})",
            ("ridge_brightness_rel", "whole retina", 0),
            ("ridge_brightness_rel", "whole retina", 2),
        ),
        (
            "the ring about the dark middle ({:.3f} for {:.3f})",
            ("ring_black_share", "superficial", 0),
            ("ring_black_share", "superficial", 2),
        ),
        (
            "On the twelve other eyes closed cells hold {:.3f} of the dark ground of the "
            "superficial picture and {:.3f} of that of the whole retina, for {:.3f} and {:.3f}",
            (*closed_cells, 1),
            ("closed_share", "whole retina", 1),
            (*closed_cells, 2),
            ("closed_share", "whole retina", 2),
        ),
        (
            "the lines have fewer free ends, {:.1f} a mm for {:.1f}",
            ("ends_per_mm", "whole retina", 1),
            ("ends_per_mm", "whole retina", 2),
        ),
        (
            "{:.3f} of it below 2 cycles per mm, for {:.3f}",
            ("spectrum_band_0_2", "whole retina", 1),
            ("spectrum_band_0_2", "whole retina", 2),
        ),
        (
            "{:.3f} and {:.3f} in the bands from 10 and from 12.5 cycles, for {:.3f} and {:.3f}",
            ("spectrum_band_10_12.5", "whole retina", 1),
            ("spectrum_band_12.5_15", "whole retina", 1),
            ("spectrum_band_10_12.5", "whole retina", 2),
            ("spectrum_band_12.5_15", "whole retina", 2),
        ),
        (
            "the largest connected piece has {:.3f} of the length of the lines, for {:.3f}",
            ("largest_piece_share", "deep", 1),
            ("largest_piece_share", "deep", 2),
        ),
        (
            "its area, {:.2f} mm2 for {:.2f}",
            ("zone_area_mm2", "superficial", 1),
            ("zone_area_mm2", "superficial", 2),
        ),
        (
            "{:.0f} um for {:.0f} in the deep slab and {:.0f} for {:.0f} in the superficial one",
            ("gap_distance_p90_um", "deep", 1),
            ("gap_distance_p90_um", "deep", 2),
            ("gap_distance_p90_um", "superficial", 1),
            ("gap_distance_p90_um", "superficial", 2),
        ),
    ):
        numbers = [table[name, slab][column] for name, slab, column in of_the_table]
        assert words.format(*numbers) in said, words
    assert table["zone_black_share", "whole retina"][0] == pytest.approx(
        table["zone_black_share", "whole retina"][1], abs=0.002
    )
    assert "as much of the dark middle is black as on the eyes of the fit" in said
''',
),
]

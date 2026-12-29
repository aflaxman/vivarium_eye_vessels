E = [
(
'''# before three of them were moved into a module of their own and before a preset could
# have the eighteen forms that are off in these six, and of the two others as their numbers
''',
'''# before three of them were moved into a module of their own and before a preset could
# have the twenty-one forms that are off in these six, and of the two others as their numbers
'''),
(
'''    "plex_3mm_matched": "bd853b171e893981b6f701e04f89a46019c0a762f0d38915ac178c94a3ae5010",
''',
'''    "plex_3mm_matched": "b13714af3c19f4d0f2c7f09bfe594fb57f614095ea80f8d4200ccc78f64f4195",
'''),
(
'''    def at_its_place(place: str, number: float) -> bool:
        if place in randomise.PARAMS:
            return same(float(randomise.PARAMS[place]), number)
        return any(
            same(held, number) for other in others for held in numbers_in(at(other, place))
        )
''',
'''    def at_its_place(place: str, number: float) -> bool:
        if place in randomise.PARAMS:
            return same(float(randomise.PARAMS[place]), number)
        # the two zones of the noise have the same fields, and a search reads the name
        # of a field, not the zone before it
        inner, outer = (re.sub(r"^noise\\.[01]\\.", f"noise.{of}.", place) for of in (0, 1))
        return any(
            same(held, number)
            for other in others
            for one in {inner, outer}
            for held in numbers_in(at(other, one))
        )
'''),
(
'''    for it only beside the name of its preset. A number that one of the other presets
    holds at the same place is that preset's as well: it is a copy where the
    name of a preset under the notice and the name of the field both stand with it. So
    is a rounding, unless it is still told apart by its digits."""
''',
'''    for it only beside the name of its preset. A number that one of the other presets
    holds at the same place, or at the same field of the other zone of its noise, is
    that preset's as well: it is a copy where the name of a preset under the notice and
    the name of the field both stand with it. So is a rounding, unless it is still told
    apart by its digits."""
'''),
(
'''    of one digit, a whole number or a number that one of the other presets holds at
    the same place, where it stands beside the name of its preset and its field is
    said in other words than those of its name (so many per cent of the events with a
''',
'''    of one digit, a whole number or a number that one of the other presets holds at
    the same place (of the noise, in either zone), where it stands beside the name of
    its preset and its field is
    said in other words than those of its name (so many per cent of the events with a
'''),
]

E = [
(
'''    if uneven:
        lines += [
            *_wrapped(
                "Not every small vessel gives the whole of its signal (`uneven` of "
''',
'''
    def by_its_own(greys: Sequence[str]) -> str:
        """What is said of a grey that goes by what the slab shows of its own, of the presets
        with such a grey whose ``removal_near`` is on."""
        near = [name for name in greys if name in with_near]
        if not near:
            return ""
        return (
            f"In a picture of {_joined(near)} it is fainter where the slab shows little flow "
            "of its own, as in the dark middle of a deep slab (`removal_near`). "
        )

    if uneven:
        lines += [
            *_wrapped(
                "Not every small vessel gives the whole of its signal (`uneven` of "
''',
),
(
'''                "elsewhere. "
                + (
                    f"In a picture of {_joined(with_near)} it is fainter where the slab shows "
                    "little flow of its own, as in the dark middle of a deep slab "
                    "(`removal_near`). "
                    if with_near
                    else ""
                )
                + "Where the grey of one scan lies is in no file of this data set, and the "
                "picture before the removal (`raw/<slab>/`) has none."
''',
'''                f"elsewhere. {by_its_own(with_a_grey)}Where the grey of one scan lies is in no "
                "file of this data set, and the picture before the removal (`raw/<slab>/`) "
                "has none."
''',
),
(
'''                "under them. It stands for the haze that published deep pictures show under a "
                "bright superficial picture, and says nothing of its cause. It is no vessel, "
                "and no label marks it. The picture before the removal (`raw/<slab>/`) has none."
''',
'''                f"under them. {by_its_own(with_a_haze)}It stands for the haze that published "
                "deep pictures show under a bright superficial picture, and says nothing of its "
                "cause. It is no vessel, and no label marks it. The picture before the removal "
                "(`raw/<slab>/`) has none."
''',
),
(
'''            "its kind. Where one of the last twenty-one forms is off, its numbers have no entry."
''',
'''            "its kind. Where one of the last twenty-one forms is off, its numbers have no "
            "entry."
''',
),
]

E = [
(
'''    Gaps,
    Preset,
    SlabRule,
    digest,
    forms_of,
''',
'''    Gaps,
    Preset,
    SlabRule,
    Uneven,
    Veil,
    digest,
    forms_of,
'''),
(
'''_OF_READERS = "four AI vision models put versions of the "
''',
'''_OF_READERS = " AI vision models put versions of the "
'''),
(
'''def _gaps(base: Gaps | None, value: Any) -> tuple[Gaps | None, list[str]]:
    """The gaps of a preset as a params file gives them, with the places of the numbers
    that were replaced: some fields of the gaps that the preset has, every field of a
    Gaps for a preset that has none, or null for a preset without gaps."""
    fields = [entry.name for entry in dataclasses.fields(Gaps)]
    if value is None:
        return None, ["gaps"] if base is None else [f"gaps.{field}" for field in fields]
    if base is not None:
        return _replaced(base, value, "gaps")
    if not isinstance(value, Mapping) or sorted(value) != sorted(fields):
        raise ValueError(
            f"'gaps' of a preset that has none takes the fields of a Gaps, {fields}, each "
            f"with its value, or null; got {value!r}."
        )
    return Gaps(**value), [f"gaps.{field}" for field in fields]
''',
'''# The forms that are a record of their own, which a preset may have or not have.
_RECORDS_OF_A_FORM: dict[str, type[Gaps] | type[Uneven] | type[Veil]] = {
    "gaps": Gaps,
    "uneven": Uneven,
    "veil": Veil,
}


def _record_of_a_form(
    form: str, base: Gaps | Uneven | Veil | None, value: Any
) -> tuple[Gaps | Uneven | Veil | None, list[str]]:
    """The record of a form (``_RECORDS_OF_A_FORM``) as a params file gives it, with the
    places of the numbers that were replaced: some fields of the one that the preset has,
    every field for a preset that has none, or null for a preset without it."""
    kind = _RECORDS_OF_A_FORM[form]
    fields = [entry.name for entry in dataclasses.fields(kind)]
    if value is None:
        return None, [form] if base is None else [f"{form}.{field}" for field in fields]
    if base is not None:
        return _replaced(base, value, form)
    if not isinstance(value, Mapping) or sorted(value) != sorted(fields):
        a_kind = f"{'an' if kind.__name__[0] in 'AEIOU' else 'a'} {kind.__name__}"
        raise ValueError(
            f"{form!r} of a preset that has none takes the fields of {a_kind}, {fields}, "
            f"each with its value, or null; got {value!r}."
        )
    return kind(**value), [f"{form}.{field}" for field in fields]
'''),
(
'''        elif field == "gaps":
            given[field], replaced = _gaps(base.gaps, value)
''',
'''        elif field in _RECORDS_OF_A_FORM:
            given[field], replaced = _record_of_a_form(field, getattr(base, field), value)
'''),
(
'''    "noise_beside_flow",
    "removal_haze",
    "foot_grey",
)


def _removes(of_device: Mapping[str, Any]) -> bool:
''',
'''    "noise_beside_flow",
    "removal_haze",
    "foot_grey",
    "veil",
)


def _removes(of_device: Mapping[str, Any]) -> bool:
'''),
(
'''    """Whether a preset has one of the forms of ``_OF_A_REMOVAL`` on: with a level or a
    share above 0."""
    value = of_device["forms"][form]
    if form == "removal_noise":
        return max(value) > 0
''',
'''    """Whether a preset has one of the forms of ``_OF_A_REMOVAL`` on: with a level or a
    share above 0, or with the record of its numbers."""
    value = of_device["forms"][form]
    if form == "veil":
        return value is not None
    if form == "removal_noise":
        return max(value) > 0
'''),
(
'''    """The eighteen forms that are off unless a preset has them, as far as the forms of a
    preset have them on: each with its numbers, in the words of a README."""
''',
'''    """The twenty-one forms that are off unless a preset has them, as far as the forms of a
    preset have them on: each with its numbers, in the words of a README."""
'''),
(
'''    if forms["gaps"] is not None:
        numbers = [f"`{name}` {_shown(value)}" for name, value in forms["gaps"].items()]
        on.append(f"`gaps` with {_joined(numbers, mark='')}")
    if forms["drift_um"] > 0:
''',
'''    for form in _RECORDS_OF_A_FORM:
        if forms[form] is not None:
            numbers = [
                f"`{name}` "
                + (
                    " and ".join(map(_shown, value))
                    if isinstance(value, (list, tuple))
                    else _shown(value)
                )
                for name, value in forms[form].items()
            ]
            on.append(f"`{form}` with {_joined(numbers, mark='')}")
    if forms["speckle_rule"] != "chain":
        on.append(f"`speckle_rule` = {_shown(forms['speckle_rule'])}")
    if forms["drift_um"] > 0:
'''),
(
'''            "Eighteen more forms are rules that are off unless a preset has them, the last of "
''',
'''            "Twenty-one more forms are rules that are off unless a preset has them, the last of "
'''),
(
'''    with_a_loss, with_a_grey, with_near, with_a_noise, with_a_rise, with_a_haze, with_feet = (
        [
            name
            for name, of_device in settings["presets"].items()
            if _on(of_device, form) and _removes(of_device)
        ]
        for form in (
            "removal_loss",
            "removal_grey",
            "removal_near",
            "removal_noise",
            "noise_beside_flow",
            "removal_haze",
            "foot_grey",
        )
    )
''',
'''    uneven = [
        name
        for name, of_device in settings["presets"].items()
        if of_device["forms"]["uneven"] is not None
    ]
    (
        with_a_loss,
        with_a_grey,
        with_near,
        with_a_noise,
        with_a_rise,
        with_a_haze,
        with_feet,
        with_a_veil,
    ) = (
        [
            name
            for name, of_device in settings["presets"].items()
            if _on(of_device, form) and _removes(of_device)
        ]
        for form in _OF_A_REMOVAL
        if form != "removal_background"
    )
    if uneven:
        lines += [
            *_wrapped(
                "Not every small vessel gives the whole of its signal (`uneven` of "
                f"{_joined(uneven)}): every capillary of the two deeper beds, and every small "
                "venule of the deepest one, has a share of its own, which changes slowly along "
                "the vessel, so that some of them are bright and others beside them faint. The "
                "share is fixed in the tissue of an eye, so every scan of an eye has the same "
                "one, and it says nothing of the blood in a vessel: it stands for what makes "
                "the fine vessels of published pictures differ in brightness, and which cause "
                "that has is not known. The labels go by what is left of the signal: a vessel "
                "that is too faint to stand above the noise is not in `visible_<slab>`. No file "
                "of this data set has the shares, and the network and the truth in depth know "
                "nothing of them."
            ),
            "",
        ]
'''),
(
'''    for name, form, was, value in changed:
        lines += [
            *_wrapped(
                f"**The preset `{name}` of this data set holds `{form}` = {value!r}, "
''',
'''    if with_a_veil:
        lines += [
            *_wrapped(
                "Such a slab has a faint grey ground in patches too, where it holds vessels of "
                f"its own (`veil` of {_joined(with_a_veil)}), under its vessels and between "
                "them alike and with a fine grain. The patches are fixed in the tissue of an "
                "eye, and the grain is of the scan. It stands for the patches of haze that "
                "published deep pictures show, and says nothing of their cause. It is no "
                "vessel, and no label marks it. The picture before the removal (`raw/<slab>/`) "
                "has none."
            ),
            "",
        ]
    for name, form, was, value in changed:
        lines += [
            *_wrapped(
                f"**The preset `{name}` of this data set holds `{form}` = {value!r}, "
'''),
(
'''            "its kind. Where one of the last eighteen forms is off, its numbers have no entry."
''',
'''            "its kind. Where one of the last twenty-one forms is off, its numbers have no entry."
'''),
]

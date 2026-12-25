exec(open("/dev/shm/look2/feet_code1.py").read().split('edit("scene.py",[')[0])
edit("__init__.py",[
('''  is changed alone. Seven more forms are off unless a preset has them, and only
''','''  is changed alone. Eight more forms are off unless a preset has them, and only
'''),
('''  those of the display (``removal_background``), a local background of the picture held at a
  level (``background_most`` of a ``Display``), a second background over a wider reach
''','''  those of the display (``removal_background``), a soft grey of such a slab about the feet
  of the venules that rise from it (``foot_grey``), a local background of the picture held at
  a level (``background_most`` of a ``Display``), a second background over a wider reach
'''),
('''  these seven that is off leaves every array as it is, and has no evidence. ``FORMS`` is
''','''  these eight that is off leaves every array as it is, and has no evidence. ``FORMS`` is
'''),
('''  every slab of its flow, its tail and its static noise, raises the bright lines, and
  displays and exports the pictures (``processed``, ``white_of_shot``, ``grey_levels``,
  ``exported``). It returns a ``Shot``: the exported picture of every slab that was
''','''  every slab of its flow, its tail and its static noise, raises the bright lines, and
  displays and exports the pictures (``processed``, which lays the grey of a ``foot_grey``
  on, ``white_of_shot``, ``grey_levels``, ``exported``). It returns a ``Shot``: the exported picture of every slab that was
'''),
('''  and ``grey_of_removal`` the grey that is added to the slab under a preset with
  ``removal_grey``, by the same.
''','''  and ``grey_of_removal`` the grey that is added to the slab under a preset with
  ``removal_grey``, by the same. ``grey_at_feet`` is the soft grey of a preset with
  ``foot_grey`` about the places at which venules rise from the slab (``Slab.feet``).
'''),
])
edit("dataset.py",[
('''    """The seven forms that are off unless a preset has them, as far as the forms of a
''','''    """The eight forms that are off unless a preset has them, as far as the forms of a
'''),
('''        on.append(f"`removal_background` = {_shown(share)} over {_shown(sigma_um)} um")
''','''        on.append(f"`removal_background` = {_shown(share)} over {_shown(sigma_um)} um")
    level, sigma_um = forms["foot_grey"]
    if level > 0:
        on.append(f"`foot_grey` = {_shown(level)} V over {_shown(sigma_um)} um")
'''),
('''            "Seven more forms are rules that are off unless a preset has them, the first two "
''','''            "Eight more forms are rules that are off unless a preset has them, the first two "
'''),
('''    with_a_loss, with_a_grey = (
        [
            name
            for name, of_device in settings["presets"].items()
            if of_device["forms"][form] > 0
        ]
        for form in ("removal_loss", "removal_grey")
    )
''','''    with_a_loss, with_a_grey, with_feet = (
        [
            name
            for name, of_device in settings["presets"].items()
            if np.ravel(of_device["forms"][form])[0] > 0
        ]
        for form in ("removal_loss", "removal_grey", "foot_grey")
    )
'''),
('''                "in no file of this data set, and the picture before the removal "
                "(`raw/<slab>/`) has none."
            ),
            "",
        ]
    for name, form, was, value in changed:
''','''                "in no file of this data set, and the picture before the removal "
                "(`raw/<slab>/`) has none."
            ),
            "",
        ]
    if with_feet:
        lines += [
            *_wrapped(
                "The soft grey of a slab without its projections about the feet of its "
                f"venules (`foot_grey` of {_joined(with_feet)}) lies where the venules that "
                "drain a bed rise from it, under its vessels and between them alike. It "
                "stands for the haze that published pictures show where deep capillaries "
                "gather, and says nothing of its cause. It is no vessel, and no label marks "
                "it. The picture before the removal (`raw/<slab>/`) has none."
            ),
            "",
        ]
    for name, form, was, value in changed:
'''),
('''            "its kind. Where one of the last seven forms is off, its numbers have no entry."
''','''            "its kind. Where one of the last eight forms is off, its numbers have no entry."
'''),
])

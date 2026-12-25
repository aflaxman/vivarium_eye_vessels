import re
R="src/vivarium_eye_vessels/octa/"
def change(f,pairs):
    t=open(R+f).read()
    for old,new in pairs:
        assert t.count(old)==1,(f,t.count(old),old[:90]); t=t.replace(old,new)
    open(R+f,"w").write(t)
change("presets.py",[
('''were matched to published pictures and with seven forms that the six others do not hold
''','''were matched to published pictures and with eight forms that the six others do not hold
'''),
('''Seven more forms are fields with a default at which their rule is off. No preset holds
one of them but ``plex_3mm_matched``, which has all seven on:
''','''Eight more forms are fields with a default at which their rule is off. No preset holds
one of them but ``plex_3mm_matched``, which has all eight on:
'''),
('''- ``removal_grey``, a level in V, with ``removal_grey_power`` and ``removal_grey_um``: at
  the same places the removal leaves so much of a grey, under the vessels of the slab and
  between them alike, sharp or, with a length above 0, as a soft veil;
''','''- ``removal_grey``, a level in V, with ``removal_grey_power``: at the same places the
  removal leaves so much of a grey, under the vessels of the slab and between them alike;
- ``removal_veil``, a level in V, with ``removal_veil_power`` and the length
  ``removal_veil_um``: a second grey about the widest of the vessels above, spread to a soft
  veil that no background takes away;
'''),
('''``plex_3mm`` with some of its numbers set anew and with the seven forms above. The
''','''``plex_3mm`` with some of its numbers set anew and with the eight forms above. The
'''),
('''    "removal_grey_um",
    "removal_background",
    "drift_um",
''','''    "removal_veil_um",
    "removal_background",
    "drift_um",
'''),
('''    "removal_grey": (0.0, 1.0),
    "left": (0.0, 1.0),
''','''    "removal_grey": (0.0, 1.0),
    "removal_veil": (0.0, 1.0),
    "left": (0.0, 1.0),
'''),
('''_ABOVE_0 = ("looks", "power", "soft", "removal_loss_power", "removal_grey_power")
''','''_ABOVE_0 = (
    "looks",
    "power",
    "soft",
    "removal_loss_power",
    "removal_grey_power",
    "removal_veil_power",
)
'''),
('''    Four forms stand last, each off unless it is given.''','''    Five forms stand last, each off unless it is given.'''),
('''    which it goes. ``removal_grey_um`` is the sigma, um, of a Gaussian that spreads the
    grey: with it above 0 the grey is a veil along the wide vessels above, which is laid
    on once the slab has lost its background (0, the default: the grey is as sharp as the
    vessel above, and the slab has it before it loses its background). A loss and a grey
    outside 0 to 1 and a power that is not above 0 are refused; a power and a length
    beside a 0 are not read. ``removal_background`` is a share and a sigma
''','''    which it goes. ``removal_veil`` is the level, in V, of a second grey, which goes by a
    with the power ``removal_veil_power``, is spread by a Gaussian of the sigma
    ``removal_veil_um``, um, and is laid on such a slab once it has lost its background: a
    soft veil along the widest vessels above (0, the default: none). A loss, a grey and a
    veil outside 0 to 1 and a power that is not above 0 are refused; a power and a length
    beside a 0 are not read. ``removal_background`` is a share and a sigma
'''),
('''    removal_grey_um: float = 0.0
    removal_background: tuple[float, float] = (0.0, 0.0)
''','''    removal_veil: float = 0.0
    removal_veil_power: float = 1.0
    removal_veil_um: float = 0.0
    removal_background: tuple[float, float] = (0.0, 0.0)
'''),
('''    "removal_grey_um": Form(
        "removal_grey_um",
        "is the length in um by which that grey is spread to a soft veil, which no "
        "background takes away (0: it is as sharp as the vessel above)",
        0.0,
    ),
''','''    "removal_veil": Form(
        "removal_veil",
        "is the level in V of a second grey, a soft veil about the widest vessels above such "
        "a slab, which no background takes away",
        0.0,
    ),
    "removal_veil_power": Form(
        "removal_veil_power",
        "is the power with which that veil goes by the brightness of the vessel above",
        1.0,
    ),
    "removal_veil_um": Form(
        "removal_veil_um", "is the length in um over which that veil is spread", 0.0
    ),
'''),
])
change("compose.py",[
('''With ``removal_grey_um`` above 0 the grey is spread by a Gaussian of that sigma, and is a
soft veil along the wide vessels above. A local background would take most of a veil away
again, and the veils of published pictures lie on slabs that have lost theirs: so whoever
composes a picture lays it on when the background is taken.
''','''``removal_veil`` is a second grey by the same rule, spread by a Gaussian of the sigma
``removal_veil_um``: a soft veil along the widest vessels above. A local background would
take most of a veil away again, and the veils of published pictures lie on slabs that have
lost theirs: so whoever composes a picture lays it on when the background is taken.
'''),
('''    ``above`` and ``unit`` are those of :func:`lost_to_removal`, ``grey`` is the
    ``removal_grey`` of the preset, 0 to 1, and ``power`` its ``removal_grey_power``, above
    0. With ``sigma_px`` above 0 the grey is spread by a Gaussian of so many pixels of the
    map. Whoever composes a picture adds the grey, times the unit, to the slab that
    :func:`composed` gives, or lays it on once the background of that is taken where it is
    spread, and adds it to nothing else: the slab before the removal has none.
''','''    ``above`` and ``unit`` are those of :func:`lost_to_removal`, ``grey`` is the
    ``removal_grey`` of the preset, 0 to 1, and ``power`` its ``removal_grey_power``, above
    0; or they are its ``removal_veil`` and ``removal_veil_power``, and ``sigma_px`` is the
    sigma, in pixels of the map, of the Gaussian that spreads it. Whoever composes a picture
    adds the grey, times the unit, to the slab that :func:`composed` gives, and lays the veil
    on once that has lost its background, and gives either to nothing else: the slab before
    the removal has none.
'''),
])
change("acquire.py",[
('''  removal, and not in a scan whose tails are off. With ``removal_grey_um`` above 0 it is a
  veil, spread by a Gaussian and laid on when the display has taken its backgrounds.
''','''  removal, and not in a scan whose tails are off. A preset with ``removal_veil`` has a
  second one by the same rule, spread by a Gaussian to a soft veil about the widest
  vessels above, which is laid on when the display has taken its backgrounds.
'''),
('''**The forms.** Seven of the things above are forms of a preset that are off unless it has
''','''**The forms.** Eight of the things above are forms of a preset that are off unless it has
'''),
('''the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_background``, and
''','''the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_veil``,
``removal_background``, and
'''),
('''    ``removal_loss_power``, ``removal_grey``, ``removal_grey_power``, ``removal_grey_um``
    and ``removal_background``); the ``seed``;
''','''    ``removal_loss_power``, ``removal_grey``, ``removal_grey_power``, ``removal_veil``,
    ``removal_veil_power``, ``removal_veil_um`` and ``removal_background``); the ``seed``;
'''),
('''    such a slab under a preset with ``removal_grey``, and is empty in any other. A grey that
    is a veil is laid on after the backgrounds of the display and is not in ``linear``.
''','''    such a slab under a preset with ``removal_grey``, and is empty in any other. The veil of
    a preset with ``removal_veil`` is laid on after the backgrounds of the display: it is in
    ``images`` and in no other map of a shot.
'''),
('''        fits = background[0] >= 0 and 0 <= background[1] <= _MOST_SIGMA_PX * pitch_um
        takes = f"an amount of 0 or more and a sigma of {widest} of the picture"
        fields.append((place, background, fits, takes))
''','''        fits = background[0] >= 0 and 0 <= background[1] <= _MOST_SIGMA_PX * pitch_um
        takes = f"an amount of 0 or more and a sigma of {widest} of the picture"
        fields.append((place, background, fits, takes))
    fields.append(
        (
            "removal_veil_um",
            preset.removal_veil_um,
            preset.removal_veil_um * FINE_PER_A_SCAN <= _MOST_SIGMA_PX * pitch_um,
            f"a sigma of {widest} of the fine grid",
        )
    )
'''),
('''    acts = preset.removal_loss > 0 or preset.removal_grey > 0
''','''    acts = max(preset.removal_loss, preset.removal_grey, preset.removal_veil) > 0
'''),
('''    lost, grey_left = {}, {}
    for name, of_volumes in vessels_above.items():
''','''    lost, grey_left, veils = {}, {}, {}
    for name, of_volumes in vessels_above.items():
'''),
('''            grey_left[name] = compose.grey_of_removal(
                shown_above,
                preset.removal_grey,
                unit,
                preset.removal_grey_power,
                preset.removal_grey_um / grid.pitch_um,
            )
''','''            grey_left[name] = compose.grey_of_removal(
                shown_above, preset.removal_grey, unit, preset.removal_grey_power
            )
        if preset.removal_veil > 0:
            veils[name] = acquisition.display_gain * compose.grey_of_removal(
                shown_above,
                preset.removal_veil,
                unit,
                preset.removal_veil_power,
                preset.removal_veil_um / grid.pitch_um,
            )
'''),
('''        if name in grey_left and preset.removal_grey_um == 0:
''','''        if name in grey_left:
'''),
('''    veils = {}
    if preset.removal_grey_um > 0:
        veils = {name: acquisition.display_gain * grey for name, grey in grey_left.items()}
''',''''''),
])
change("labels.py",[
('''            if preset.removal_grey > 0 and np.any(weight > 0):
                grey = compose.grey_of_removal(
                    above,
                    preset.removal_grey,
                    1.0,
                    preset.removal_grey_power,
                    preset.removal_grey_um * FINE_PER_A_SCAN / scan.scene.grid.pitch_um,
                )
''','''            if preset.removal_grey > 0 and np.any(weight > 0):
                grey = compose.grey_of_removal(
                    above, preset.removal_grey, 1.0, preset.removal_grey_power
                )
            if preset.removal_veil > 0 and np.any(weight > 0):
                veil = compose.grey_of_removal(
                    above,
                    preset.removal_veil,
                    1.0,
                    preset.removal_veil_power,
                    preset.removal_veil_um * FINE_PER_A_SCAN / scan.scene.grid.pitch_um,
                )
                grey = veil if grey is None else grey + veil
'''),
])
change("dataset.py",[
('''    """The seven forms that are off unless a preset has them, as far as the forms of a
    preset have them on: each with its numbers, in the words of a README."""
    on = []
    for form, unit in (("removal_loss", ""), ("removal_grey", " V")):
''','''    """The eight forms that are off unless a preset has them, as far as the forms of a
    preset have them on: each with its numbers, in the words of a README."""
    on = []
    for form, unit in (("removal_loss", ""), ("removal_grey", " V"), ("removal_veil", " V")):
'''),
('''            if form == "removal_grey" and forms["removal_grey_um"] > 0:
                text += f", spread over {_shown(forms['removal_grey_um'])} um"
''','''            if form == "removal_veil":
                text += f", spread over {_shown(forms['removal_veil_um'])} um"
'''),
('''            "Seven more forms are rules that are off unless a preset has them. The first of "
            "them, what the removal of projections takes from a slab, has two numbers; the "
            "second, the grey that it leaves there, and the last, the drift of the eye, have "
            f"three each. {said(OFF_BY_DEFAULT)}."
''','''            "Eight more forms are rules that are off unless a preset has them. The first two "
            "of them, what the removal of projections takes from a slab and the grey that it "
            "leaves there, have two numbers each; the third, the veil about the widest "
            "vessels above, and the last, the drift of the eye, have three each. "
            f"{said(OFF_BY_DEFAULT)}."
'''),
('''            "its kind. Where one of the last seven forms is off, its numbers have no entry."
''','''            "its kind. Where one of the last eight forms is off, its numbers have no entry."
'''),
])
t=open(R+"__init__.py").read()
i=t.index("  is changed alone. Seven more forms are off unless a preset has them, and only\n"); j=t.index("  before it (``drift_um``, ``drift_even`` and ``drift_back`` of a ``Motion``).",i)
t=t[:i]+'''  is changed alone. Eight more forms are off unless a preset has them, and only
  ``plex_3mm_matched`` has: a share of itself that a slab loses to the removal of
  projections where a vessel lies above it (``removal_loss``, with
  ``removal_loss_power``), a grey that the removal leaves there (``removal_grey``, with
  ``removal_grey_power``), a soft veil about the widest vessels above (``removal_veil``,
  with ``removal_veil_power`` and ``removal_veil_um``), a background of its own that such a
  slab loses in the place of those of the display (``removal_background``), a local
  background of the picture held at a level (``background_most`` of a ``Display``), a second
  background over a wider reach (``background_wide``), the gaps of thin vessels in which no
  red cell passed (a record ``Gaps``) and a drift of the eye, which lays every B-scan a
  little aside of the one
'''+t[j:]
old="  these seven that is off leaves every array as it is, and has no evidence."; assert t.count(old)==1; t=t.replace(old,"  these eight that is off leaves every array as it is, and has no evidence."); open(R+"__init__.py","w").write(t)

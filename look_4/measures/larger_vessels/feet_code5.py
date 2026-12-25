exec(open("/dev/shm/look2/feet_code1.py").read().split('edit("scene.py",[')[0])
edit("acquire.py",[
('''the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_background``,
``foot_grey``, and
``background_most`` and ``background_wide`` of the display. A form that is off leaves every
array as it is, to the last bit. ``record["forms"]`` says which of them the pictures of a
shot were made with.
''','''the motion), ``gaps``, ``removal_loss``, ``removal_grey``, ``removal_background``,
``foot_grey``, and ``background_most`` and ``background_wide`` of the display. A form that
is off leaves every array as it is, to the last bit. ``record["forms"]`` says which of them
the pictures of a shot were made with.
'''),
('''    ``removal_loss_power``, ``removal_grey``, ``removal_grey_power`` and
    ``removal_background``); the ``seed``;
''','''    ``removal_loss_power``, ``removal_grey``, ``removal_grey_power``,
    ``removal_background`` and ``foot_grey``); the ``seed``;
'''),
])
edit("presets.py",[
('''Seven more forms are fields with a default at which their rule is off. No preset holds
one of them but ``plex_3mm_matched``, which has all seven on:
''','''Eight more forms are fields with a default at which their rule is off. No preset holds
one of them but ``plex_3mm_matched``, which has all eight on:
'''),
('''  from which the device removes projections loses in the place of those that the display
  takes from every slab;
''','''  from which the device removes projections loses in the place of those that the display
  takes from every slab;
- ``foot_grey``, a level in V and a length in um: where the venules that drain a bed rise
  from a slab from which the device removes projections, that slab has a soft grey;
'''),
('''    "removal_background",
    "drift_um",
)
''','''    "removal_background",
    "foot_grey",
    "drift_um",
)
'''),
('''    it loses those two, as every slab does). Three more forms are fields of the records
''','''    it loses those two, as every slab does). ``foot_grey`` is a level in V and a sigma in um:
    with a level above 0, which takes a sigma above 0, such a slab has a grey of that level
    about the foot of every venule that rises from it, under a Gaussian of that sigma (0 and
    0, the default: none). Three more forms are fields of the records
'''),
('''    Four forms stand last, each off unless it is given. ``gaps`` says where a thin
''','''    Five forms stand last, each off unless it is given. ``gaps`` says where a thin
'''),
('''    removal_background: tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        _settle(self)
''','''    removal_background: tuple[float, float] = (0.0, 0.0)
    foot_grey: tuple[float, float] = (0.0, 0.0)

    def __post_init__(self) -> None:
        _settle(self)
        if self.foot_grey[0] > 0 and self.foot_grey[1] == 0:
            raise ValueError(
                "Field 'foot_grey' of a Preset takes a sigma above 0 beside a level above "
                f"0; got {self.foot_grey!r}."
            )
'''),
('''        "every slab",
        (0.0, 0.0),
    ),
    "background_most": Form(
''','''        "every slab",
        (0.0, 0.0),
    ),
    "foot_grey": Form(
        "foot_grey",
        "is the level in V, and the sigma in um, of a soft grey that a slab from which the "
        "device removes projections has about the foot of every venule that rises from it",
        (0.0, 0.0),
    ),
    "background_most": Form(
'''),
('''    which a local background holds its picture, for the wide background, for that of a slab
    without its projections and for the step of a drift, and a number of the other forms
''','''    which a local background holds its picture, for the wide background, for that of a slab
    without its projections, for the grey about a foot and for the step of a drift, and a
    number of the other forms
'''),
('''``plex_3mm`` with some of its numbers set anew and with the seven forms above. The
''','''``plex_3mm`` with some of its numbers set anew and with the eight forms above. The
'''),
('''were matched to published pictures and with seven forms that the six others do not hold
''','''were matched to published pictures and with eight forms that the six others do not hold
'''),
])

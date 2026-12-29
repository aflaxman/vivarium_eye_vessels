E = [
('''- ``uneven``, a record of its own (:class:`Uneven`): every capillary of the two deeper beds
  and every small venule of the deepest bed gives a share of its signal that belongs to the
  vessel and changes slowly along it, so that some of them are bright and others beside them
  faint;
''', '''- ``uneven``, a record of its own (:class:`Uneven`): where they reach down into the slab
  ``deep``, the capillaries of the two deeper beds and the small venules of the deepest one
  give a share of their signal that belongs to the vessel and changes slowly along it, so
  that some of them are bright and others beside them faint;
'''),
('''    """How much of its signal every small vessel of the two deeper beds gives.

    The number belongs to the tissue: a vessel has it in every scan of an eye, whatever the
    speed of its blood. A capillary of the intermediate or of the deep bed gives at every
    place the share s + (1 - s) u^p of its signal, s and p being the two numbers of
    ``capillaries``, and a small venule of the deep bed the same with those of ``venules``.
    Every other vessel gives all of its own. u is a number from 0 to 1, each alike likely,
''', '''    """How much of its signal every small vessel gives that reaches down into the slab ``deep``.

    The number belongs to the tissue: a vessel has it in every scan of an eye, whatever the
    speed of its blood. A capillary of the intermediate or of the deep bed gives at every
    place the share s + (1 - s) u^p of its signal, s and p being the two numbers of
    ``capillaries``, and a small venule of the deep bed the same with those of ``venules``.
    Every other vessel gives all of its own, and so does each of these where the whole of its
    lumen lies above the slab ``deep`` of the preset, which a preset with this record has to
    have. u is a number from 0 to 1, each alike likely,
'''),
('''``uneven`` says how much of its signal every small vessel of the
    two deeper beds gives (:class:`Uneven`; None, the default: all of it), and ``veil`` is a
    faint grey ground in patches that such a slab has where it holds vessels of its own
    (:class:`Veil`; None, the default: none).''', '''``uneven`` says how much of its signal every small vessel
    gives that reaches down into the slab ``deep`` (:class:`Uneven`; None, the default: all of
    it), and ``veil`` is a faint grey ground in patches that such a slab has where it holds
    vessels of its own (:class:`Veil`; None, the default: none).'''),
('''        "says how much of its signal every capillary of the two deeper beds and every small "
        "venule of the deepest bed gives: a share that belongs to the vessel, changes slowly "
        "along it and is the same in every scan",
''', '''        "says how much of its signal every capillary of the two deeper beds and every small "
        "venule of the deepest bed gives where it reaches down into the slab 'deep': a share "
        "that belongs to the vessel, changes slowly along it and is the same in every scan",
'''),
('''        "lumen differ in what they show is what pictures have; why they do was not measured. "
        f"{_by_eight_readers(_THE_SHARES)}"
    ),
''', '''        "lumen differ in what they show is what pictures have; why they do was not measured. "
        f"{_by_eight_readers(f'{_THE_SHARES}. {_WHOSE_THE_SHARES_ARE}')}"
    ),
'''),
('''_THE_GRAIN = (
    "0.6, 0.42 and a skew of 0.6 together came before''', '''_WHOSE_THE_SHARES_ARE = (
    "Deep pictures in which all that reaches down into the deep slab had such a share, the "
    "part of the intermediate bed that lies there as well, came before those in which the deep "
    "bed alone had one in 48 of 48 orders. In pictures of the superficial slab it is the other "
    "way: one brightness for the capillaries there came before such shares in 42 of 48, and "
    "before weaker ones, 0.5 with the power 1, in 36 of 48. So what lies above the deep slab "
    "gives all of its signal"
)
_THE_GRAIN = (
    "0.6, 0.42 and a skew of 0.6 together came before'''),
]

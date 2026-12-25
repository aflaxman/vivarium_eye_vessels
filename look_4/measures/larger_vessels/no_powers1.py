exec(open("/dev/shm/look2/feet_code9.py").read().split('O="src/vivarium_eye_vessels/octa/"')[0]); O="src/vivarium_eye_vessels/octa/"
edit(O+"compose.py",[
('''    lost = lost_to_removal(flow_above, loss, unit, preset.removal_loss_power)
''','''    lost = lost_to_removal(flow_above, loss, unit)
'''),
('''    made.linear + unit * grey_of_removal(flow_above, grey, unit, preset.removal_grey_power)
''','''    made.linear + unit * grey_of_removal(flow_above, grey, unit)
'''),
('''    1 - removal_loss x min(a, 1)^removal_loss_power        with a = A / V
''','''    1 - removal_loss x min(a, 1)        with a = A / V
'''),
('''picture are dimmer where the picture above it is bright, and by the whole
``removal_loss`` where that shows the plateau of a wide vessel, one V, or more. Under a
dimmer vessel it loses less: in proportion with ``removal_loss_power`` 1, the default,
and less than that with a greater power. The static noise loses nothing, so that the
''','''picture are dimmer where the picture above it is bright, and by the whole
``removal_loss`` where that shows the plateau of a wide vessel, one V, or more. Under a
dimmer vessel it loses less, in proportion. The static noise loses nothing, so that the
'''),
('''**What the removal leaves grey** (:func:`grey_of_removal`). Under a preset with
``removal_grey`` above 0 such a slab has a grey under the vessels above it. Once it is
composed, at every A-scan

    V x removal_grey x a^removal_grey_power

is added to it, with the same a. The grey lies under the vessels of the slab and between
them alike, so that the gaps between them are no longer dark there, and it is no flow and
no noise: it loses nothing, has no gain and is in no mask. It has the grain with which the
scan shows the vessels above, and is not held where these are brighter than V: so it is no
smooth band. With a great power it stands only where the vessel above is wide and bright.
The picture before the removal has none.
''','''**What the removal leaves grey** (:func:`grey_of_removal`). Under a preset with
``removal_grey`` above 0 such a slab has a grey under the vessels above it. Once it is
composed, at every A-scan

    V x removal_grey x a

is added to it, with the same a: a faint copy of what the scan shows of the vessels above.
It lies under the vessels of the slab and between them alike, so that the gaps between them
are no longer dark there, and it is no flow and no noise: it loses nothing, has no gain and
is in no mask. It has the grain with which the scan shows the vessels above, and is not held
where these are brighter than V, so that it is no smooth band. What is left of a tail
(``removal_residue``) is another thing: that has the grain of the tail, and is shown where it
is the largest of what a slab has. The picture before the removal has none of this grey.
'''),
('''def _by_the_vessels_above(shown: np.ndarray, power: float) -> np.ndarray:
    """What a scan shows of the vessels above a slab, ``shown`` in units of V, to the power
    ``power``. The power 1 changes no bit of what it is taken of."""
    if power == 1.0:
        return shown
    # in 64 bits, in which every power of a preset is a number, for a map of 32 as well
    return np.power(shown, np.float64(power)).astype(shown.dtype, copy=False)


def lost_to_removal(
    above: np.ndarray, loss: float, unit: float, power: float = 1.0
) -> np.ndarray:
    """The share of its own flow that a slab loses at every A-scan where the device removes
    projections from it: ``loss`` x min(``above`` / ``unit``, 1)^``power``.

    ``above`` is what a scan shows of the vessels above the slab at every A-scan, merged
    and smoothed as a flow is, ``loss`` the ``removal_loss`` of the preset, 0 to 1,
    ``unit`` the unit V of the scan and ``power`` the ``removal_loss_power``, above 0. The
    share is 0 where no vessel lies above, and never more than ``loss``, which it is from
    the plateau of a wide vessel on.
    """
    with np.errstate(under="ignore"):
        return loss * _by_the_vessels_above(np.minimum(above / unit, 1.0), power)


def grey_of_removal(
    above: np.ndarray, grey: float, unit: float, power: float = 1.0
) -> np.ndarray:
    """The grey that the removal of projections leaves in a slab at every A-scan, in units
    of V: ``grey`` x (``above`` / ``unit``)^``power``.

    ``above`` and ``unit`` are those of :func:`lost_to_removal`, ``grey`` is the
    ``removal_grey`` of the preset, 0 to 1, and ``power`` its ``removal_grey_power``, above
    0. Whoever composes a picture adds the grey, times the unit, to the slab that
    :func:`composed` gives, and to nothing else: the slab before the removal has none.
    """
    with np.errstate(under="ignore"):
        return grey * _by_the_vessels_above(above / unit, power)
''','''def lost_to_removal(above: np.ndarray, loss: float, unit: float) -> np.ndarray:
    """The share of its own flow that a slab loses at every A-scan where the device removes
    projections from it: ``loss`` x min(``above`` / ``unit``, 1).

    ``above`` is what a scan shows of the vessels above the slab at every A-scan, merged
    and smoothed as a flow is, ``loss`` the ``removal_loss`` of the preset, 0 to 1, and
    ``unit`` the unit V of the scan. The share is 0 where no vessel lies above, and never
    more than ``loss``, which it is from the plateau of a wide vessel on.
    """
    with np.errstate(under="ignore"):
        return loss * np.minimum(above / unit, 1.0)


def grey_of_removal(above: np.ndarray, grey: float, unit: float) -> np.ndarray:
    """The grey that the removal of projections leaves in a slab at every A-scan, in units
    of V: ``grey`` x ``above`` / ``unit``.

    ``above`` and ``unit`` are those of :func:`lost_to_removal`, and ``grey`` is the
    ``removal_grey`` of the preset, 0 to 1. Whoever composes a picture adds the grey, times
    the unit, to the slab that :func:`composed` gives, and to nothing else: the slab before
    the removal has none.
    """
    with np.errstate(under="ignore"):
        return grey * (above / unit)
'''),
])
edit(O+"acquire.py",[
('''            lost[name] = compose.lost_to_removal(
                shown_above, preset.removal_loss, unit, preset.removal_loss_power
            )
''','''            lost[name] = compose.lost_to_removal(shown_above, preset.removal_loss, unit)
'''),
('''            grey_left[name] = compose.grey_of_removal(
                shown_above, preset.removal_grey, unit, preset.removal_grey_power
            )
''','''            grey_left[name] = compose.grey_of_removal(shown_above, preset.removal_grey, unit)
'''),
('''  which the device removes projections, and which has a tail, loses a share of its flow
  and of its noise where the scan shows a vessel above it
''','''  which the device removes projections, and which has a tail, loses a share of its flow
  where the scan shows a vessel above it
'''),
('''    without them, ``drift_um``, ``drift_even``, ``drift_back``, ``removal_loss``,
    ``removal_loss_power``, ``removal_grey``, ``removal_grey_power``,
    ``removal_background`` and ``foot_grey``); the ``seed``;
''','''    without them, ``drift_um``, ``drift_even``, ``drift_back``, ``removal_loss``,
    ``removal_grey``, ``removal_background`` and ``foot_grey``); the ``seed``;
'''),
])
edit(O+"labels.py",[
('''    1 - ``removal_loss`` x min(a, 1)^``removal_loss_power``
''','''    1 - ``removal_loss`` x min(a, 1)
'''),
('''The label takes the share of the expected value for the
expected share. Scans lose less than that in the mean where the vessel above stands above
V at some A-scans and below it at others, as the plateau of a wide vessel does, and the
less the greater the power is.
''','''The label takes the share of the expected value for the
expected share. Scans lose less than that in the mean where the vessel above stands above
V at some A-scans and below it at others, as the plateau of a wide vessel does.
'''),
('''                left = 1.0 - compose.lost_to_removal(
                    above, preset.removal_loss, 1.0, preset.removal_loss_power
                )
''','''                left = 1.0 - compose.lost_to_removal(above, preset.removal_loss, 1.0)
'''),
('''                grey = compose.grey_of_removal(
                    above, preset.removal_grey, 1.0, preset.removal_grey_power
                )
''','''                grey = compose.grey_of_removal(above, preset.removal_grey, 1.0)
'''),
])
edit(O+"__init__.py",[
('''projections where a vessel lies above it (``removal_loss``, with
  ``removal_loss_power``), a grey that the removal leaves there (``removal_grey``, with
  ``removal_grey_power``), a background''','''projections where a vessel lies above it (``removal_loss``), a grey that the removal
  leaves there (``removal_grey``), a background'''),
('''``lost_to_removal`` is the share of its own flow and noise that such a slab loses''','''``lost_to_removal`` is the share of its own flow that such a slab loses'''),
])

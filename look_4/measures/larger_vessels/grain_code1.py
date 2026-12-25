exec(open("/dev/shm/look2/feet_code9.py").read().split('O="src/vivarium_eye_vessels/octa/"')[0]); O="src/vivarium_eye_vessels/octa/"
edit(O+"compose.py",[
('''``removal_loss`` above 0 a slab from which the device removes projections, and which has
a tail, loses a share of everything that is its own before it is composed: its flow and
its static noise are multiplied at every A-scan by

    1 - removal_loss x a^removal_loss_power        with a = min(A / V, 1)

A is what the scan shows of the vessels above the slab, the projection of the cells above
its top, merged and smoothed as a flow is, and with the speckle of these cells
themselves: that of their own picture, not that of the tail. So a deep picture is dimmer
where the picture above it is bright, its vessels and its ground alike, and by the whole
``removal_loss`` where that shows the plateau of a wide vessel, one V, or more. Under a
dimmer vessel it loses less: in proportion with ``removal_loss_power`` 1, the default,
and less than that with a greater power. The tail loses nothing, nor does the picture
before the removal, and a slab from which nothing is removed is what it is without the
rule.
''','''``removal_loss`` above 0 a slab from which the device removes projections, and which has
a tail, loses a share of its own flow before it is composed: that is multiplied at every
A-scan by

    1 - removal_loss x min(a, 1)^removal_loss_power        with a = A / V

A is what the scan shows of the vessels above the slab, the projection of the cells above
its top, merged and smoothed as a flow is, and with the speckle of these cells
themselves: that of their own picture, not that of the tail. So the vessels of a deep
picture are dimmer where the picture above it is bright, and by the whole
``removal_loss`` where that shows the plateau of a wide vessel, one V, or more. Under a
dimmer vessel it loses less: in proportion with ``removal_loss_power`` 1, the default,
and less than that with a greater power. The static noise loses nothing, so that the
ground under a vessel has the grain that it has elsewhere; nor does the tail, nor the
picture before the removal, and a slab from which nothing is removed is what it is without
the rule.
'''),
('''is added to it, with the same a. The grey lies under the vessels of the slab and between
them alike, so that the gaps between them are no longer dark there, and it is no flow and
no noise: it loses nothing, has no gain and is in no mask. With a great power it stands
only where the vessel above is at its plateau, and has the grain with which the scan shows
that plateau. The picture before the removal has none.
''','''is added to it, with the same a. The grey lies under the vessels of the slab and between
them alike, so that the gaps between them are no longer dark there, and it is no flow and
no noise: it loses nothing, has no gain and is in no mask. It has the grain with which the
scan shows the vessels above, and is not held where these are brighter than V: so it is no
smooth band. With a great power it stands only where the vessel above is wide and bright.
The picture before the removal has none.
'''),
('''def _by_the_vessels_above(above: np.ndarray, unit: float, power: float) -> np.ndarray:
    """min(``above`` / ``unit``, 1) to the power ``power``: 0 where a scan shows no vessel
    above a slab, and 1 from the plateau of a wide vessel on. The power 1 changes no bit
    of what it is taken of."""
    shown = np.minimum(above / unit, 1.0)
    if power == 1.0:
''','''def _by_the_vessels_above(shown: np.ndarray, power: float) -> np.ndarray:
    """What a scan shows of the vessels above a slab, ``shown`` in units of V, to the power
    ``power``. The power 1 changes no bit of what it is taken of."""
    if power == 1.0:
'''),
('''    """The share of everything of a slab itself, its flow and its static noise, that the
    slab loses at every A-scan where the device removes projections from it: ``loss`` x
    min(``above`` / ``unit``, 1)^``power``.
''','''    """The share of its own flow that a slab loses at every A-scan where the device removes
    projections from it: ``loss`` x min(``above`` / ``unit``, 1)^``power``.
'''),
('''    with np.errstate(under="ignore"):
        return loss * _by_the_vessels_above(above, unit, power)
''','''    with np.errstate(under="ignore"):
        return loss * _by_the_vessels_above(np.minimum(above / unit, 1.0), power)
'''),
('''    """The grey that the removal of projections leaves in a slab at every A-scan, in units
    of V: ``grey`` x min(``above`` / ``unit``, 1)^``power``.
''','''    """The grey that the removal of projections leaves in a slab at every A-scan, in units
    of V: ``grey`` x (``above`` / ``unit``)^``power``.
'''),
('''    with np.errstate(under="ignore"):
        return grey * _by_the_vessels_above(above, unit, power)
''','''    with np.errstate(under="ignore"):
        return grey * _by_the_vessels_above(above / unit, power)
'''),
('''    ``lost`` is the share of its own flow and of its own noise that the slab loses to the
    removal at every A-scan (:func:`lost_to_removal`), None for a preset without such a
    loss. There are three cases:
''','''    ``lost`` is the share of its own flow that the slab loses to the removal at every
    A-scan (:func:`lost_to_removal`), None for a preset without such a loss. There are
    three cases:
'''),
('''    - where it removes projections, the flow and the noise first lose their share, and
      are 1 - lost of themselves. What is left of the flow is kept where it is above
      residue x tail and is nothing elsewhere, and the slab is the largest of gain x
      kept, residue x tail and what is left of the noise. Before the removal it was the
      slab of the case above, which has lost nothing.
''','''    - where it removes projections, the flow first loses its share, and is 1 - lost of
      itself. What is left of it is kept where it is above residue x tail and is nothing
      elsewhere, and the slab is the largest of gain x kept, residue x tail and noise.
      Before the removal it was the slab of the case above, which has lost nothing.
'''),
('''    removal and so before any loss. ``replica_left`` is where residue x tail is above
    gain x kept and what is left of the noise; in a slab without removal all of a replica
    is left. ``removed_flow`` is where nothing of the flow was kept though before the
''','''    removal and so before any loss. ``replica_left`` is where residue x tail is above
    gain x kept and noise; in a slab without removal all of a replica is left.
    ``removed_flow`` is where nothing of the flow was kept though before the
'''),
('''    own_flow, own_noise = flow, noise
    if lost is not None:
        own_flow, own_noise = (1.0 - lost) * flow, (1.0 - lost) * noise
    stands_out = own_flow > left
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    shown = np.maximum(np.maximum(of_kept, left), own_noise)
    replica_left = (left > np.maximum(of_kept, own_noise)) & (tail > 0)
''','''    own_flow = flow if lost is None else (1.0 - lost) * flow
    stands_out = own_flow > left
    of_kept = np.where(stands_out, rule.gain * own_flow, 0.0)
    shown = np.maximum(np.maximum(of_kept, left), noise)
    replica_left = (left > np.maximum(of_kept, noise)) & (tail > 0)
'''),
])

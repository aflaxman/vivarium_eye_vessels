exec(open("/dev/shm/look2/feet_code1.py").read().split('edit("scene.py",[')[0])
edit("labels.py",[
('''that second level as much of the black as it covers, so that one grey level of the
''','''that second level as much of the black as it covers, so that one grey level of the
'''),
('''            if isinstance(weight, np.ndarray):
                weight = _per_fine_pixel(weight)
            removed = (preset.removal_residue * acquisition.tails * weight) * above
            del above
''','''            if isinstance(weight, np.ndarray):
                weight = _per_fine_pixel(weight)
            removed = (preset.removal_residue * acquisition.tails * weight) * above
            del above
        if rule.removal and preset.foot_grey[0] > 0:
            at_feet = _expected_at_feet(scan, name)
            grey = at_feet if grey is None else grey + at_feet
'''),
('''def _nearest_line(scan: _Scan, slab: str) -> np.ndarray | None:
''','''def _expected_at_feet(scan: _Scan, slab: str) -> np.ndarray:
    """The soft grey that a slab is expected to have about the feet of the venules that rise
    from it, on the fine pixels of the field, in units of V: that of the composition where
    the A-scans of every volume read, times what the reflectance of the scan, the dark lines
    and the blinks leave of a flow, merged and smoothed as the picture is."""
    preset, side = scan.scene.preset, scan.scene.grid.a_scans
    total = np.zeros((side, side))
    for volume, left in zip(range(preset.volumes), scan.left):
        shifts = None if scan.still else scan.shifts[volume]
        grey = compose.grey_at_feet(scan.scene, slab, shifts)
        total += grey if left is None else grey * left
    total /= preset.volumes
    smooth = ndimage.gaussian_filter(total, preset.smooth_px, mode="nearest")
    return _per_fine_pixel(smooth).astype(np.float32)


def _nearest_line(scan: _Scan, slab: str) -> np.ndarray | None:
'''),
('''The level theta is what hides a vessel at a place: the level that the static noise of
''','''The fifth form is ``foot_grey``, the soft grey of such a slab about the feet of the venules
that rise from it (:func:`~vivarium_eye_vessels.octa.compose.grey_at_feet`). To a label it is
a grey like that of the removal, and the two are added.

The level theta is what hides a vessel at a place: the level that the static noise of
'''),
])

E = [
(
'''def _expected_at_feet(scan: _Scan, slab: str) -> np.ndarray:
    """The soft grey that a slab is expected to have about the feet of the venules that rise
    from it, on the fine pixels of the field, in units of V: that of the composition where
    the A-scans of every volume read, times what the reflectance of the scan, the dark lines
    and the blinks leave of a flow, merged and smoothed as the picture is."""
''',
'''def _expected_ground(scan: _Scan, slab: str) -> np.ndarray:
    """The greys that a slab is expected to have whatever lies above it, about the feet of the
    venules that rise from it and in patches, on the fine pixels of the field, in units of V:
    those of the composition where the A-scans of every volume read, without the grain of the
    scan, times what the reflectance of the scan, the dark lines and the blinks leave of a
    flow, merged and smoothed as the picture is."""
''',
),
(
'''        grey = compose.grey_at_feet(scan.scene, slab, shifts)
        total += grey if left is None else grey * left
''',
'''        grey = compose.grey_at_feet(scan.scene, slab, shifts)
        if preset.veil is not None:
            grey += compose.grey_in_patches(scan.scene, slab, shifts)
        total += grey if left is None else grey * left
''',
),
(
'''        if rule.removal and preset.foot_grey[0] > 0:
            at_feet = _expected_at_feet(scan, name)
            grey = at_feet if grey is None else grey + at_feet
''',
'''        if rule.removal and (preset.foot_grey[0] > 0 or preset.veil is not None):
            ground = _expected_ground(scan, name)
            grey = ground if grey is None else grey + ground
''',
),
]

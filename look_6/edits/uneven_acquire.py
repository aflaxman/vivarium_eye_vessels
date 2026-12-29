E = [
(
'''    of_feet: dict[str, list[np.ndarray]] = {
        name: []
        for name in computed
        if preset.foot_grey[0] > 0 and preset.slabs[name].removal
    }
''',
'''    # The greys of such a slab that hang on nothing above it: about its feet, and in patches.
    has_ground = preset.foot_grey[0] > 0 or preset.veil is not None
    of_ground: dict[str, list[np.ndarray]] = {
        name: [] for name in computed if has_ground and preset.slabs[name].removal
    }
    grain = compose.grain_of_scan(scene, seed) if of_ground and preset.veil else None
''',
),
(
'''        for name, of_volumes in of_feet.items():
            at_feet = compose.grey_at_feet(scene, name, moved.shifts[volume])
            of_volumes.append(_dimmed(at_feet * of_flow, left))
''',
'''        for name, of_volumes in of_ground.items():
            ground = compose.grey_at_feet(scene, name, moved.shifts[volume])
            if grain is not None:
                ground += grain * compose.grey_in_patches(scene, name, moved.shifts[volume])
            of_volumes.append(_dimmed(ground * of_flow, left))
''',
),
(
'''        for name, of_volumes in of_feet.items()
    }
''',
'''        for name, of_volumes in of_ground.items()
    }
''',
),
]

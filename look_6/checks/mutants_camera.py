"""One rule after another taken out of the shares of the small vessels, of their begin by depth, of the grey ground and of the
speckle of a beam."""
UNEVEN, SCENE, COMPOSE, ACQUIRE, PRESETS = (f"octa/{n}.py" for n in ("uneven", "scene", "compose", "acquire", "presets"))
OF_UNEVEN, OF_SCENE, OF_FORMS = "test_octa_uneven.py", "test_octa_scene.py", "test_octa_forms.py"
MUTANTS = [
    # the rule by depth
    ("shares above the slab too", SCENE, "reaches = middle_um + radius_um[rows] >= begins_um", "reaches = middle_um < np.inf", OF_SCENE, []),
    ("shares by the middle alone", SCENE, "reaches = middle_um + radius_um[rows] >= begins_um", "reaches = middle_um >= begins_um", OF_SCENE, []),
    ("shares where the whole lumen is in", SCENE, "reaches = middle_um + radius_um[rows] >= begins_um", "reaches = middle_um - radius_um[rows] >= begins_um", OF_SCENE, []),
    ("shares above and not below", SCENE, "weight = np.where(reaches, weight * given, weight)", "weight = np.where(reaches, weight, weight * given)", OF_SCENE, []),
    ("the slab cut at the fovea", SCENE, "surfaces, rule, np.clip(x_mm, x[0], x[-1]), np.clip(y_mm, y[-1], y[0])\n    )\n    return top\n", "surfaces, rule, np.zeros_like(x_mm), np.zeros_like(y_mm)\n    )\n    return top\n", OF_SCENE, []),
    ("no door for a missing slab", SCENE, "if preset.uneven is not None and SLAB_OF_THE_SHARES not in preset.slabs:", "if False:", OF_SCENE, []),
    ("the bottom of the slab for its top", SCENE, "    top, _ = slab_bounds(\n        surfaces, rule, np.clip(x_mm", "    _, top = slab_bounds(\n        surfaces, rule, np.clip(x_mm", OF_SCENE, []),
    # the shares
    ("shares for the superficial bed", UNEVEN, "bed, (interchange.INTERMEDIATE, interchange.DEEP)", "bed, (interchange.SUPERFICIAL, interchange.INTERMEDIATE, interchange.DEEP)", OF_UNEVEN, []),
    ("none for the intermediate bed", UNEVEN, "bed, (interchange.INTERMEDIATE, interchange.DEEP)", "bed, (interchange.DEEP,)", OF_UNEVEN, []),
    ("none for the small venules", UNEVEN, "small = np.flatnonzero(capillary | venule)", "small = np.flatnonzero(capillary)", OF_UNEVEN, []),
    ("the bed not in the hash", UNEVEN, "own = ndtri(_numbers(seed, \"lines\", *cells, bed[small]))", "own = ndtri(_numbers(seed, \"lines\", *cells, 0 * bed[small]))", OF_UNEVEN, []),
    ("no patches", UNEVEN, "given[small] *= least + (1.0 - least) * patch", "given[small] *= 1.0", OF_UNEVEN, []),
    ("no power", UNEVEN, "given[small[which]] = least + (1.0 - least) * number[which] ** power", "given[small[which]] = least + (1.0 - least) * number[which]", OF_UNEVEN, []),
    ("least share not held", UNEVEN, "given[small[which]] = least + (1.0 - least) * number[which] ** power", "given[small[which]] = number[which] ** power", OF_UNEVEN, []),
    ("sharp turns run on", UNEVEN, "LEAST_ANGLE_DEG = 110.0", "LEAST_ANGLE_DEG = 60.0", OF_UNEVEN, []),
    ("the first pair and not the straightest", UNEVEN, "straight = straight[np.argsort(cosine[straight], kind=\"stable\")]", "straight = straight[np.argsort(-cosine[straight], kind=\"stable\")]", OF_UNEVEN, []),
    ("direction by one piece", UNEVEN, "PIECES_OF_A_DIRECTION = 3", "PIECES_OF_A_DIRECTION = 1", OF_UNEVEN, []),
    ("one side of the line only", UNEVEN, "for side in (0, 1):", "for side in (0,):", OF_UNEVEN, []),
    ("no unit variance", UNEVEN, "return total / np.sqrt(square)", "return total", OF_UNEVEN, []),
    ("flat weights along a line", UNEVEN, "weight = (1.0 - (away_um / reach_um) ** 2) ** 2", "weight = np.ones_like(away_um)", OF_UNEVEN, []),
    ("a ring gone round twice", UNEVEN, " & (onto >> 1 != start)", "", OF_UNEVEN, []),
    ("not held between 0 and 1", UNEVEN, "return np.clip(total, 0.0, 1.0)", "return total", OF_UNEVEN, []),
    # the grey ground
    ("no grain of the ground", ACQUIRE, "ground += grain * compose.grey_in_patches(scene, name, moved.shifts[volume])", "ground += compose.grey_in_patches(scene, name, moved.shifts[volume])", "test_octa_acquire.py test_octa_forms.py", ["-k", "veil or ground or grey"]),
    ("the ground does not move with the scan", ACQUIRE, "ground += grain * compose.grey_in_patches(scene, name, moved.shifts[volume])", "ground += grain * compose.grey_in_patches(scene, name)", "test_octa_acquire.py test_octa_forms.py", ["-k", "veil or ground or grey"]),
    ("the ground everywhere", COMPOSE, "return np.clip(2.0 * about / veil.lumen - 1.0, 0.0, 1.0)", "return np.ones_like(about)", "test_octa_compose.py test_octa_forms.py", ["-k", "veil or ground or grey or patch"]),
    ("no begin of the patches", COMPOSE, "patch = np.maximum(patch - veil.begins, 0.0) / (1.0 - veil.begins)", "patch = patch", "test_octa_compose.py test_octa_forms.py", ["-k", "veil or ground or grey or patch"]),
    ("the share read at the wrong side", COMPOSE, "            column + shifts[..., 0] / FINE_PER_A_SCAN,\n        ]\n        share = ndimage.map_coordinates(share", "            column - shifts[..., 0] / FINE_PER_A_SCAN,\n        ]\n        share = ndimage.map_coordinates(share", "test_octa_compose.py test_octa_forms.py", ["-k", "veil or ground or grey or patch"]),
    ("the tissue read at the wrong side", COMPOSE, "y_mm = y_mm + shifts[..., 1] * grid.fine_um / 1000.0\n        row, column = np.indices(share.shape", "y_mm = y_mm - shifts[..., 1] * grid.fine_um / 1000.0\n        row, column = np.indices(share.shape", "test_octa_compose.py test_octa_forms.py", ["-k", "veil or ground or grey or patch"]),
    # the speckle of a beam
    ("the beam as a chain", ACQUIRE, "    if rule == \"beam\":", "    if rule == \"no such rule\":", "test_octa_acquire.py", ["-k", "speckle"]),
]

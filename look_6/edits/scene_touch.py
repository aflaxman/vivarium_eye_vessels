E = [
("""preset with an ``uneven`` that of a small vessel in or below the slab ``deep`` is taken times a
share that belongs to the vessel (:func:`~vivarium_eye_vessels.octa.uneven.shares`), of which
no speed is asked and which is the same in every field and every scan of an eye. Whether a piece
lies there is asked of its middle, so the vessels of the superficial slab give all of their
signal, also those of the intermediate bed, most of which lies in that slab. The speed of a
network is the
""", """preset with an ``uneven`` that of a small vessel whose lumen reaches into the slab ``deep`` or
lies below it is taken times a share that belongs to the vessel
(:func:`~vivarium_eye_vessels.octa.uneven.shares`), of which no speed is asked and which is the
same in every field and every scan of an eye. A vessel that lies above that slab gives all of its
signal, also one of the intermediate bed, most of which lies there. The speed of a network is the
"""),
("""# The slab from whose top down a small vessel gives the share of an ``uneven``.
""", """# The slab from whose top on a small vessel gives no more than the share of an ``uneven``.
"""),
("""        middle = [
            (at[a] + at[b]) / 2.0
            for at in (nodes["x"].to_numpy(), nodes["y"].to_numpy(), depth_um)
        ]
        there = _where_shares_are_given(*middle, surfaces, preset, plane)
        given = uneven.shares(nodes, segments, seed, preset.uneven)[rows]
        weight = np.where(there, weight * given, weight)
""", """        x_mm, y_mm, middle_um = (
            (at[a] + at[b]) / 2.0
            for at in (nodes["x"].to_numpy(), nodes["y"].to_numpy(), depth_um)
        )
        begins_um = _where_shares_begin(x_mm, y_mm, surfaces, preset, plane)
        given = uneven.shares(nodes, segments, seed, preset.uneven)[rows]
        reaches = middle_um + radius_um[rows] >= begins_um
        weight = np.where(reaches, weight * given, weight)
"""),
("""def _where_shares_are_given(
    x_mm: np.ndarray,
    y_mm: np.ndarray,
    depth_um: np.ndarray,
    surfaces: Surfaces,
    preset: Preset,
    plane: Grid,
) -> np.ndarray:
    \"\"\"Whether places lie at or below the top of the slab ``SLAB_OF_THE_SHARES`` of a preset.
    One beyond the A-scans of field and margin, where the surfaces need have no depth, is
    asked at the nearest of these.\"\"\"
    x, y = plane.x_mm(A_SCANS_BEYOND), plane.y_mm(A_SCANS_BEYOND)
    rule = preset.slabs[SLAB_OF_THE_SHARES]
    top, _ = slab_bounds(
        surfaces, rule, np.clip(x_mm, x[0], x[-1]), np.clip(y_mm, y[-1], y[0])
    )
    return depth_um >= top
""", """def _where_shares_begin(
    x_mm: np.ndarray, y_mm: np.ndarray, surfaces: Surfaces, preset: Preset, plane: Grid
) -> np.ndarray:
    \"\"\"The depth (um) of the top of the slab ``SLAB_OF_THE_SHARES`` of a preset at places. One
    beyond the A-scans of field and margin, where the surfaces need have no depth, is asked at
    the nearest of these.\"\"\"
    x, y = plane.x_mm(A_SCANS_BEYOND), plane.y_mm(A_SCANS_BEYOND)
    rule = preset.slabs[SLAB_OF_THE_SHARES]
    top, _ = slab_bounds(
        surfaces, rule, np.clip(x_mm, x[0], x[-1]), np.clip(y_mm, y[-1], y[0])
    )
    return top
"""),
("""(NaN: not solved) and ``weight`` the flow weight that follows from it, times the
    share of an ``uneven`` where the preset has one. ``kind``,
    ``bed``, ``role``, ``strand`` and ``tree_segment`` are the columns of the network.
""", """(NaN: not solved) and ``weight`` the flow weight that follows from it, times the
    share of an ``uneven`` where the preset has one and the piece reaches into its deep slab
    or lies below. ``kind``, ``bed``, ``role``, ``strand`` and ``tree_segment`` are the
    columns of the network.
"""),
]

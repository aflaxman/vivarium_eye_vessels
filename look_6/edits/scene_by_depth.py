E = [
("""preset with an ``uneven`` it is taken times a share that belongs to the vessel
(:func:`~vivarium_eye_vessels.octa.uneven.shares`), of which no speed is asked and which is
the same in every field and every scan of an eye. The speed of a network is the
""", """preset with an ``uneven`` that of a small vessel in or below the slab ``deep`` is taken times a
share that belongs to the vessel (:func:`~vivarium_eye_vessels.octa.uneven.shares`), of which
no speed is asked and which is the same in every field and every scan of an eye. Whether a piece
lies there is asked of its middle, so the vessels of the superficial slab give all of their
signal, also those of the intermediate bed, most of which lies in that slab. The speed of a
network is the
"""),
("""# A slab with a smaller share of lumen in its field gets a note.
LEAST_LUMEN_FRACTION = 0.02
""", """# A slab with a smaller share of lumen in its field gets a note.
LEAST_LUMEN_FRACTION = 0.02
# The slab from whose top down a small vessel gives the share of an ``uneven``.
SLAB_OF_THE_SHARES = "deep"
"""),
("""        plane = Grid(centre_mm, float(preset.field_mm), int(preset.a_scans), 0, 0)
        pieces = _pieces_on(nodes, segments, meta["seed"], preset, plane, float(cell_free_um))
        bounds, zones, inner_um, outer_um = _cuts(surfaces, preset, plane)
""", """        plane = Grid(centre_mm, float(preset.field_mm), int(preset.a_scans), 0, 0)
        bounds, zones, inner_um, outer_um = _cuts(surfaces, preset, plane)
        pieces = _pieces_on(
            nodes, segments, meta["seed"], preset, surfaces, plane, float(cell_free_um)
        )
"""),
("""    seed: int,
    preset: Preset,
    plane: Grid,
    cell_free_um: float,
) -> Pieces:
""", """    seed: int,
    preset: Preset,
    surfaces: Surfaces,
    plane: Grid,
    cell_free_um: float,
) -> Pieces:
"""),
("""    if preset.uneven is not None:
        weight = weight * uneven.shares(nodes, segments, seed, preset.uneven)[rows]
""", """    if preset.uneven is not None:
        middle = [
            (at[a] + at[b]) / 2.0
            for at in (nodes["x"].to_numpy(), nodes["y"].to_numpy(), depth_um)
        ]
        there = _where_shares_are_given(*middle, surfaces, preset, plane)
        given = uneven.shares(nodes, segments, seed, preset.uneven)[rows]
        weight = np.where(there, weight * given, weight)
"""),
("""def _feet(nodes: pd.DataFrame, segments: pd.DataFrame) -> np.ndarray:
""", """def _where_shares_are_given(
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


def _feet(nodes: pd.DataFrame, segments: pd.DataFrame) -> np.ndarray:
"""),
("""            raise ValueError(
                f"Field {name!r} of the preset {preset.name!r} is "
                f"{getattr(preset, name)!r}; a scene takes {takes}."
            )
""", """            raise ValueError(
                f"Field {name!r} of the preset {preset.name!r} is "
                f"{getattr(preset, name)!r}; a scene takes {takes}."
            )
    if preset.uneven is not None and SLAB_OF_THE_SHARES not in preset.slabs:
        raise ValueError(
            f"The preset {preset.name!r} has an 'uneven', which is of the small vessels in "
            f"and below the slab {SLAB_OF_THE_SHARES!r}, and no such slab; it has: "
            f"{list(preset.slabs)}."
        )
"""),
("""    not square, without A-scans or without a field, and a beam or an inset of the lumen
    below 0. :func:`build_scene` asks this of its preset, with a ``ValueError``.\"\"\"
""", """    not square, without A-scans or without a field, a beam or an inset of the lumen
    below 0, and an ``uneven`` without the slab that it is of. :func:`build_scene` asks this
    of its preset, with a ``ValueError``.\"\"\"
"""),
]

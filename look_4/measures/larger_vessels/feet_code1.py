from pathlib import Path
O=Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/src/vivarium_eye_vessels/octa")
def edit(name, pairs):
    p=O/name; s=p.read_text(encoding="utf-8")
    for old,new in pairs:
        assert s.count(old)==1,(name,s.count(old),old[:80]); s=s.replace(old,new)
    p.write_text(s,encoding="utf-8"); print(name,"changed at",len(pairs))
edit("scene.py",[
('''the middle of a fovea, whose inner layers are thin or missing, the slab has no thickness:
no cell belongs to it but, for a slab from ``ILM``, those above its top. For the two
noise zones of the preset a scene has top and bottom (:class:`Zone`).
''','''the middle of a fovea, whose inner layers are thin or missing, the slab has no thickness:
no cell belongs to it but, for a slab from ``ILM``, those above its top. ``Slab.feet`` are
the places at which venules rise from the slab: the deep ends of the venules between beds,
of the whole network, that lie between its bounds. For the two noise zones of the preset a
scene has top and bottom (:class:`Zone`).
'''),
('''    ``lumen`` is the share of every fine pixel of the field that lies over lumen in a
    cell of the slab, times 255: the largest cover over its cells.
    """

    top_um: np.ndarray
    bottom_um: np.ndarray
    first: np.ndarray
    end: np.ndarray
    lumen: np.ndarray
''','''    ``lumen`` is the share of every fine pixel of the field that lies over lumen in a
    cell of the slab, times 255: the largest cover over its cells. ``feet`` has a row for
    every foot in the slab, as (column, row) on the fine grid, also one beside it: a foot is
    a node at which a venule between beds ends and from which it rises, and it is in the slab
    where its depth lies at or below the top and above the bottom at its place.
    """

    top_um: np.ndarray
    bottom_um: np.ndarray
    first: np.ndarray
    end: np.ndarray
    lumen: np.ndarray
    feet: np.ndarray
'''),
('''        held, lumen = _draw(pieces, grid, in_slab, preset.looks_rule)
''','''        held, lumen = _draw(pieces, grid, in_slab, preset.looks_rule)
        feet = nodes.iloc[_feet(nodes, segments, meta)]
        in_the_plane = np.column_stack([plane.column(feet["x"]), plane.row(feet["y"])])
'''),
('''            end=_locked(in_slab[name][1]),
            lumen=_locked(lumen[name]),
        )
''','''            end=_locked(in_slab[name][1]),
            lumen=_locked(lumen[name]),
            feet=_locked(in_the_plane[_between(surfaces, preset.slabs[name], feet)]),
        )
'''),
('''def _cuts(
    surfaces: Surfaces, preset: Preset, plane: Grid
''','''def _feet(nodes: pd.DataFrame, segments: pd.DataFrame, meta: Mapping[str, Any]) -> np.ndarray:
    """The nodes of a network at which a venule between beds ends and from which it rises:
    the deeper end of a piece of that role at which no other piece of it ends or begins."""
    roles = list(meta.get("roles", interchange.ROLES))
    rising = segments["role"].to_numpy() == (
        roles.index(_RISING_VENULE) if _RISING_VENULE in roles else -1
    )
    a, b = segments["a"].to_numpy()[rising], segments["b"].to_numpy()[rising]
    depth = nodes["depth"].to_numpy(dtype=np.float64)
    pieces_at = np.bincount(np.concatenate([a, b]), minlength=len(nodes))
    deeper = np.where(depth[a] > depth[b], a, b)
    return np.unique(deeper[pieces_at[deeper] == 1])


def _between(surfaces: Surfaces, rule: SlabRule, at: pd.DataFrame) -> np.ndarray:
    """Which nodes lie in a slab: at or below its top and above its bottom at their place.
    A place at which the surfaces have no depth lies in none."""
    top_um, bottom_um = slab_bounds(
        surfaces, rule, at["x"].to_numpy(dtype=float), at["y"].to_numpy(dtype=float)
    )
    depth_um = at["depth"].to_numpy(dtype=np.float64) * 1000.0
    return (top_um <= depth_um) & (depth_um < bottom_um)


def _cuts(
    surfaces: Surfaces, preset: Preset, plane: Grid
'''),
])

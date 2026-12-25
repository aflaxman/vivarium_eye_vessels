from pathlib import Path
WT=Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
def edit(name, pairs):
    p=WT/name; s=p.read_text(encoding="utf-8")
    for old,new,*n in pairs:
        n=n[0] if n else 1
        assert s.count(old)==n,(name,s.count(old),old[:90]); s=s.replace(old,new)
    p.write_text(s,encoding="utf-8"); print(name,"changed at",len(pairs))
O="src/vivarium_eye_vessels/octa/"
edit(O+"scene.py",[
('''# The role of the vessels at whose deep ends a slab has its feet.
_RISING_VENULE = "venule between beds"
''',''),
('''        feet = nodes.iloc[_feet(nodes, segments, meta)]
''','''        feet = nodes.iloc[_feet(nodes, segments)]
'''),
('''def _feet(nodes: pd.DataFrame, segments: pd.DataFrame, meta: Mapping[str, Any]) -> np.ndarray:
    """The nodes of a network at which a venule between beds ends and from which it rises:
    the deeper end of a piece of that role at which no other piece of it ends or begins."""
    roles = list(meta.get("roles", interchange.ROLES))
    rising = segments["role"].to_numpy() == (
        roles.index(_RISING_VENULE) if _RISING_VENULE in roles else -1
    )
''','''def _feet(nodes: pd.DataFrame, segments: pd.DataFrame) -> np.ndarray:
    """The nodes of a network at which a venule between beds ends and from which it rises:
    the deeper end of such a piece at which no other of them ends or begins."""
    rising = segments["kind"].to_numpy() == interchange.VEIN
    rising &= segments["bed"].to_numpy() == interchange.CONNECTING
'''),
])
edit("tests/octa_helpers.py",[
('''# The names of the roles of the vessels that run from bed to bed, as the format has them.
RISING_VENULE, ARTERIOLE_BETWEEN = "venule between beds", "arteriole between beds"
''',''),
('''def with_risers(
    tables: Tables, risers: Sequence[tuple[tuple[float, float], tuple[float, float], str]]
) -> Tables:
    """A network with vessels between its beds that run straight up: for each its place (mm),
    the depths of its deep and of its upper end (um) and the name of its role. They have
    pieces of 10 um, of which every other one names its upper end first, no speed, and nodes
    and a strand of their own."""
''','''def with_risers(
    tables: Tables, risers: Sequence[tuple[tuple[float, float], tuple[float, float], int]]
) -> Tables:
    """A network with vessels between its beds that run straight up: for each its place (mm),
    the depths of its deep and of its upper end (um) and its kind. They have pieces of 10 um,
    of which every other one names its upper end first, no speed, and nodes and a strand of
    their own; and the role whose only bed is that of the vessels between beds and whose only
    kind is theirs."""
'''),
('''        number = interchange.ROLES.index(role)
        strand += 1
''','''        between = (interchange.CONNECTING,)
        roles_of = zip(interchange.ROLE_KINDS, interchange.ROLE_BEDS)
        (number,) = (n for n, of in enumerate(roles_of) if of == ((kind,), between))
        strand += 1
'''),
('''    for (x, y), (deep_um, upper_um), role in risers:
''','''    for (x, y), (deep_um, upper_um), kind in risers:
'''),
('''                    "kind": np.int8(interchange.ROLE_KINDS[number][0]),
                    "bed": np.int8(interchange.ROLE_BEDS[number][0]),
''','''                    "kind": np.int8(kind),
                    "bed": np.int8(interchange.CONNECTING),
'''),
('''    rising = [((x, y), (150.0, 55.0), RISING_VENULE) for x, y in ((0.2, 0.1), (-0.3, -0.2))]
''','''    rising = [((x, y), (150.0, 55.0), VEIN) for x, y in ((0.2, 0.1), (-0.3, -0.2))]
'''),
])
edit("tests/test_octa_forms.py",[
('''    ARTERIOLE_BETWEEN,
''',''),
('''    RISING_VENULE,
''','''    VEIN,
'''),
('''the depths of their two ends and their role. In
''','''the depths of their two ends and their kind. In
'''),
(''', RISING_VENULE),
''',''', VEIN),
''',4),
(''', ARTERIOLE_BETWEEN),
''',''', ARTERY),
'''),
])
s=(WT/"tests/test_octa_forms.py").read_text(); s=s.replace("RISING_VENULE","VEIN"); (WT/"tests/test_octa_forms.py").write_text(s)
edit("tests/test_octa_package.py",[('''        "grey_of_removal",
        "composed",
    ),
''','''        "grey_of_removal",
        "grey_at_feet",
        "composed",
    ),
''')])

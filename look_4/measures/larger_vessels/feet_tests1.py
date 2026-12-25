from pathlib import Path
R=Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole/tests")
def edit(name, pairs):
    p=R/name; s=p.read_text(encoding="utf-8")
    for old,new in pairs:
        assert s.count(old)==1,(name,s.count(old),old[:90]); s=s.replace(old,new)
    p.write_text(s,encoding="utf-8"); print(name,"changed at",len(pairs))
edit("octa_helpers.py",[
('''        removal_background=(0.6, 25.0),
    )
    return with_drift(formed, 2.5, 0.8, 0.05)
''','''        removal_background=(0.6, 25.0),
        foot_grey=(0.15, 45.0),
    )
    return with_drift(formed, 2.5, 0.8, 0.05)
'''),
('''    """The seven forms as the record of a shot and a data set name them, of a preset that
''','''    """The eight forms as the record of a shot and a data set name them, of a preset that
'''),
('''        "removal_background": (0.0, 0.0),
        "background_most": 0.0,
''','''        "removal_background": (0.0, 0.0),
        "foot_grey": (0.0, 0.0),
        "background_most": 0.0,
'''),
('''    """The little eye as a preset with every form on finds it, and one scan of it with
    static noise, tails, a shadow and more motion than the device has."""
    made = build_scene(*little_eye(), FLAT, with_every_form(preset(name, **PATTERN)))
''','''    """The little eye, with two venules that rise from its deep mesh, as a preset with every
    form on finds it, and one scan of it with static noise, tails, a shadow and more motion
    than the device has."""
    rising = [((x, y), (150.0, 55.0), RISING_VENULE) for x, y in ((0.2, 0.1), (-0.3, -0.2))]
    eye = with_risers(little_eye(), rising)
    made = build_scene(*eye, FLAT, with_every_form(preset(name, **PATTERN)))
'''),
('''def mesh(
    spacing: float, lumen_um: float, depth_um: float, speed: float = math.nan, bed: int = 1
) -> list[dict[str, Any]]:
''','''def with_risers(
    tables: Tables, risers: Sequence[tuple[tuple[float, float], tuple[float, float], str]]
) -> Tables:
    """A network with vessels between its beds that run straight up: for each its place (mm),
    the depths of its deep and of its upper end (um) and the name of its role. They have
    pieces of 10 um, of which every other one names its upper end first, no speed and nodes
    of their own."""
    nodes, segments, meta = tables
    places, pieces, count = [], [], len(nodes)
    for (x, y), (deep_um, upper_um), role in risers:
        depths = np.linspace(deep_um, upper_um, round((deep_um - upper_um) / 10.0) + 1)
        places.append(np.column_stack([np.full(len(depths), x), np.full(len(depths), y), depths / 1000.0]))
        number = interchange.ROLES.index(role)
        a = count + np.arange(len(depths) - 1)
        turned = np.arange(len(a)) % 2 == 1
        pieces.append(
            pd.DataFrame(
                {
                    "a": np.where(turned, a + 1, a),
                    "b": np.where(turned, a, a + 1),
                    "radius": 0.004,
                    "kind": np.int8(interchange.ROLE_KINDS[number][0]),
                    "bed": np.int8(interchange.ROLE_BEDS[number][0]),
                    "role": np.int8(number),
                    "flow": np.nan,
                    "speed": np.nan,
                    "strand": np.int64(-1),
                    "pathway": np.int64(-1),
                    "tree_segment": np.int64(-1),
                }
            )
        )
        count += len(depths)
    more = pd.DataFrame(np.concatenate(places), columns=["x", "y", "depth"])
    more["pressure"] = np.nan
    joined = pd.concat([nodes, more], ignore_index=True)
    joined.index.name = "node"
    return joined, pd.concat([segments, *pieces], ignore_index=True), meta


def mesh(
    spacing: float, lumen_um: float, depth_um: float, speed: float = math.nan, bed: int = 1
) -> list[dict[str, Any]]:
'''),
])
edit("test_octa_forms.py",[
('''"""The seven forms of the OCTA instrument that are off unless a preset has them: a slab
''','''"""The eight forms of the OCTA instrument that are off unless a preset has them: a slab
'''),
('''(``removal_background``), the picture is held at a level where its local background is
taken (``background_most``), it loses a second background over a wider reach
''','''(``removal_background``) and has a soft grey about the feet of the venules that rise from it
(``foot_grey``), the picture is held at a level where its local background is
taken (``background_most``), it loses a second background over a wider reach
'''),
('''that has the seven forms on with the others''','''that has the eight forms on with the others'''),
('''    """A scan and its labels with all seven forms on are a function of the arguments: the
''','''    """A scan and its labels with all eight forms on are a function of the arguments: the
'''),
('''            removal_background=(amount, 30.0),
        )
''','''            removal_background=(amount, 30.0),
            foot_grey=(amount, 30.0),
        )
'''),
('''    assert len(off) == 11 and {name''','''    assert len(off) == 12 and {name'''),
('''        "removal_background": (0.6, 25.0),
        "background_most": 0.3,
''','''        "removal_background": (0.6, 25.0),
        "foot_grey": (0.15, 45.0),
        "background_most": 0.3,
'''),
('''        "removal_grey_power",
        "removal_background",
    }
''','''        "removal_grey_power",
        "removal_background",
        "foot_grey",
    }
'''),
('''        ("preset", "removal_background", (0.1, 60.0, 2.0), "takes 2 values, two numbers"),
''','''        ("preset", "removal_background", (0.1, 60.0, 2.0), "takes 2 values, two numbers"),
        ("preset", "foot_grey", (-0.1, 60.0), "takes a number of 0 or more"),
        ("preset", "foot_grey", (0.1, -60.0), "takes a number of 0 or more"),
        ("preset", "foot_grey", (0.1, 0.0), "takes a sigma above 0"),
        ("preset", "foot_grey", (0.1, math.inf), "finite"),
        ("preset", "foot_grey", 0.1, "takes 2 values, two numbers"),
'''),
('''        dataclasses.replace(device, removal_background=(0.0, 60.0)),
        *(
''','''        dataclasses.replace(device, removal_background=(0.0, 60.0)),
        dataclasses.replace(device, foot_grey=(0.1, 60.0)),
        dataclasses.replace(device, foot_grey=(0.0, 60.0)),
        *(
'''),
('''        removal_background=(0, 0),
        display=dataclasses.replace(
''','''        removal_background=(0, 0),
        foot_grey=(0, 0),
        display=dataclasses.replace(
'''),
('''    assert "gaps" not in fields
''','''    assert not {"gaps", "foot_grey"} & set(fields)
'''),
('''    assert len(table) == len(presets.FORMS) == 18 and set(table) <= set(fields)
''','''    assert len(table) == len(presets.FORMS) == 19 and set(table) <= set(fields)
'''),
('''    assert read["removal_background"] == device.removal_background != (0.0, 0.0)
''','''    assert read["removal_background"] == device.removal_background != (0.0, 0.0)
    assert read["foot_grey"] == device.foot_grey != (0.0, 0.0)
'''),
])
edit("test_octa_scene.py",[
('''        for array in ("top_um", "bottom_um", "first", "end", "lumen"):
''','''        for array in ("top_um", "bottom_um", "first", "end", "lumen", "feet"):
'''),
])

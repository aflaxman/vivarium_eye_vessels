"""The tests that go through all forms, with the two new ones of the noise: python edit_forms_tests.py TREE"""
import sys,re; R=sys.argv[1]+"/tests/"
def edit(name,pairs):
    s=open(R+name).read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+name,"w").write(s)
edit("octa_helpers.py",[
("A preset with the ten forms that are off by default all on is made here too","A preset with the twelve forms that are off by default all on is made here too"),
('''    """A preset with the ten forms that are off by default all on, each strong enough
    to be seen: a slab''','''    """A preset with the twelve forms that are off by default all on, each strong enough
    to be seen: a noise that comes in clusters and is stronger where the tissue is thin, a slab'''),
('''        display=display,
        gaps=MANY_GAPS,
        removal_loss=0.4,
''','''        display=display,
        noise=(
            dataclasses.replace(device.noise[0], clusters=(0.2, 60.0), thin_power=0.3),
            dataclasses.replace(device.noise[1], clusters=(0.1, 90.0), thin_power=0.5),
        ),
        gaps=MANY_GAPS,
        removal_loss=0.4,
'''),
('''    """The ten forms as the record of a shot and a data set name them, of a preset that
    has none of them on, the drift by its three numbers."""
    return {
''','''    """The twelve forms as the record of a shot and a data set name them, of a preset that
    has none of them on, those of the noise for its two zones and the drift by its three
    numbers."""
    return {
        "clusters": ((0.0, 0.0), (0.0, 0.0)),
        "thin_power": (0.0, 0.0),
'''),
])
edit("test_octa_forms.py",[
('"""The ten forms of the OCTA instrument that are off','"""The twelve forms of the OCTA instrument that are off'),
("that has the ten forms on with the others","that has the twelve forms on with the others"),
("with all ten forms on are a function","with all twelve forms on are a function"),
('''    assert len(off) == 12 and {name: of_plain["forms"][name] for name in off} == off
    assert {name: of_changed["forms"][name] for name in off} == {
''','''    assert len(off) == 14 and {name: of_plain["forms"][name] for name in off} == off
    assert {name: of_changed["forms"][name] for name in off} == {
        "clusters": ((0.2, 60.0), (0.1, 90.0)),
        "thin_power": (0.3, 0.5),
'''),
('''        "display",
        "gaps",
        "motion",
        "removal_loss",
        "removal_grey",
''','''        "display",
        "gaps",
        "motion",
        "noise",
        "removal_loss",
        "removal_grey",
'''),
('''        ("motion", "drift_um", -0.1, "takes a number of 0 or more"),
''','''        ("noise", "clusters", (-0.1, 60.0), "takes a number of 0 or more"),
        ("noise", "clusters", (0.1, -60.0), "takes a number of 0 or more"),
        ("noise", "clusters", (0.1, 0.0), "takes a sigma above 0"),
        ("noise", "clusters", (1.1, 60.0), "takes a share from 0 to 1"),
        ("noise", "clusters", (0.1, math.inf), "finite"),
        ("noise", "clusters", 0.1, "takes 2 values, two numbers"),
        ("noise", "thin_power", -0.1, "takes a number of 0 or more"),
        ("noise", "thin_power", math.nan, "finite"),
        ("motion", "drift_um", -0.1, "takes a number of 0 or more"),
'''),
('''        "gaps": MANY_GAPS,
        "motion": device.motion,
    }
''','''        "gaps": MANY_GAPS,
        "motion": device.motion,
        "noise": device.noise[0],
    }
'''),
('''        with_drift(device, 1.0),
        with_drift(device, 0.0, 1.0),
        with_drift(device, 0.0, 0.0, 1.0),
    ]
''','''        with_drift(device, 1.0),
        with_drift(device, 0.0, 1.0),
        with_drift(device, 0.0, 0.0, 1.0),
        *(
            dataclasses.replace(
                device, noise=(dataclasses.replace(device.noise[0], **one), device.noise[1])
            )
            for one in (
                {"clusters": (0.1, 60.0)},
                {"clusters": (0.0, 60.0)},
                {"thin_power": 0.2},
            )
        ),
    ]
'''),
('''        display=dataclasses.replace(
            plain.display, background_most=0.0, background_wide=(0, 0)
        ),
    )
''','''        display=dataclasses.replace(
            plain.display, background_most=0.0, background_wide=(0, 0)
        ),
        noise=tuple(
            dataclasses.replace(zone, clusters=(0, 0), thin_power=0) for zone in plain.noise
        ),
    )
'''),
('''    assert not {"drift_um", "drift_even", "drift_back"} & set(fields["motion"])
''','''    assert not {"drift_um", "drift_even", "drift_back"} & set(fields["motion"])
    assert not {"clusters", "thin_power"} & {name for zone in fields["noise"] for name in zone}
'''),
("    assert len(table) == len(presets.FORMS) == 19 and set(table) <= set(fields)","    assert len(table) == len(presets.FORMS) == 21 and set(table) <= set(fields)"),
('''    assert read["scale_per_um"] == (0.01, 0.02) and read["gaps"] == dataclasses.asdict(
        device.gaps
    )
''','''    assert read["scale_per_um"] == (0.01, 0.02) and read["gaps"] == dataclasses.asdict(
        device.gaps
    )
    assert read["clusters"] == ((0.2, 60.0), (0.1, 90.0)) and read["thin_power"] == (0.3, 0.5)
'''),
('''    projections is displayed as by a device whose display has that local background and no
    wide one; the slab from the inner surface, and the picture of the deep slab before the
    removal, are displayed as by the device without it. The level at which the pictures are
    held stays that of the display, and a slab from which nothing is removed keeps its
    backgrounds."""
''','''    projections is displayed as by a device whose display has that local background, with the
    wide one that every slab loses; the slab from the inner surface, and the picture of the
    deep slab before the removal, are displayed as by the device without it. The level at which
    the pictures are held stays that of the display, and a slab from which nothing is removed
    keeps its local background."""
'''),
('''    narrow = dataclasses.replace(
        display, local_background=(0.7, 20.0), background_wide=(0.0, 0.0)
    )
''','''    narrow = dataclasses.replace(display, local_background=(0.7, 20.0))
'''),
])
print("written")

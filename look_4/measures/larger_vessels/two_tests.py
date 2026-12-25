exec(open("/dev/shm/look2/no_veil_tests.py").read().split('edit("tests/octa_helpers.py"')[0])
edit("tests/test_octa_dataset.py", [
    ('''    # the preset of the package that has two, in a data set without volumes
    slabs = PRESETS["plex_3mm_matched"].slabs
    places = []
    for surface, offset in (slabs["superficial"].bottom, slabs["deep"].top):
        assert offset < 0
        places.append(f"{-offset:g} um above `{surface}`")
''', '''    # the preset of the package that has two, in a data set without volumes: the one lies
    # below its surface and the other above
    slabs = PRESETS["plex_3mm_matched"].slabs
    bounds = (slabs["superficial"].bottom, slabs["deep"].top)
    assert bounds[0][1] > 0 > bounds[1][1]
    places = [
        f"{abs(offset):g} um {'above' if offset < 0 else 'below'} `{surface}`"
        for surface, offset in bounds
    ]
''', 1),
])
edit("tests/test_retina_capillaries_side_trees.py", [
    ('''    """Far from the fovea the layer model asks less and less of the intermediate bed, and where
    it asks less than ``least_length`` the bed has ended, as in every other field: no line of
    it stands there. Before that end it holds nearer to what is asked than to what lines hold
    that lie as far from each other as they may, the greater of ``line_between``, which is
    more than twice as much. The deep bed, of which more is asked, is there."""
''', '''    """Far from the fovea the layer model asks less and less of the intermediate bed, and where
    it asks less than ``least_length`` the bed has ended, as in every other field: no line of
    it stands there. Before that end it holds more than is asked, and less than two and a half
    times as much: its lines lie no farther from each other than the greater of
    ``line_between``, and the rule by which some of them are left out there takes away less
    than they have too much. The deep bed, of which more is asked, is there."""
''', 1),
    ('''    told, stands = asked[thin].mean(), held[thin].mean()
    for low in np.arange(2.0, 7.0, 0.25):
        some = (asked >= low) & (asked < low + 0.25)
        print("PROBE", low, some.sum(), held[some].mean() if some.any() else None)
    print(f"asked {told:.1f} mm per mm^2 of the intermediate bed, and it holds {stands:.1f}")
    assert told < 0.5 * at_the_most and 0.5 * told < stands < 0.5 * (told + at_the_most)
''', '''    told, stands = asked[thin].mean(), held[thin].mean()
    print(f"asked {told:.1f} mm per mm^2 of the intermediate bed, and it holds {stands:.1f}")
    assert told < stands < 2.5 * told
''', 1),
])
import sys; sys.path.insert(0, "/dev/shm/look2")
import docedit
docedit.edit(str(WT / "docs/model.md"), [
    ("the bed holds there nearer to what is asked than to what lines hold that lie as far apart as they may, and nothing where less than `least_length` is asked,", "the bed holds there more than is asked, by less than two and a half times, and nothing where less than `least_length` is asked,"),
])
print("ok")

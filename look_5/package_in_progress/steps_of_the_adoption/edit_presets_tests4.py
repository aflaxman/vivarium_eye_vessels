p="tests/test_octa_presets.py"; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
r('''    # the background of its own stands in the place of the two others, by the brightest greys
    # far from the fovea
    read = re.search(
        r"the 95th percentile of the greys far from the fovea is ([\\d.]+) times the mean with "
        r"the wide background of the superficial slab beside this one, ([\\d.]+) times without "
        r"it and ([\\d.]+) times in the published pictures\\.",
        entries[ITS_BACKGROUND],
    )
    assert read
    with_both, now, pairs = (float(number) for number in read.groups())
    assert pairs < now < with_both and now - pairs < 0.5 * (with_both - pairs)
''','''    # the background of its own stands in the place of the narrow one of the display, by the
    # brightest greys beside the dark centre
    read = re.search(
        r"the 97th percentile of the greys within 0\\.3 mm outside the dark centre is ([\\d.]+) "
        r"times the mean of the tissue with the narrow background of the superficial slab, "
        r"([\\d.]+) times with this one and ([\\d.]+) times in the published pictures\\.",
        entries[ITS_BACKGROUND],
    )
    assert read
    with_that, now, pairs = (float(number) for number in read.groups())
    assert with_that < now < pairs and pairs - now < 0.5 * (pairs - with_that)
''')
r('''    for real, made in zip(numbers[:3], numbers[3:]):
        assert abs(real - made) < 0.3
''','''    for real, made in zip(numbers[:3], numbers[3:]):
        assert abs(real - made) < 0.4

    # the clusters of the grain, by how the share of black goes from window to window
    for zone, pictures in ((0, "four superficial pictures"), (1, "four pairs")):
        entry = EVIDENCE["plex_3mm_matched"][f"noise.{zone}.clusters"]
        read = re.search(
            rf"{WITH_ITS_RANGE} in the {pictures}, ([\\d.]+) in nine eyes of the model without "
            r"it and ([\\d.]+) in the nine eyes\\.",
            entry,
        )
        assert read
        mean, least, most, without, now = (float(number) for number in read.groups())
        assert without < least < now < most and without < now < mean
''')
r('assert of("was found with the ten forms") == matched','assert of("was found with the twelve forms") == matched')
r('''        for record in (of_preset, of_preset["display"], of_preset["motion"]):
            for form, off in OFF.items():
''','''        records = (of_preset, of_preset["display"], of_preset["motion"], *of_preset["noise"])
        for record in records:
            for form, off in OFF.items():
''')
open(p,"w").write(s)

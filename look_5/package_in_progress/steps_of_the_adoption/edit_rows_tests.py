def edit(path, pairs):
    s=open(path).read()
    for a,b in pairs:
        assert s.count(a)==1,(path,s.count(a),a[:110]); s=s.replace(a,b)
    open(path,"w").write(s)
edit("tests/test_octa_compose.py",[
("""def test_a_noise_that_is_correlated_over_too_many_pixels_is_refused() -> None:
""","""def test_a_part_of_the_field_of_a_noise_zone_is_common_to_a_row() -> None:
    \"\"\"With ``rows`` of a share d every row of the field has the root of d times one normal
    number, of the key (2, zone) of the noise, in the place of that share of the variance of
    the rest. So the law of the noise at an A-scan is what it was, two places of one row are
    alike by d however far apart they lie, and two of one column are not.\"\"\"
    plain = small("plex_3mm")
    device = with_zones(plain, clusters=((0.1, 80.0), (0.0, 0.0)), rows=(0.2, 0.3))
    made, without = (build_scene(*om.empty_field(1.0), FLAT, one) for one in (device, plain))
    seed = 78

    fields, before = zone_fields(made, seed), zone_fields(without, seed)

    pitch_um = 1000.0 * device.field_mm / device.a_scans
    for number, (field, old, zone) in enumerate(zip(fields, before, device.noise)):
        share, reach_um = zone.clusters
        expected = math.sqrt(1.0 - share - zone.rows) * ndtri(old)
        if share:
            drawn = generator(seed, "noise", 1, number).standard_normal((100, 100))
            evened = ndimage.gaussian_filter(drawn, reach_um / pitch_um, mode="wrap")
            expected = expected + math.sqrt(share) * evened / evened.std()
        of_rows = generator(seed, "noise", 2, number).standard_normal(100)
        expected = expected + math.sqrt(zone.rows) * of_rows[:, None]
        assert ndtri(field) == pytest.approx(expected, abs=1e-6)
    of_all = np.array([ndtri(np.array(zone_fields(made, scan))) for scan in range(60)])
    for number, zone in enumerate(device.noise):
        numbers = of_all[:, number]
        assert numbers.mean() == pytest.approx(0.0, abs=0.03)
        assert numbers.var() == pytest.approx(1.0, abs=0.03)
        along = np.mean([(one[:, :-40] * one[:, 40:]).mean() for one in numbers])
        across = np.mean([(one[:-40] * one[40:]).mean() for one in numbers])
        assert along == pytest.approx(zone.rows, abs=0.03)
        assert across == pytest.approx(0.0, abs=0.03)


def test_a_noise_that_is_correlated_over_too_many_pixels_is_refused() -> None:
"""),
])
s=open("tests/test_octa_forms.py").read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
r('        "clusters": ((0.2, 60.0), (0.1, 90.0)),\n','        "clusters": ((0.2, 60.0), (0.1, 90.0)),\n        "rows": (0.1, 0.25),\n')
r('        ("noise", "clusters", (1.1, 60.0), "takes a share from 0 to 1"),\n','        ("noise", "clusters", (1.1, 60.0), "take shares from 0 to 1, and no more than 1"),\n        ("noise", "rows", 1.1, "take shares from 0 to 1, and no more than 1"),\n        ("noise", "rows", -0.1, "takes a number of 0 or more"),\n        ("noise", "rows", math.nan, "finite"),\n')
r("            dataclasses.replace(zone, clusters=(0, 0), thin_power=0) for zone in plain.noise","            dataclasses.replace(zone, clusters=(0, 0), rows=0, thin_power=0)\n            for zone in plain.noise")
r('    assert not {"clusters", "thin_power"} & {name for zone in fields["noise"] for name in zone}','    of_zones = {name for zone in fields["noise"] for name in zone}\n    assert not {"clusters", "rows", "thin_power"} & of_zones')
r('    assert read["clusters"] == ((0.2, 60.0), (0.1, 90.0)) and read["thin_power"] == (0.3, 0.5)','    assert read["clusters"] == ((0.2, 60.0), (0.1, 90.0))\n    assert read["rows"] == (0.1, 0.25) and read["thin_power"] == (0.3, 0.5)')
open("tests/test_octa_forms.py","w").write(s)
s=open("tests/octa_helpers.py").read()
r("            dataclasses.replace(device.noise[0], clusters=(0.2, 60.0), thin_power=0.3),\n            dataclasses.replace(device.noise[1], clusters=(0.1, 90.0), thin_power=0.5),\n","            dataclasses.replace(\n                device.noise[0], clusters=(0.2, 60.0), rows=0.1, thin_power=0.3\n            ),\n            dataclasses.replace(\n                device.noise[1], clusters=(0.1, 90.0), rows=0.25, thin_power=0.5\n            ),\n")
r('        "clusters": ((0.0, 0.0), (0.0, 0.0)),\n','        "clusters": ((0.0, 0.0), (0.0, 0.0)),\n        "rows": (0.0, 0.0),\n')
open("tests/octa_helpers.py","w").write(s)

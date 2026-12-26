"""Tests of the new forms of the static noise: python edit_noise_tests.py TREE"""
import sys; R=sys.argv[1]+"/tests/"
def edit(name,pairs):
    s=open(R+name).read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a[:90]); s=s.replace(a,b)
    open(R+name,"w").write(s)
edit("test_octa_compose.py",[
('''        scale = rule.scale * (1.0 + rule.scale_per_um * held)
        largest = max(largest, rule.offset + scale * quantile)
''','''        scale = rule.scale * (1.0 + rule.scale_per_um * held)
        of_thin_tissue = (100.0 / max(held, 10.0)) ** rule.thin_power
        largest = max(largest, (rule.offset + scale * quantile) * of_thin_tissue)
'''),
('''    which with ``scale_per_um`` grows with the tissue of the zone that the slab holds,
    about its offset; and the slab shows the largest over its zones. Also for a slab
''','''    which with ``scale_per_um`` grows with the tissue of the zone that the slab holds,
    about its offset, and with a ``thin_power`` they are multiplied by that power of 100 um
    over that tissue, which counts as 10 um at the least; and the slab shows the largest over
    its zones. Also for a slab
'''),
('''        scale_per_um=per_um,
        offset=offsets,
    )
''','''        scale_per_um=per_um,
        offset=offsets,
        thin_power=(0.3, 0.6) if per_um[0] > 0 else (0.0, 0.0),
    )
'''),
('''def test_a_noise_that_is_correlated_over_too_many_pixels_is_refused() -> None:
''','''def test_a_field_of_a_noise_zone_has_a_part_of_its_rows_and_a_part_in_clusters() -> None:
    """With a ``row_share`` r and ``clusters`` of a share c the field of a zone is, before it
    is taken through the normal distribution, the root of 1 - r - c times the field that it is
    without them, the root of r times one normal number for every row and the root of c times
    normal numbers that are evened over the reach of the clusters: numbers of the streams
    (1, zone) and (2, zone) of the noise. The variance is 1 on average over the scans, so that
    the law of the noise at an A-scan is what it was; the mean of a row strays by r and what
    lies near to each other is alike by c."""
    plain = small("plex_3mm")
    device = with_zones(plain, row_share=(0.05, 0.0), clusters=((0.1, 80.0), (0.3, 50.0)))
    made, without = (build_scene(*om.empty_field(1.0), FLAT, one) for one in (device, plain))
    seed = 77

    fields, before = zone_fields(made, seed), zone_fields(without, seed)

    pitch_um = 1000.0 * device.field_mm / device.a_scans
    for number, (field, old, zone) in enumerate(zip(fields, before, device.noise)):
        share, reach_um = zone.clusters
        of_rows = generator(seed, "noise", 1, number).standard_normal((100, 1))
        drawn = generator(seed, "noise", 2, number).standard_normal((100, 100))
        evened = ndimage.gaussian_filter(drawn, reach_um / pitch_um, mode="wrap")
        expected = math.sqrt(1.0 - zone.row_share - share) * ndtri(old)
        expected = expected + math.sqrt(zone.row_share) * of_rows
        expected = expected + math.sqrt(share) * evened / evened.std()
        assert ndtri(field) == pytest.approx(expected, abs=1e-6)
    # the law over many scans, and what the rows and the neighbourhoods have in common
    many = [ndtri(np.array(zone_fields(made, of_scan))) for of_scan in range(40)]
    of_all = np.array(many)
    for number, zone in enumerate(device.noise):
        numbers = of_all[:, number]
        assert numbers.mean() == pytest.approx(0.0, abs=0.03)
        assert numbers.var() == pytest.approx(1.0, abs=0.03)
        apart = np.mean([(one[:, :-40] * one[:, 40:]).mean() for one in numbers])
        assert apart == pytest.approx(zone.row_share, abs=0.02)
        aside = np.mean([(one[:, :-4] * one[:, 4:]).mean() for one in numbers])
        share, reach_um = zone.clusters
        alike = math.exp(-((4.0 * pitch_um / reach_um) ** 2) / 4.0)
        assert aside == pytest.approx(zone.row_share + share * alike, abs=0.03)


def test_a_noise_that_is_correlated_over_too_many_pixels_is_refused() -> None:
'''),
('''            zone_fields(made, 1)
    # 256 pixels are taken, and so is a zone that is not correlated at all
''','''            zone_fields(made, 1)
    device = with_zones(small(), clusters=((0.0, 0.0), (0.1, 1e12)))
    with pytest.raises(ValueError, match=r"no more than 256 pixels \\(the reach of clusters\\)"):
        zone_fields(build_scene(*tables, FLAT, device), 1)
    # 256 pixels are taken, and so is a zone that is not correlated at all
'''),
])
print("written")

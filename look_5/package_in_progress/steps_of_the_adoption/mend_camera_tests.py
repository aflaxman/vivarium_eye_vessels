from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(name, pairs):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:90])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


put(
    "tests/test_octa_acquire.py",
    [
        (
            """            r"'noise\\.1\\.corr_slow_px' of",
        ),
""",
            """            r"'noise\\.1\\.corr_slow_px' of",
        ),
        (
            tables,
            noisy(small(), 1, clusters=(0.1, 2570.0)),
            NOISY,
            r"'noise\\.1\\.clusters' of",
        ),
""",
        ),
        (
            """        (few, noisy(device, 1, corr_slow_px=257.0), 1, NOISY, None),
""",
            """        (few, noisy(device, 1, corr_slow_px=257.0), 1, NOISY, None),
        (few, noisy(device, 0, clusters=(0.1, 2570.0)), 1, NOISY, None),
""",
        ),
    ],
)
put(
    "tests/test_octa_forms.py",
    [
        (
            """        ("noise", "thin_power", -0.1, "takes a number of 0 or more"),
""",
            """        ("noise", "thin_power", -0.1, "takes a number from 0 to 10"),
        ("noise", "thin_power", 10.1, "takes a number from 0 to 10"),
""",
        ),
    ],
)
put(
    "tests/test_octa_compose.py",
    [
        (
            """def test_a_part_of_the_field_of_a_noise_zone_is_common_to_a_row() -> None:
""",
            """@pytest.mark.parametrize("share", [0.07, 0.3, 0.41])
def test_a_field_of_clusters_and_rows_alone_is_a_field(share: float) -> None:
    \"\"\"The two shares may make 1 together, and the last digit of what they leave can lie
    below 0: the field is then that of the clusters and the rows, a number at every place.\"\"\"
    device = with_zones(
        small("plex_3mm"), clusters=((share, 60.0), (0.0, 0.0)), rows=(1.0 - share, 0.0)
    )

    field, _ = zone_fields(build_scene(*om.empty_field(1.0), FLAT, device), 79)

    drawn = generator(79, "noise", 1, 0).standard_normal((100, 100))
    evened = ndimage.gaussian_filter(drawn, 6.0, mode="wrap")
    of_rows = generator(79, "noise", 2, 0).standard_normal((100, 1))
    expected = math.sqrt(share) * evened / evened.std() + math.sqrt(1.0 - share) * of_rows
    assert ndtri(field) == pytest.approx(expected, abs=1e-6)


def test_a_part_of_the_field_of_a_noise_zone_is_common_to_a_row() -> None:
""",
        ),
    ],
)

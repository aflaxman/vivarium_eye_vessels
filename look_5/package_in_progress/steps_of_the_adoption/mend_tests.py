"""What the reviewer of the tests found on 26 Dec."""
from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(name, pairs):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:100])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


put(
    "tests/test_octa_forms.py",
    [
        (
            """eye drifts, so that every B-scan of a volume lies a little aside of the one before it
(``drift_um``, ``drift_even``, ``drift_back``).
""",
            """eye drifts, so that every B-scan of a volume lies a little aside of the one before it
(``drift_um``, ``drift_even``, ``drift_back``); and three of the static noise of a zone, which
comes in clusters (``clusters``), has a part that every row has in common (``rows``) and is
the stronger the less tissue of the zone a slab holds (``thin_power``).
""",
        ),
        (
            """(``tests/test_octa_motion.py``), the composition of a slab that loses a share of its flow
number by number with the composition (``tests/test_octa_compose.py``), and the preset
""",
            """(``tests/test_octa_motion.py``), the composition of a slab that loses a share of its flow
number by number and the rules of the three forms of the noise with the composition
(``tests/test_octa_compose.py``), and the preset
""",
        ),
        (
            """def test_the_ends_of_the_ranges_are_taken_and_computed_with() -> None:
""",
            """def test_the_clusters_and_the_rows_of_a_zone_share_one_variance() -> None:
    \"\"\"Each of the two shares may be as large as the other leaves room for, and no larger:
    with more than 1 together the noise would have another law than the zone says.\"\"\"
    zone = PRESETS["plex_3mm"].noise[0]
    for share, rows in ((0.6, 0.4), (0.07, 0.93), (0.0, 1.0)):
        whole = dataclasses.replace(zone, clusters=(share, 60.0), rows=rows)
        assert whole.clusters[0] + whole.rows == 1.0
    for share, rows in ((0.6, 0.5), (0.01, 1.0), (0.9, 0.11)):
        with pytest.raises(ValueError, match="'clusters' and 'rows' .* no more than 1 together"):
            dataclasses.replace(zone, clusters=(share, 60.0), rows=rows)


def test_the_ends_of_the_ranges_are_taken_and_computed_with() -> None:
""",
        ),
    ],
)
put("tests/test_octa_presets.py", [("        assert abs(real - made) < 0.4\n", "        assert abs(real - made) < 0.3\n")])
put(
    "tests/octa_helpers.py",
    [
        (
            """    to be seen: a noise that comes in clusters and is stronger where the tissue is thin, a slab that loses a share of its flow under the vessels above, one that
""",
            """    to be seen: a noise that comes in clusters, has a part that every row has in common and
    is stronger where the tissue is thin, a slab that loses a share of its flow under the
    vessels above, one that
""",
        ),
    ],
)
put(
    "tests/test_retina_layers.py",
    [
        (
            """            assert bumps[1] / bumps[0] == pytest.approx(factor, rel=0.03)
""",
            """            assert bumps[1] / bumps[0] == pytest.approx(factor, rel=0.03)
            # every layer of the inner retina on the slope of the pit, the nerve fibres too,
            # which lie in their bundles as they did: the thickness at r where it was that at
            # r / (1 + q cos 2t), as far as the place itself is no part of the rule
            slope = np.linspace(0.15, 0.6, 46)
            at = slope * np.cos(theta), slope * np.sin(theta)
            was = at[0] / factor, at[1] / factor
            for name in ("gcl", "ipl", "inl"):
                now, before = model.thickness(*at)[name], round_.thickness(*was)[name]
                np.testing.assert_allclose(now, before, atol=6e-4)
            fibres = model.thickness(*at)["nfl"]
            assert (np.sign(fibres - round_.thickness(*at)["nfl"]) == -np.sign(factor - 1)).all()
""",
        ),
    ],
)

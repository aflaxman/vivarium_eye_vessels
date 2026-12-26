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
    "src/vivarium_eye_vessels/retina/layers.py",
    [
        (
            """# threads. And the pit is longer along the horizontal, but not the avascular zone: the dark
# middle of four published pictures of the deep slab is 1.31 times as wide as high (from its
# second moments)
# and that of the superficial slab 1.05 times; of nine pictures of the model that of the deep
# slab is so 1.25 times, and 1.09 times without this, and that of the superficial slab
# 1.13 times.
""",
            """# threads. And the pit is longer along the horizontal, but not the avascular zone: the dark
# middle of four published pictures of the deep slab is 1.31 times as wide as high (from its
# second moments) and that of the superficial slab 1.05 times; of nine pictures of the model
# that of the deep slab is so 1.25 times, and 1.09 times without this, and that of the
# superficial slab 1.13 times.
""",
        ),
    ],
)
put(
    "docs/model.md",
    [
        (
            """With `pit_oval` the pit is wider than high: its radial scale in the direction t from the fovea, 0
being the horizontal, is multiplied by 1 + 0.09 cos 2t. The smooth contour of the avascular zone,
and any line inside it, is that of the same retina without this, so that the zone stays as round as
it was; every surface, and the lines at which the two deeper beds begin, are oval with the pit.
""",
            """With `pit_oval` the pit is longer along the horizontal through the fovea than along the vertical:
its radial scale in the direction t from the fovea, 0 being the horizontal, is multiplied by
1 + 0.09 cos 2t. The smooth contour of the avascular zone, and any line inside it, is that of the
same retina without this, so that the zone stays as round as it was; every surface, and the lines at
which the two deeper beds begin, are oval with the pit, and are held at that contour where a larger
number would bring them within it.
""",
        ),
        ("(`layers.SIDE_TREE_LAYERS`, 12.2): the pit is wider than high, the\n", "(`layers.SIDE_TREE_LAYERS`, 12.2): the pit is longer along the horizontal, the\n"),
    ],
)
put(
    "tests/test_retina_layers.py",
    [
        (
            """def test_an_oval_pit_is_as_much_wider_than_high_as_its_number_says() -> None:
""",
            """@pytest.mark.parametrize("oval", [0.03, 0.09, 0.3, 0.5, -0.5])
def test_no_oval_pit_brings_a_deeper_bed_into_the_avascular_zone(oval: float) -> None:
    \"\"\"An oval pit draws the lines at which the two deeper beds begin inwards on two sides,
    and the avascular zone does not follow it. The lines are held at the smooth contour of
    the zone: with the layers of side trees, which begin these beds 32 and 40 um beyond the
    critical thickness, and with the defaults, which begin the intermediate one 2 um beyond
    it. Where they lie outside it they are where the oval retina has the thickness.\"\"\"
    theta = np.linspace(-np.pi, np.pi, 361)
    held = 0
    for seed in (SEED, 11, 2003):
        for of_side_trees in (False, True):
            more = {**(layers.SIDE_TREE_LAYERS if of_side_trees else {}), "pit_oval": oval}
            model = layers_of(seed, more)
            zone = model.zone_radius(theta)
            for bed in ("rise_icp", "rise_dcp"):
                extra = float(model.params[bed][2])
                line = model.zone_radius(theta, extra)
                assert (line >= zone).all()
                outside = line > zone
                held += int((~outside).sum())
                inner = model.boundaries(line * np.cos(theta), line * np.sin(theta))
                thickness = 1e3 * inner["z_opl_onl"][outside]
                assert thickness == pytest.approx(model.traits["t_crit"] + extra, abs=1e-6)
    assert (held > 0) == (abs(oval) > 0.02)


def test_an_oval_pit_is_as_much_wider_than_high_as_its_number_says() -> None:
""",
        ),
    ],
)

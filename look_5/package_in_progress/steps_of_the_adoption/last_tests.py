from pathlib import Path

WT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")


def put(name, pairs):
    path = WT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:80])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


put(
    "tests/test_octa_acquire.py",
    [
        (
            """        levels_v = display.black + (white - display.black) * np.linspace(-0.2, 1.6, 2001)
        grey = grey_levels(levels_v, display.black, white, display.gamma, display.levels)
""",
            """        # at equal steps of grey, so that a gamma below 1 passes over no level near the black
        steps = np.linspace(-0.2, 1.6, 2001)
        of_range = np.sign(steps) * np.abs(steps) ** (1.0 / display.gamma)
        levels_v = display.black + (white - display.black) * of_range
        grey = grey_levels(levels_v, display.black, white, display.gamma, display.levels)
""",
        ),
        (
            """    pairs = ("scale_per_um", "background_wide", "removal_near", "removal_noise")
    as_lists = dict.fromkeys((*pairs, "removal_background", "foot_grey"), nothing)
    assert written["forms"] == {**record["forms"], **as_lists}
""",
            """    pairs = ("scale_per_um", "background_wide", "removal_near", "removal_noise")
    more = ("removal_background", "foot_grey", "rows", "thin_power")
    as_lists = {**dict.fromkeys((*pairs, *more), nothing), "clusters": [nothing, nothing]}
    assert written["forms"] == {**record["forms"], **as_lists}
""",
        ),
    ],
)
put(
    "tests/test_octa_dataset.py",
    [
        (
            """            shown = max(0.0, -black / (scan["white"] - black))
            assert display["gamma"] == 1.0
""",
            """            shown = max(0.0, -black / (scan["white"] - black)) ** display["gamma"]
""",
        ),
    ],
)
put(
    "src/vivarium_eye_vessels/octa/dataset.py",
    [
        (
            """_NUMBERS_OF_SIDE_TREES = (
    "side_tree_",
    "line_",
    "middle_",
""",
            """_NUMBERS_OF_SIDE_TREES = (
    "side_tree_",
    "line_",
    "superficial_patch_",
    "middle_",
""",
        ),
    ],
)
put(
    "docs/model.md",
    [
        (
            """superficial bed in lines (`line_`), 50 in which the two deeper beds in lines differ from it
(`middle_`, `deep_line_`, `deep_edge_`, `deep_patch_`), 24 of the crowns (`crown_`) and one of the
vessels between the beds (`pathway_lumen`).""",
            """superficial bed in lines (`line_`) and 2 more of it (`superficial_patch_`), 50 in which the two
deeper beds in lines differ from it (`middle_`, `deep_line_`, `deep_edge_`, `deep_patch_`), 24 of
the crowns (`crown_`) and one of the vessels between the beds (`pathway_lumen`).""",
        ),
        (
            """trees, of the beds in lines or of the crowns (names that begin with `side_tree_`, `line_`,
`middle_`, `deep_line_`, `deep_edge_`, `deep_patch_` or `crown_`) it names them and says that what
""",
            """trees, of the beds in lines or of the crowns (names that begin with `side_tree_`, `line_`,
`superficial_patch_`, `middle_`, `deep_line_`, `deep_edge_`, `deep_patch_` or `crown_`) it names
them and says that what
""",
        ),
    ],
)

"""The spread of the black of plex_3mm_matched: a share of the white, and what it shows under a bent display."""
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
    "src/vivarium_eye_vessels/octa/presets.py",
    [
        (
            """# What the matched preset brings: as many grey levels under its own white as that spread is
# under the white of the preset that it was made from, to three digits. It is computed from
# the two whites, and a white that is set anew sets it anew.
""",
            """

def _empty_ground(name: str, black_shift: float) -> int:
    \"\"\"The grey of a place without any signal in a scan whose black lies ``black_shift`` V
    aside of that of the display of a preset.\"\"\"
    display = PRESETS[name].display
    black = display.black + black_shift
    shown = max(0.0, -black) / (display.white - black)
    return round(255.0 * shown**display.gamma)


# What the matched preset brings: the same share of its own white as that spread is of the
# white of the preset that it was made from, to three digits. It is computed from the two
# whites, and a white that is set anew sets it anew.
""",
        ),
        (
            """    f"for every device and is {255.0 * _BLACK_SHIFT_SD / _WHITE_BEFORE:.1f} grey levels "
    f"under the white of {_MATCHED_FROM}, {_WHITE_BEFORE:g} V: as many under the white of "
    f"this preset, {_WHITE:g} V, are {_BLACK_SHIFT_SD:g} x {_WHITE:g} / {_WHITE_BEFORE:g} = "
    f"{_OF_THE_BLACK:g} V. The {_BLACK_SHIFT_SD:g} V would be "
    f"{255.0 * _BLACK_SHIFT_SD / _WHITE:.1f} grey levels here, and a scan whose black it "
    "lays below 0 by one of its standard deviations would show at that grey what the "
    "display takes off to black, which is a large part of a nominal picture. How far the "
    "black of two scans of the device lies apart has not been measured."
""",
            """    f"for every device: the same share of the white of this preset, {_WHITE:g} V, as it is "
    f"of the white of {_MATCHED_FROM}, {_WHITE_BEFORE:g} V, {_BLACK_SHIFT_SD:g} x {_WHITE:g} / "
    f"{_WHITE_BEFORE:g} = {_OF_THE_BLACK:g} V. That is no equal number of grey levels, since "
    "the display of this preset is bent and its black lies above 0. In a scan whose black is "
    "two standard deviations low a place without any signal, as a large part of a nominal "
    f"picture is, has the grey {_empty_ground(_MATCHED, -2.0 * _OF_THE_BLACK)} here and "
    f"{_empty_ground(_MATCHED_FROM, -2.0 * _BLACK_SHIFT_SD)} under {_MATCHED_FROM}, and with "
    f"the {_BLACK_SHIFT_SD:g} V it would have {_empty_ground(_MATCHED, -2.0 * _BLACK_SHIFT_SD)} "
    "here. How far the black of two scans of the device lies apart has not been measured."
""",
        ),
    ],
)
put(
    "tests/test_octa_randomise.py",
    [
        (
            """# randomiser, but for the preset whose white lies below that of its device, which has as
# many grey levels of it under its own white, to three digits.
""",
            """# randomiser, but for the preset whose white lies below that of its device, which has the
# same share of its own white, to three digits.
""",
        ),
        (
            """def test_the_black_of_a_preset_with_a_lower_white_moves_by_as_many_grey_levels() -> None:
    \"\"\"A shift of the black is so many V, and what it is in a picture hangs on the white.
    The 0.01 V of the randomiser are 2.4 grey levels under the white of ``plex_3mm`` and
    would be several times as many under that of ``plex_3mm_matched``, which is far lower.
    That preset brings as many levels as the other has, to three digits, whatever its
    white is, and its entry of evidence has the two whites and what is made of them.\"\"\"
    of_plex, of_matched = (PRESETS[name].display for name in ("plex_3mm", "plex_3mm_matched"))
    assert of_plex.black == of_matched.black == 0.0 and of_plex.gamma == of_matched.gamma
    assert of_matched.white < 0.5 * of_plex.white
""",
            """def test_the_black_of_a_preset_with_a_lower_white_moves_by_the_same_share_of_it() -> None:
    \"\"\"A shift of the black is so many V, and what it is in a picture hangs on the display.
    ``plex_3mm_matched``, whose white lies far below that of ``plex_3mm``, brings the same
    share of its white, to three digits, whatever that is. Its entry of evidence has the two
    whites, what is made of them, and the grey that a place without any signal has in a scan
    whose black lies two standard deviations low: under either preset, and under this one
    with the spread of the other.\"\"\"
    of_plex, of_matched = (PRESETS[name].display for name in ("plex_3mm", "plex_3mm_matched"))
    assert of_plex.black == 0.0 <= of_matched.black
    assert of_matched.white < 0.5 * of_plex.white
""",
        ),
        (
            """    levels = {
        name: 255.0 * BLACK_SHIFT_SD[name] / PRESETS[name].display.white
        for name in ("plex_3mm", "plex_3mm_matched")
    }
    assert levels["plex_3mm_matched"] == pytest.approx(levels["plex_3mm"], rel=5e-3)
    assert presets._BLACK_SHIFT_SD == NUMBERS["black_shift_sd"]
""",
            """    assert presets._BLACK_SHIFT_SD == NUMBERS["black_shift_sd"]
""",
        ),
        (
            """        r"D: derived from the spread of the randomiser, 0\\.01 V, .* and is ([\\d.]+) grey "
        r"levels under the white of plex_3mm, ([\\d.]+) V: as many under the white of this "
        r"preset, ([\\d.]+) V, are 0\\.01 x ([\\d.]+) / ([\\d.]+) = ([\\d.]+) V\\. The 0\\.01 V "
        r"would be ([\\d.]+) grey levels here",
        entry,
    )
    assert said
    as_told, white, low, times, over, number, would_be = (float(one) for one in said.groups())
    assert (white, low, times, over, number) == (
        of_plex.white,
        of_matched.white,
        of_matched.white,
        of_plex.white,
        brought,
    )
    assert as_told == pytest.approx(levels["plex_3mm"], abs=0.05)
    assert would_be == pytest.approx(255.0 * 0.01 / of_matched.white, abs=0.05)
    assert entry.endswith("lies apart has not been measured.")
""",
            """        r"D: derived from the spread of the randomiser, 0\\.01 V, .* of the white of this "
        r"preset, ([\\d.]+) V, as it is of the white of plex_3mm, ([\\d.]+) V, 0\\.01 x ([\\d.]+) "
        r"/ ([\\d.]+) = ([\\d.]+) V\\. .* has the grey (\\d+) here and (\\d+) under plex_3mm, and "
        r"with the 0\\.01 V it would have (\\d+) here",
        entry,
    )
    assert said
    low, white, times, over, number, *greys = (float(one) for one in said.groups())
    assert (low, white, times, over, number) == (
        of_matched.white,
        of_plex.white,
        of_matched.white,
        of_plex.white,
        brought,
    )
    expected = [
        int(grey_levels(np.zeros(1), black, display.white, display.gamma, display.levels)[0])
        for display, black in (
            (of_matched, of_matched.black - 2.0 * brought),
            (of_plex, of_plex.black - 0.02),
            (of_matched, of_matched.black - 0.02),
        )
    ]
    assert greys == expected and expected[2] > 2 * expected[0] > 0
    assert entry.endswith("lies apart has not been measured.")
""",
        ),
    ],
)
put(
    "CHANGELOG.rst",
    [
        (
            """   - **The black of its scans** moves by as many grey levels under its
     white as the 0.01 V of the randomiser are under that of
     ``plex_3mm`` (``presets.RANDOMISER``); the package computes the
     number from the two whites
""",
            """   - **The black of its scans** moves by the same share of its white
     as the 0.01 V of the randomiser are of that of ``plex_3mm``
     (``presets.RANDOMISER``); the package computes the number from the
     two whites
""",
        ),
    ],
)

"""Where the networks of the three designs are, by a common name of the field."""

from __future__ import annotations

from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
DESIGN = OCTA / "design"
JUDGING = DESIGN / "judging"
WORK = JUDGING / "anatomy_work"
RESTRICTED_SHEETS = OCTA / "restricted" / "_sheets" / "judging"

DESIGNS = ("mesh", "units", "growth")

# name of the field -> (seed, centre of the field in mm, side in mm)
FIELDS = {
    "fovea3_2001": (2001, (0.0, 0.0), 3.0),
    "fovea3_57": (57, (0.0, 0.0), 3.0),
    "fovea6_2001": (2001, (0.0, 0.0), 6.0),
    "disc_57": (57, None, 4.5),  # centre is the disc of the eye
    "temporal_2001": (2001, (-4.2426, 4.2426), 3.0),
}

SOURCES = {
    "mesh": {
        "fovea3_2001": DESIGN / "mesh/networks/2001_fovea3",
        "fovea3_57": DESIGN / "mesh/networks/57_fovea3",
        "fovea6_2001": DESIGN / "mesh/networks/2001_fovea6",
        "disc_57": DESIGN / "mesh/networks/57_disc4p5",
        "temporal_2001": DESIGN / "mesh/networks/2001_temporal_superior3",
    },
    "units": {
        "fovea3_2001": DESIGN / "units/networks/2001_fovea3mm",
        "fovea3_57": DESIGN / "units/networks/57_fovea3mm",
        "fovea6_2001": DESIGN / "units/networks/2001_fovea6mm",
        "disc_57": DESIGN / "units/networks/57_disc4p5mm",
        "temporal_2001": DESIGN / "units/networks/2001_temporalsuperior3mm",
    },
    "growth": {
        "fovea3_2001": DESIGN / "growth/networks/2001_fovea3",
        "fovea3_57": DESIGN / "growth/networks/57_fovea3",
        "fovea6_2001": DESIGN / "growth/networks/2001_fovea6",
        "disc_57": DESIGN / "growth/networks/57_disc4.5",
        "temporal_2001": DESIGN / "growth/networks/2001_temporal3",
    },
}

# Further eyes: 4 x 4 mm fields at (0.5, 0) of seeds 1 to 6 and 57. The design 'growth' delivered
# them (networks/more); for 'mesh' and 'units' the judge built them with unchanged copies of the
# prototypes (build_more.sh), after checking that those copies rebuild the delivered 3 mm field of
# seed 2001 byte for byte.
MORE_SEEDS = (1, 2, 3, 4, 5, 6, 57)
for _seed in MORE_SEEDS:
    SOURCES["growth"][f"macula4_{_seed}"] = DESIGN / f"growth/networks/more/{_seed}_macula4"

# The measurements read the judge's own copies (snapshot.py), so that all of them are of one
# version of each network even while a designer is still rebuilding.
NETWORKS = {design: {name: WORK / "snapshot" / design / name for name in table} for design, table in SOURCES.items()}
for _design in ("mesh", "units"):
    for _seed in MORE_SEEDS:
        NETWORKS[_design][f"macula4_{_seed}"] = WORK / "more" / _design / f"macula4_{_seed}"
for _design in DESIGNS:
    NETWORKS[_design]["rebuilt_fovea3_2001"] = WORK / "more" / _design / "rebuilt_fovea3_2001"

# the eight eyes on which every design is measured: seed -> name of the network that holds its macula
EIGHT_EYES = {2001: "fovea6_2001", 57: "macula4_57", 1: "macula4_1", 2: "macula4_2", 3: "macula4_3", 4: "macula4_4", 5: "macula4_5", 6: "macula4_6"}

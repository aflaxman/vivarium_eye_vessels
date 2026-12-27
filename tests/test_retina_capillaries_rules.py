"""The three requirements of a field of capillary beds, as tests on eyes that the package
grows itself.

- **The same tissue in every field.** Where two fields of one eye overlap, every piece of
  the one is a piece of the other: the same two ends, the same lumen, the same labels.
- **Randomness fixed in the tissue.** Every choice is a hash of whole numbers that name
  something in the tissue, so the same field is the same bytes from every process.
- **A bounded reach.** A field is built on a halo of tissue beyond what it saves, and what
  it saves does not change when the halo is made wider.

With them stand the cost of a field, the bound of the removal of what lies on no way,
and the refusal of a field that its halo cannot hold. The fields of one eye that the
whole session shares are those of ``conftest.py``; every other field is built here, and
the whole file is about twenty-five builds of a field and three grown eyes: some minutes.
The third eye is that of the test of the greatest gap of a seed candidate: it is grown,
and its field is built four times, in processes of their own, and nothing of it stands in
the process of the tests.

What a network draws of the node table has two rules: every row, or kept segments and
stems. The fields here are built under the rule that is in force; the small field is
held to the three requirements under the other rule as well, so that both are held
whichever is the default.

What is held to the last bit here is held within one process or between processes of one
machine. Between machines a bed can differ in a few nodes of ten thousand, because growth
turns the last digit of an exponential into another course of a capillary; the test of
another numerical environment stands with the tests of a field
(``test_retina_capillaries.py``).
"""

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest
from conftest import (
    FOVEA_FIELD,
    PEAK_OF_A_PROCESS,
    SMALL_FIELD,
    TEMPORAL_FIELD,
    Eye,
    FieldsOfAnEye,
    field_in_a_process,
)

from vivarium_eye_vessels.retina import bed_params, capillaries, interchange, wiring

Network = tuple[pd.DataFrame, pd.DataFrame, dict[str, Any], dict[str, np.ndarray]]

NERVE_FIBRE = 0
# Two more fields of the eye of the fixtures: one about the fovea inside the field of
# 3 mm, and one that neither holds the small field nor is held by it.
INNER_FIELD = ((0.0, 0.0), 1.2)
OTHER_FIELD = ((-0.5, 0.2), 1.5)
# The halo that a field has by default, stated here a second time, and the wider one
# against which the reach of the rules is held (mm).
DEFAULT_HALO = 1.5
WIDE_HALO = 2.0
# The field on which the greatest gap of a seed candidate is held: a third eye, a field of
# it far from its fovea, and a halo whose box holds a candidate, 3.7 mm superior of the
# centre of the field, that the box of the default halo does not hold (mm).
SEED_OF_THE_FAR_EYE = 2007
FAR_FIELD = ((1.5, 5.2), 1.5)
WIDEST_HALO = 3.0
# What a piece is in two fields that hold it: its two ends, the lumen and the labels.
PIECE = [
    ("xa", "f8"),
    ("ya", "f8"),
    ("da", "f8"),
    ("xb", "f8"),
    ("yb", "f8"),
    ("db", "f8"),
    ("radius", "f8"),
    ("role", "i8"),
    ("kind", "i8"),
    ("bed", "i8"),
    ("pathway", "i8"),
    ("tree_segment", "i8"),
    ("tree_node_a", "i8"),
    ("tree_node_b", "i8"),
]


def saved_square(meta: dict[str, Any]) -> tuple[float, float, float, float]:
    """The square of field and margin that a network saves: x0, x1, y0, y1 in mm."""
    of_field = meta["field"]
    (cx, cy), half = of_field["centre"], of_field["side"] / 2 + of_field["margin"]
    return cx - half, cx + half, cy - half, cy + half


def middles_within(
    network: Network, square: tuple[float, float, float, float]
) -> tuple[np.ndarray, np.ndarray]:
    """Which pieces of a network have their middle, rounded to 1 nm, in a square, as the
    format decides what a field saves; and how far inside the square each middle lies
    (mm, negative outside)."""
    nodes, segments = network[:2]
    a, b = segments["a"].to_numpy(), segments["b"].to_numpy()
    inside = np.ones(len(a), dtype=bool)
    depth = np.full(len(a), np.inf)
    for name, low, high in (("x", *square[:2]), ("y", *square[2:])):
        at = nodes[name].to_numpy()
        middle = (at[a] + at[b]) / 2
        rounded = np.rint(interchange.NM_PER_MM * middle)
        inside &= rounded >= np.rint(interchange.NM_PER_MM * low)
        inside &= rounded <= np.rint(interchange.NM_PER_MM * high)
        depth = np.minimum(depth, np.minimum(middle - low, high - middle))
    return inside, depth


def pieces_as_they_are(network: Network, which: np.ndarray) -> np.ndarray:
    """Pieces of a network as rows that are the same in every field that holds them:
    the places of the two ends, the end first whose (x, y, depth) is the smaller, with
    the row of the node table that each end is, the lumen and the labels. The rows are
    in the order of their places."""
    nodes, segments = network[:2]
    a, b = segments["a"].to_numpy()[which], segments["b"].to_numpy()[which]
    place = nodes[["x", "y", "depth"]].to_numpy()
    later = np.zeros(len(a), dtype=bool)
    decided = np.zeros(len(a), dtype=bool)
    for column in range(3):
        later |= ~decided & (place[b, column] < place[a, column])
        decided |= place[b, column] != place[a, column]
    first, second = np.where(later, b, a), np.where(later, a, b)
    rows = np.empty(len(a), dtype=PIECE)
    for name, column in (("x", 0), ("y", 1), ("d", 2)):
        rows[f"{name}a"], rows[f"{name}b"] = place[first, column], place[second, column]
    for name in ("radius", "role", "kind", "bed", "pathway", "tree_segment"):
        rows[name] = segments[name].to_numpy()[which]
    tree_node = nodes["tree_node"].to_numpy()
    rows["tree_node_a"], rows["tree_node_b"] = tree_node[first], tree_node[second]
    return rows


def whole_strands(network: Network) -> np.ndarray:
    """The numbers of the strands of a network that it holds whole: no end of the
    strand is a node at which nothing else stands, which is where the square that the
    network saves cut a vessel."""
    nodes, segments = network[:2]
    a, b, strand = (segments[name].to_numpy() for name in ("a", "b", "strand"))
    made = strand >= 0
    degree = np.bincount(np.r_[a, b], minlength=len(nodes))
    of_strand = np.r_[strand[made], strand[made]]
    node = np.r_[a[made], b[made]]
    pairs, times = np.unique(np.column_stack([of_strand, node]), axis=0, return_counts=True)
    ends = pairs[times == 1]
    cut = np.unique(ends[degree[ends[:, 1]] == 1, 0])
    return np.setdiff1d(np.unique(strand[made]), cut)


def same_tissue(first: Network, second: Network) -> dict[str, Any]:
    """Two fields of one eye, held together where one saves what the other saves.

    Every piece of one field whose middle lies in what the other saves has to be a piece
    of the other, with the same two ends, lumen and labels, to the last bit. Given:

    ``pieces``
        the number of pieces of the first field that lie in what the second saves;
    ``alone``
        the pieces that only one of the two fields has there, as rows of
        :func:`pieces_as_they_are` with one more column, how far inside what both
        save the piece lies (``inside``, mm), in the order of (x, y, depth);
    ``other_strand``
        the number of pieces that both have under two numbers of a strand, and
        ``whole_under_two_numbers`` those of them whose strand both fields hold whole,
        which must be none: a strand that the saved square of a field cuts is named by
        what the field built beyond it, and two fields can name it otherwise;
    ``grid``
        whether the layer grids are equal on the points that both have, and how many
        such points there are; ``outline``: whether both give the same polygon of the
        terminal ring, or both none.
    """
    square, other_square = saved_square(first[2]), saved_square(second[2])
    both = (
        max(square[0], other_square[0]),
        min(square[1], other_square[1]),
        max(square[2], other_square[2]),
        min(square[3], other_square[3]),
    )
    in_second, depth = middles_within(first, other_square)
    in_first, other_depth = middles_within(second, square)
    mine = pieces_as_they_are(first, in_second)
    theirs = pieces_as_they_are(second, in_first)
    order, other_order = np.argsort(mine, order=None), np.argsort(theirs, order=None)
    mine, theirs = mine[order], theirs[other_order]
    lone = ~np.isin(mine, theirs)
    other_lone = ~np.isin(theirs, mine)
    inside = np.r_[
        middles_within(first, both)[1][in_second][order][lone],
        middles_within(second, both)[1][in_first][other_order][other_lone],
    ]
    alone = np.empty(len(inside), dtype=[*PIECE, ("inside", "f8")])
    for name, _ in PIECE:
        alone[name] = np.r_[mine[name][lone], theirs[name][other_lone]]
    alone["inside"] = inside
    alone = alone[np.argsort(alone, order=["xa", "ya", "da"])]

    found: dict[str, Any] = {"pieces": int(in_second.sum()), "alone": alone}
    strand = first[1]["strand"].to_numpy()[in_second][order][~lone]
    other_strand = second[1]["strand"].to_numpy()[in_first][other_order][~other_lone]
    differs = strand != other_strand
    whole = np.isin(strand, whole_strands(first)) & np.isin(
        other_strand, whole_strands(second)
    )
    found["other_strand"] = int(differs.sum())
    found["whole_under_two_numbers"] = int((differs & whole).sum())
    found["whole_strands"] = int(len(np.unique(strand[whole])))

    grid, other_grid = first[3], second[3]
    _, at_x, other_x = np.intersect1d(grid["x"], other_grid["x"], return_indices=True)
    _, at_y, other_y = np.intersect1d(grid["y"], other_grid["y"], return_indices=True)
    found["grid"] = (
        all(
            np.array_equal(
                grid[name][np.ix_(at_y, at_x)], other_grid[name][np.ix_(other_y, other_x)]
            )
            for name in interchange.SURFACES
        ),
        len(at_x) * len(at_y),
    )
    found["outline"] = (
        first[2]["avascular_zone"]["outline_mm"] == second[2]["avascular_zone"]["outline_mm"]
    )
    return found


def first_alone(alone: np.ndarray) -> str:
    """The first piece, in the order of (x, y, depth), that only one of two fields
    has: its place, its bed and its role, in words."""
    if len(alone) == 0:
        return "no piece is in one field alone"
    row = alone[0]
    role = interchange.ROLES[int(row["role"])]
    return (
        f"{len(alone)} pieces are in one field alone; the first, in the order of (x, y, "
        f"depth), runs from ({row['xa']}, {row['ya']}, {row['da']}) to ({row['xb']}, "
        f"{row['yb']}, {row['db']}): bed {row['bed']}, role {row['role']} ({role}), "
        f"radius {row['radius']}, {row['inside']:.4f} mm inside what both fields save"
    )


def tables_are_the_same(first: Network, second: Network) -> None:
    """Hold two networks to each other in what they save: nodes, segments and layer
    grid bit for bit, and the outline of the terminal ring."""
    pd.testing.assert_frame_equal(first[0], second[0], check_exact=True)
    pd.testing.assert_frame_equal(first[1], second[1], check_exact=True)
    assert list(first[3]) == list(second[3])
    for name in first[3]:
        np.testing.assert_array_equal(first[3][name], second[3][name], err_msg=name)
    assert first[2]["avascular_zone"] == second[2]["avascular_zone"]


#######################################
# The same tissue in every field      #
#######################################

# The pairs of fields that are held together: a field at a centre on no lattice in the
# field that holds it, a field at the same centre in the field that holds it, and two
# fields neither of which holds the other.
PAIRS = (("small", "fovea"), ("inner", "fovea"), ("other", "small"))


@pytest.fixture(scope="module")
def fields_of_the_eye(
    fovea_field: Any, small_field: Any, capillary_eye: Eye, capillary_plan: wiring.EyePlan
) -> dict[str, Network]:
    """Four fields of the eye of the fixtures, built with the defaults: the two
    fixtures at the fovea and beside it, and two more."""
    networks = {"fovea": fovea_field.result, "small": small_field.result}
    for name, (centre, side) in (("inner", INNER_FIELD), ("other", OTHER_FIELD)):
        networks[name] = capillaries.network(
            *capillary_eye, centre, side, plan=capillary_plan
        )
    return networks


def held_together(first: Network, second: Network) -> None:
    """Hold two fields of one eye together where both save tissue: every piece has to
    be in both, in every bed and in the margins as in the fields proper, no strand
    that both hold whole has two numbers, the layer grids agree on the points that
    both have, and both give the same polygon of the terminal ring."""
    found = same_tissue(first, second)
    alone = found["alone"]
    of_nerve_fibre = alone["bed"] == NERVE_FIBRE
    print(
        f"\n{found['pieces']} pieces where both fields save; {len(alone)} in one field "
        f"alone, {int(of_nerve_fibre.sum())} of them of the nerve fibre bed; "
        f"{found['other_strand']} pieces under two numbers of a strand"
    )
    assert found["pieces"] > 10_000 and found["whole_strands"] > 1_000
    assert not len(alone), first_alone(alone)
    assert found["whole_under_two_numbers"] == 0
    same_grid, points = found["grid"]
    assert same_grid and points > 5_000
    assert found["outline"] and first[2]["avascular_zone"]["outline_mm"] is not None


@pytest.mark.parametrize("one, other", PAIRS)
def test_two_fields_of_an_eye_hold_the_same_tissue(
    one: str, other: str, fields_of_the_eye: dict[str, Network]
) -> None:
    """Every piece of a field whose middle lies in what another field saves is a piece
    of that field: both ends and the lumen equal to the last bit, the same role, kind,
    bed and pathway, and the same rows of the node table. A strand that both fields
    hold whole has one number in both. The layer grids are equal on the points that
    they share, and the polygon of the terminal ring is the same.

    That holds in every bed and in the margins as in the fields proper. The bed of the
    nerve fibre layer is the one that reads farthest: an end of one of its capillaries
    can be tied 1.0 mm and more from what decides it, and with a halo of 1.0 mm pieces
    of that bed differed between two fields in a margin. With the halo of 1.5 mm that a
    field has by default nothing differs, and a piece that only one of two fields has
    is refused wherever it lies."""
    first, second = fields_of_the_eye[one], fields_of_the_eye[other]
    assert first[2]["field"]["built_beyond"] == second[2]["field"]["built_beyond"]
    assert first[2]["field"]["built_beyond"] == bed_params.PARAMS["halo"] == DEFAULT_HALO
    held_together(first, second)
    assert (first[1]["bed"] == NERVE_FIBRE).any() or (second[1]["bed"] == NERVE_FIBRE).any()


def test_with_a_halo_of_half_a_millimetre_two_fields_differ_and_the_test_sees_it(
    fields_of_the_eye: dict[str, Network], capillary_eye: Eye
) -> None:
    """What the halo is for, seen from the other side: built with a halo of 0.5 mm, less
    than growth reads, the small field is no part of the field at the fovea that was
    built with the default halo. Pieces near its border differ, the comparison lists
    them, and none of them lies deeper in what it saves than a rule can read from
    beyond the smaller box."""
    centre, side = SMALL_FIELD
    short = capillaries.network(*capillary_eye, centre, side, {"halo": 0.5})
    assert short[2]["field"]["built_beyond"] == 0.5

    found = same_tissue(short, fields_of_the_eye["fovea"])

    alone = found["alone"]
    assert len(alone) > 10 and "pieces are in one field alone" in first_alone(alone)
    with pytest.raises(AssertionError, match="pieces are in one field alone"):
        held_together(short, fields_of_the_eye["fovea"])
    print(
        f"\n{len(alone)} pieces differ with a halo of 0.5 mm; the deepest lies "
        f"{alone['inside'].max():.3f} mm inside what both fields save"
    )
    assert alone["inside"].max() < DEFAULT_HALO - 0.5


def test_two_fields_that_differ_are_told_apart(fields_of_the_eye: dict[str, Network]) -> None:
    """The comparison of two fields finds what it is there to find: a node that lies
    1 nm elsewhere, a lumen that is another by its last digit, another label, and a
    strand that both fields hold whole under two numbers."""
    small, fovea = fields_of_the_eye["small"], fields_of_the_eye["fovea"]
    inside, depth = middles_within(small, saved_square(fovea[2]))
    piece = int(np.flatnonzero(inside & (depth > 0.5) & (small[1]["strand"] >= 0))[0])

    def changed(table: int, column: str, row: int, value: Any) -> Network:
        tables = [small[0].copy(), small[1].copy()]
        tables[table].loc[row, column] = value
        return (tables[0], tables[1], small[2], small[3])

    node = int(small[1]["a"][piece])
    moved = changed(0, "x", node, small[0]["x"][node] + 1e-6)
    touching = int(((small[1]["a"] == node) | (small[1]["b"] == node)).sum())
    assert len(same_tissue(moved, fovea)["alone"]) == 2 * touching
    lumen = np.nextafter(small[1]["radius"][piece], 1.0)
    assert len(same_tissue(changed(1, "radius", piece, lumen), fovea)["alone"]) == 2
    for column in ("role", "kind", "bed", "pathway", "tree_segment"):
        other = changed(1, column, piece, small[1][column][piece] + 1)
        assert len(same_tissue(other, fovea)["alone"]) == 2, column
    other = changed(0, "tree_node", node, 7)
    assert len(same_tissue(other, fovea)["alone"]) == 2 * touching

    of_a_whole_strand = (depth > 0.5) & np.isin(small[1]["strand"], whole_strands(small))
    renamed = changed(1, "strand", int(np.flatnonzero(inside & of_a_whole_strand)[0]), 2**62)
    found = same_tissue(renamed, fovea)
    assert found["other_strand"] == found["whole_under_two_numbers"] == 1
    assert len(found["alone"]) == 0 and "no piece" in first_alone(found["alone"])
    assert "bed" in first_alone(same_tissue(moved, fovea)["alone"])


###############
# The reach   #
###############


@pytest.mark.parametrize("field", ("fovea", "second eye", "temporal"))
def test_a_wider_halo_saves_the_same_network(
    field: str, request: pytest.FixtureRequest
) -> None:
    """A field that is built with a halo of 2.0 mm saves the network that it saves with
    the default halo of 1.5 mm, to the last bit: on these three fields no rule reads
    farther than 1.5 mm. They are the field at the fovea of two eyes and a field far
    from it, where a bed is thin.

    The reach of growth has no proven bound below what is built: this holds what was
    measured, on these three fields, and a failure is a rule that read beyond 1.5 mm
    there. It does not hold the greatest gap of a seed candidate, and passes whether or
    not a gap is held. The box of the far field has candidates with a gap above 0.5 mm,
    of which the held gap decides one otherwise, and the field saves the same network
    with the gap held and without, at both halos (29,255 pieces in all four builds,
    counted once, on the eye that the seed gave before the template of the growth engine
    leaned). The greatest gap is held on a field by the test that follows."""
    if field == "second eye":
        eye = request.getfixturevalue("grown_default_eye")
        centre, side = FOVEA_FIELD
        default = capillaries.network(*eye, centre, side)
    else:
        eye = request.getfixturevalue("capillary_eye")
        centre, side = FOVEA_FIELD if field == "fovea" else TEMPORAL_FIELD
        default = request.getfixturevalue(f"{field}_field").result
    wide = capillaries.network(*eye, centre, side, {"halo": WIDE_HALO})
    assert wide[2]["field"]["built_beyond"] == WIDE_HALO
    assert default[2]["field"]["built_beyond"] == bed_params.PARAMS["halo"] == DEFAULT_HALO
    assert len(wide[2]["pathways"]) > len(default[2]["pathways"])
    tables_are_the_same(wide, default)
    for entry in ("saved_length_mm", "saved_share", "left_saved"):
        assert wide[2]["removed"][entry] == default[2]["removed"][entry], entry
    assert len(default[1]) > 25_000


# What a process of its own runs to grow the eye of a seed as ``conftest.grown`` grows it
# and to pickle it, growth state and node table, as ``capillary_eye_file`` holds an eye.
# It is given where the package and the tests lie, the seed and the file, and prints what
# it took.
EYE_IN_A_PROCESS = (
    """
import json, pickle, sys, time
sys.path[:0] = sys.argv[1:3]
from conftest import grown
start = time.perf_counter()
eye = grown(int(sys.argv[3]))
seconds = time.perf_counter() - start
with open(sys.argv[4], "wb") as file:
    pickle.dump(eye, file)
"""
    + PEAK_OF_A_PROCESS
    + """
print(json.dumps({"seconds": seconds, "peak_bytes": peak}))
"""
)


def eye_in_a_process(seed: int, path: Path) -> dict[str, Any]:
    """Grow the eye of a seed with the defaults of the engine in a fresh process, which
    pickles it to ``path`` as growth state and node table, so that the eye never stands
    in this process. Given: what the process reports of itself, ``seconds`` for the
    growth and ``peak_bytes``, the most memory that it held."""
    package = Path(capillaries.__file__).resolve().parents[2]
    tests = Path(__file__).resolve().parent
    run = subprocess.run(
        [
            sys.executable,
            "-c",
            EYE_IN_A_PROCESS,
            str(package),
            str(tests),
            str(seed),
            str(path),
        ],
        capture_output=True,
        text=True,
        timeout=900,
    )
    assert run.returncode == 0, (run.stdout + run.stderr)[-3000:]
    return dict(json.loads(run.stdout.strip().splitlines()[-1]))


def test_with_the_gap_of_a_seed_held_a_far_field_is_one_network_and_without_it_is_not(
    tmp_path: Path,
) -> None:
    """What the greatest gap of a seed candidate is for, on a field of a grown eye: a
    field of 1.5 mm far from the fovea of eye 2007, at (1.5, 5.2). A candidate for a
    seed of the intermediate bed lies at (2.13, 8.93), where that bed does not stand,
    and has a gap of 8.4 mm there. The box of a halo of 3.0 mm holds it, and that of
    the default halo does not.

    With the gap held, as it is by default, the field is one network however much is
    built about it: both halos save the same nodes, segments and layer grid, to the
    last bit. With ``greatest_gap`` 0 it is not: the candidate takes others out that
    lie 3.4 to 4.3 mm from it, four of them in what the field saves, and each halo
    saves hundreds of pieces that the other does not have (844 and 1,008 of 37,000,
    counted once on one machine, on the eye that the seed gave before the template of the
    growth engine leaned; a floor of 100 is held, because another numerical
    environment grows an eye and beds that differ in a few nodes).

    A failure of the first half is a rule that reads beyond the halo, as the seeds
    did while no gap was held: what a field saves then hangs on how much is built
    about it. A failure of the second is a field that does not show it any more, on
    which the first half holds nothing.

    The eye is grown and the four fields are built in processes of their own: the eye
    is that of no other test, and nothing of it stands in this process."""
    eye = tmp_path / "eye.pkl"
    growth = eye_in_a_process(SEED_OF_THE_FAR_EYE, eye)
    costs = [f"the eye {growth['seconds']:.1f} s, {growth['peak_bytes'] / 2**20:.0f} MB"]
    centre, side = FAR_FIELD
    held = bed_params.PARAMS["greatest_gap"]
    assert 0.0 < held < DEFAULT_HALO == bed_params.PARAMS["halo"] < WIDEST_HALO
    overrides: dict[tuple[float, float], dict[str, float]] = {
        (held, DEFAULT_HALO): {},
        (held, WIDEST_HALO): {"halo": WIDEST_HALO},
        (0.0, DEFAULT_HALO): {"greatest_gap": 0.0},
        (0.0, WIDEST_HALO): {"greatest_gap": 0.0, "halo": WIDEST_HALO},
    }
    saved: dict[tuple[float, float], Network] = {}
    for number, ((greatest, halo), params) in enumerate(overrides.items()):
        prefix = tmp_path / f"field_{number}"
        told = field_in_a_process(eye, centre, side, prefix, params)
        costs.append(f"{told['seconds']:.1f} s, {told['peak_bytes'] / 2**20:.0f} MB")
        made = interchange.load(prefix)
        description = made[2]
        fields = description["parameters"]["fields"]
        assert description["seed"] == SEED_OF_THE_FAR_EYE
        assert (description["field"]["centre"], description["field"]["side"]) == (
            list(centre),
            side,
        )
        assert (fields["greatest_gap"], fields["halo"]) == (greatest, halo)
        assert description["field"]["built_beyond"] == halo
        saved[greatest, halo] = made
    print("\n" + "; ".join(costs))

    default, wide = saved[held, DEFAULT_HALO], saved[held, WIDEST_HALO]
    alone = same_tissue(default, wide)["alone"]
    assert not len(alone), first_alone(alone)
    tables_are_the_same(wide, default)
    for entry in ("saved_length_mm", "saved_share", "left_saved"):
        assert wide[2]["removed"][entry] == default[2]["removed"][entry], entry
    assert len(default[1]) > 25_000
    assert len(wide[2]["pathways"]) > len(default[2]["pathways"])

    narrow, wider = saved[0.0, DEFAULT_HALO], saved[0.0, WIDEST_HALO]
    alone = same_tissue(narrow, wider)["alone"]
    # both save one square: what one of them has alone is its pieces less those of both
    in_both = (len(narrow[1]) + len(wider[1]) - len(alone)) // 2
    alone_in_each = (len(narrow[1]) - in_both, len(wider[1]) - in_both)
    assert min(alone_in_each) >= 100, f"{alone_in_each}: {first_alone(alone)}"
    print(
        f"without a greatest gap {alone_in_each[0]} of {len(narrow[1])} pieces stand with "
        f"the default halo alone and {alone_in_each[1]} of {len(wider[1])} with the halo of "
        f"{WIDEST_HALO} mm alone; the deepest lies {alone['inside'].max():.3f} mm inside "
        "what the field saves"
    )


#####################
# The same bytes    #
#####################

ENDINGS = ("_nodes.parquet", "_segments.parquet", "_layers.npz", ".json")


def files_of(prefix: Path) -> dict[str, bytes]:
    """The bytes of the four files of a network that was saved under a prefix."""
    return {ending: Path(f"{prefix}{ending}").read_bytes() for ending in ENDINGS}


def test_a_field_is_the_same_bytes_from_every_process(
    small_field: Any,
    small_field_again: Network,
    capillary_eye_file: Path,
    tmp_path: Path,
) -> None:
    """The four files of the small field are byte for byte the same from two fresh
    processes that hash their text otherwise (``PYTHONHASHSEED`` 0 and 4242), from this
    process, and from a second build in this process: nothing in a build depends on
    the order of a set or a dictionary, or on what was built before."""
    interchange.save(tmp_path / "here", *small_field.result)
    interchange.save(tmp_path / "again", *small_field_again)
    centre, side = SMALL_FIELD
    for seed in ("0", "4242"):
        field_in_a_process(
            capillary_eye_file, centre, side, tmp_path / f"apart_{seed}", PYTHONHASHSEED=seed
        )
    here = files_of(tmp_path / "here")
    assert all(len(held) > 10_000 for held in here.values())
    for other in ("again", "apart_0", "apart_4242"):
        for ending, held in files_of(tmp_path / other).items():
            assert held == here[ending], f"{other}{ending}"


#############
# The cost  #
#############


def test_a_field_of_3_mm_is_built_in_a_gigabyte_and_a_half(
    fovea_field: Any, capillary_eye_file: Path, tmp_path: Path
) -> None:
    """A fresh process builds the field of 3 mm at the fovea, its plan among it, and
    holds less than 1.5 GB at its peak: three times what it holds on this machine, so
    that the bound catches a build that has become several times larger and nothing
    else. What the process saves is the field of this one.

    The time of the build is printed and not held to a number of seconds. How long a
    build takes is a matter of how busy the machine is (10 to 25 s were measured for
    this field on four shared cores), and a bound that a full machine can fail holds
    nothing of the package. A build that never ends is stopped after fifteen minutes
    by the process that started it (``field_in_a_process``)."""
    centre, side = FOVEA_FIELD
    report = field_in_a_process(capillary_eye_file, centre, side, tmp_path / "fovea")
    print(
        f"\nbuilt in {report['seconds']:.1f} s, {report['peak_bytes'] / 1e9:.2f} GB at the peak"
    )
    assert report["seconds"] > 0.0
    assert 0.1e9 < report["peak_bytes"] < 1.5e9
    tables_are_the_same(interchange.load(tmp_path / "fovea"), fovea_field.result)


def most_held(status: str) -> int:
    """The most memory that a process has held, in bytes, from the text of its
    ``/proc/<id>/status``."""
    (mark,) = (line for line in status.splitlines() if line.startswith("VmHWM:"))
    return 1024 * int(mark.split()[1])


@pytest.mark.skipif(
    not Path("/proc/self/status").is_file(),
    reason="this system does not keep the high-water mark of a process",
)
def test_the_memory_of_a_process_is_its_own_and_not_that_of_the_session() -> None:
    """The memory of a field is read in a process that builds nothing else, and what
    is read there is what that process held itself. A process that only reads its peak,
    started by this one, reports a small part of what this one has held, although the
    count of the system for a process (``resource.getrusage``) begins with what the
    process that started it held: late in a session that has grown past the bound of
    the test above, the memory of a field is still that of the field."""
    session = most_held(Path("/proc/self/status").read_text(encoding="ascii"))
    run = subprocess.run(
        [sys.executable, "-c", PEAK_OF_A_PROCESS + "print(peak)"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert session > 100e6
    assert 1e6 < int(run.stdout) < session / 2


###############################
# The removal is bounded      #
###############################


@pytest.mark.parametrize(
    "fixture",
    (
        "fovea_field",
        "small_field",
        "disc_edge_field",
        "temporal_field",
        "small_field_under_the_other_rule",
    ),
)
def test_the_removal_of_dead_branches_is_bounded(
    fixture: str, request: pytest.FixtureRequest
) -> None:
    """What lies on no way from a drawn artery to a drawn vein goes when its dead
    branch is at most 0.5 mm across. So a box that is 0.3 mm smaller on every side
    decides no piece of what is saved otherwise, and nothing is left standing on no way
    in what is saved; the description says both."""
    removed = request.getfixturevalue(fixture).result[2]["removed"]
    assert removed["reach_mm"] == bed_params.PARAMS["prune_reach"] == 0.5
    assert removed["strands"] > 50 and 0.0 < removed["widest_branch_mm"] <= 0.5
    assert 0.0 < removed["saved_length_mm"] < removed["length_mm"]
    assert removed["length_mm"] == pytest.approx(sum(removed["length_by_bed_mm"]), rel=1e-9)
    assert removed["length_by_bed_mm"][NERVE_FIBRE] == 0.0
    assert 0.0 < removed["saved_share"] < 0.02
    assert removed["smaller_box"] == {"shrink_mm": 0.3, "pieces": 0, "length_mm": 0.0}
    assert removed["left_saved"] == {
        "pieces": 0,
        "length_mm": 0.0,
        "by_bed_mm": [0.0, 0.0, 0.0, 0.0, 0.0],
        "places": [],
    }


def test_what_the_removal_leaves_standing_is_listed_with_its_place(
    capillary_eye: Eye,
) -> None:
    """A dead branch that is wider than the reach of the removal stays where it is,
    and the description lists it: with a reach of 0.05 mm many stay, each with the
    middle of its vessels in what is saved and with how far across its branch is,
    which is more than the reach."""
    centre, side, reach = (1.0, 0.6), 0.8, 0.05
    nodes, segments, meta, grid = capillaries.network(
        *capillary_eye, centre, side, {"prune_reach": reach}
    )
    interchange.validate(nodes, segments, meta, grid)
    removed = meta["removed"]
    left = removed["left_saved"]
    assert removed["reach_mm"] == reach and removed["widest_branch_mm"] <= reach
    assert left["pieces"] >= len(left["places"]) >= 2
    assert left["length_mm"] > 0.0
    assert left["length_mm"] == pytest.approx(sum(left["by_bed_mm"]), rel=1e-9)
    assert left["by_bed_mm"][NERVE_FIBRE] == 0.0
    assert removed["left_built"]["strands"] >= len(left["places"])
    assert removed["left_built"]["length_mm"] >= left["length_mm"]
    x0, x1, y0, y1 = saved_square(meta)
    for x, y, across in left["places"]:
        assert x0 <= x <= x1 and y0 <= y <= y1
        assert reach < across < 5.0


###########################################################
# The three requirements under the other rule             #
###########################################################


def test_under_the_other_rule_two_fields_hold_the_same_tissue(
    small_field_under_the_other_rule: Any,
    fovea_field_under_the_other_rule: Any,
    capillary_fields: FieldsOfAnEye,
) -> None:
    """Built under the rule for what a network draws that is not in force, the small
    field is a part of the field at the fovea as it is under the rule in force: every
    piece in both, the drawn ones and those of the bed of the nerve fibre layer among
    them, in the margins as in the fields proper."""
    first, second = (
        small_field_under_the_other_rule.result,
        fovea_field_under_the_other_rule.result,
    )
    rule = capillary_fields.plan(capillary_fields.other()).drawn_record["rule"]
    assert first[2]["drawn"]["rule"] == second[2]["drawn"]["rule"] == rule
    assert rule != capillary_fields.plan().drawn_record["rule"]
    held_together(first, second)


def test_under_the_other_rule_a_wider_halo_saves_the_same_network(
    small_field_under_the_other_rule: Any, capillary_eye: Eye, capillary_fields: FieldsOfAnEye
) -> None:
    """Under the rule that is not in force, the small field that is built with a halo
    of 2.0 mm saves the network that it saves with the default halo, to the last bit."""
    centre, side = SMALL_FIELD
    default = small_field_under_the_other_rule.result
    other = {"stems": capillary_fields.other(), "halo": WIDE_HALO}
    wide = capillaries.network(*capillary_eye, centre, side, other)
    assert wide[2]["field"]["built_beyond"] == WIDE_HALO
    assert default[2]["field"]["built_beyond"] == bed_params.PARAMS["halo"]
    assert wide[2]["drawn"] == default[2]["drawn"] != capillary_fields.plan().drawn_record
    tables_are_the_same(wide, default)
    for entry in ("saved_length_mm", "saved_share", "left_saved"):
        assert wide[2]["removed"][entry] == default[2]["removed"][entry], entry
    assert len(default[1]) > 25_000


def test_under_the_other_rule_a_field_is_the_same_bytes_from_every_process(
    small_field_under_the_other_rule: Any,
    capillary_eye: Eye,
    capillary_fields: FieldsOfAnEye,
    capillary_eye_file: Path,
    tmp_path: Path,
) -> None:
    """Under the rule that is not in force, the four files of the small field are byte
    for byte the same from two fresh processes that hash their text otherwise and are
    given the rule as a parameter, from this process, which was given a plan, and from
    a second build in this process while numpy raises wherever it would warn."""
    centre, side = SMALL_FIELD
    other = capillary_fields.other()
    interchange.save(tmp_path / "here", *small_field_under_the_other_rule.result)
    with np.errstate(all="raise"):
        again = capillaries.network(
            *capillary_eye, centre, side, plan=capillary_fields.plan(other)
        )
    interchange.save(tmp_path / "again", *again)
    for seed in ("0", "4242"):
        field_in_a_process(
            capillary_eye_file,
            centre,
            side,
            tmp_path / f"apart_{seed}",
            {"stems": other},
            PYTHONHASHSEED=seed,
        )
    here = files_of(tmp_path / "here")
    assert all(len(held) > 10_000 for held in here.values())
    for apart in ("again", "apart_0", "apart_4242"):
        for ending, held in files_of(tmp_path / apart).items():
            assert held == here[ending], f"{apart}{ending}"


########################################
# A field that its halo cannot hold    #
########################################


def test_a_field_that_its_halo_cannot_hold_is_refused(
    capillary_eye: Eye, capillary_plan: wiring.EyePlan
) -> None:
    """The innermost vessels of a bed are found about the fovea, so a field that saves
    tissue where they lie has to be built on a box that holds the fovea. A field of
    1 mm at (0.98, 0) saves tissue 0.08 mm from the fovea; with a halo of 0.05 mm its
    built box ends 0.03 mm short of the fovea, and it is refused. With the default
    halo it is built, and writes the whole polygon of the terminal ring although it
    saves a part of the ring only. A field far from the fovea is built with the same
    small halo."""
    centre, side = (0.98, 0.0), 1.0
    with pytest.raises(ValueError, match="halo of 0.05 mm is too small"):
        capillaries.network(*capillary_eye, centre, side, {"halo": 0.05})
    built = capillaries.network(*capillary_eye, centre, side, plan=capillary_plan)
    interchange.validate(*built)
    ring = built[1]["role"] == interchange.RING_ROLE
    outline = np.array(built[2]["avascular_zone"]["outline_mm"])
    x0, x1, y0, y1 = saved_square(built[2])
    saved = (outline[:, 0] >= x0) & (outline[:, 0] <= x1)
    saved &= (outline[:, 1] >= y0) & (outline[:, 1] <= y1)
    assert ring.sum() > 20 and 20 < saved.sum() < len(outline) - 20
    far = capillaries.network(*capillary_eye, (-2.5, 1.5), 1.0, {"halo": 0.05})
    interchange.validate(*far)
    assert far[2]["field"]["built_beyond"] == 0.05 and len(far[1]) > 5_000

"""Randomness that is fixed in the tissue of an eye: hashes, lattices and smooth noise.

A hash is whole-number arithmetic, so its numbers are the same on every machine. The
numbers that are written out in full below hold that: the keys of seeds of several
lengths, hashes of fixed keys under them, the first numbers of the published generator
whose finaliser the hash is, and hashes with which the pattern of the capillary beds was
built and measured, under the key of an eye and under names that a hash made. What is
made from hashes with a square root, a cosine or a normal quantile can differ in its
last digit from one numerical library to another: where such a number is written out it
is compared to nine decimals, and it is compared exactly where two calls on one machine
have to agree, the lattice of a box with the lattice of a larger box, and the noise of a
place with the noise of the same place elsewhere in an array.
"""

import ast
import math
import random
import warnings
from pathlib import Path

import numpy as np
import pytest
from scipy.special import ndtri

from vivarium_eye_vessels.retina import plexus, tissue

SEED = 11
ALL_64_BITS = 2**64 - 1
GOLDEN = 0x9E3779B97F4A7C15

# The uses of the hashes, each with its number: the five of the layer model, then those
# of the pattern of the capillary beds under the numbers with which it was built and
# measured, then the 17 of a field with side trees, of its beds in lines, of the trees, of the
# crowns and of its drawn vessels.
THE_STREAMS = dict(
    traits=0,
    ring_noise=1,
    depth_noise_1=8,
    depth_noise_2=14,
    depth_noise_3=20,
    bed=777,
    seeds_1=51001,
    seeds_2=51002,
    seeds_3=51003,
    place=51010,
    wobble=51011,
    branch=51012,
    rank=51013,
    lumen=51014,
    bridge=51016,
    axis=51020,
    swirl=51021,
    ripple=51022,
    patch=51023,
    collecting=51024,
    edge=51025,
    second_wave=51026,
    rim=51027,
    sleeve=51030,
    ring=51031,
    levels=51032,
    pathway_kind=52001,
    collecting_begin=52002,
    crossing=52003,
    course=52004,
    warp_x=52005,
    warp_y=52006,
    strand=52007,
    pathway=52008,
    nfl_points=52010,
    nfl_capillary=52011,
    nfl_wave=52012,
    line_noise=52040,
    line_edge=52042,
    line_wander=52043,
    line_patch=52044,
    line_steer=52045,
    line_rank=52046,
    line_join=52047,
    line_wiggle=52048,
    line_beyond=52049,
    side_tree_port=52050,
    side_tree_way=52051,
    side_tree_child=52052,
    side_tree_node=52053,
    line_left_out=52054,
    crown=52055,
    crown_way=52056,
    line_gap=52058,
    line_gap_end=52059,
    line_gap_way=52060,
    strand_name=52061,
    strand_sway=52062,
    way_hold=52063,
    way_free=52064,
    deep_of_the_eye=52065,
)
# The uses of a field with side trees, which were added to the table after the others: no
# number that the table had before them is another number for them. Four are of the trees,
# two of the crowns and the others of the beds that are laid in lines.
OF_THE_SIDE_TREES = (
    "line_noise",
    "line_edge",
    "line_wander",
    "line_patch",
    "line_steer",
    "line_rank",
    "line_join",
    "line_wiggle",
    "line_beyond",
    "side_tree_port",
    "side_tree_way",
    "side_tree_child",
    "side_tree_node",
    "line_left_out",
    "crown",
    "crown_way",
    "line_gap",
    "line_gap_end",
    "line_gap_way",
    "strand_name",
    "strand_sway",
    "way_hold",
    "way_free",
    "deep_of_the_eye",
)
# The numbers of an earlier generator of side trees, that of a use which the lines had and that
# of one which the drawn vessels had: they are not given out again.
GIVEN_UP = (52020, 52021, 52022, 52023, 52024, 52041, 52057)
# The table as the module has it, read before any test lists a use of its own.
THE_TABLE_OF_THE_MODULE = dict(tissue.STREAMS)
# The uses of an earlier design of the beds, when a stream had the number of its place in
# this list. The layer model reads five of them, which keep their numbers; of the other
# 42 the table holds none under the number it had.
EARLIER_NAMES = """
    traits ring_noise ring_cells
    cells_1 cell_keep_1 cell_priority_1 cell_thin_1 patch_1 depth_noise_1
    cells_2 cell_keep_2 cell_priority_2 cell_thin_2 patch_2 depth_noise_2
    cells_3 cell_keep_3 cell_priority_3 cell_thin_3 patch_3 depth_noise_3
    sleeve_ragged
    rpc_cells_0 rpc_keep_0 rpc_priority_0
    rpc_cells_1 rpc_keep_1 rpc_priority_1
    rpc_cells_2 rpc_keep_2 rpc_priority_2
    rpc_length rpc_join places place_move place_pair venous_kind collecting_foot
    collecting_priority crossing swing_side warp_x warp_y lumen edge strand pathway
""".split()
READ_BY_THE_LAYER_MODEL = (
    "traits",
    "ring_noise",
    "depth_noise_1",
    "depth_noise_2",
    "depth_noise_3",
)
NAMED_AGAIN = ("crossing", "warp_x", "warp_y", "lumen", "edge", "strand", "pathway")
# The numbers under which the tests of this file hash, lay lattices and make noises: they
# were streams of that earlier table, and every number that is written out in full below
# was made under one of them. A test lists them for its own time, as a new use is
# listed, so that each of those numbers stays the number it was.
THE_USES_OF_THE_TESTS = {
    f"a use of the tests of tissue, {number}": number
    for number in (3, 4, 5, 6, 7, 33, 39, 41, 42, 43, 46)
}

# Seeds of one digit, of more than 63 and more than 64 bits, of 31 digits and of the 4,300
# digits that a model specification can hold.
SEEDS = {
    "0": 0,
    "1": 1,
    "11": 11,
    "2^63 + 1": 2**63 + 1,
    "2^64 + 1": 2**64 + 1,
    "10^30": 10**30,
    "10^4299": 10**4299,
}
THE_KEY_OF_A_SEED = {
    "0": 15793235383387715774,
    "1": 7434755675892716031,
    "11": 3926704849073358691,
    "2^63 + 1": 11142587637248072310,
    "2^64 + 1": 1784231692315648907,
    "10^30": 3343706100478247728,
    "10^4299": 12802917168787111291,
}
# What is hashed under the key of each of these seeds, as (stream, keys), and the hashes.
HASHED = ((0, ()), (39, (3, -4)), (46, (2**63 + 5, 0, 1)))
THE_HASHES_OF_A_SEED = {
    "0": (9435251084215121563, 992296471802556106, 1086018798645171936),
    "1": (8570895024609893379, 4638595293659799517, 8819458330380691661),
    "11": (12295788029644988982, 11304477209222402190, 43057418078032942),
    "2^63 + 1": (202628982231079932, 17425940319567295703, 4906216902088650254),
    "2^64 + 1": (14101383341833074152, 9184991397889133803, 12574155376586941229),
    "10^30": (14326163701543986724, 1005983513340482721, 12031524404398520058),
    "10^4299": (9206206846878550566, 1796784455245210816, 1850291072871150112),
}
# The hashes of the keys (cell, 7, 1) in stream 3 for the cells -2 to 2 of SEED, and the
# numbers in [0, 1) that they give.
THE_HASHES_OF_FIVE_CELLS = (
    4608107448535306045,
    6275572810373354345,
    7754575376043857209,
    10305468951078598091,
    9255521540093484253,
)
THE_UNIFORM_NUMBERS_OF_FIVE_CELLS = (
    0.24980600533743058,
    0.3401994837298876,
    0.4203763734704673,
    0.5586605912620664,
    0.5017428280627868,
)
# Hashes with which the pattern of the capillary beds was built and measured, as the
# generator of that pattern gave them for the eye of seed 6001 under the stream numbers
# that the table has: the keys of its three beds; under the key of the superficial bed
# the names of three tips, by the cell of their seed and the number of their arm; under
# those names the gain, the rank, three knots of the own turn and the name of a branch
# of each tip; and under the key of the eye one number for each of two places, which are
# named by their 1 um cells.
EYE_OF_THE_PATTERN = 6001
THE_KEY_OF_THAT_EYE = 15136095514296927893
THE_KEYS_OF_ITS_BEDS = (12986839645281635107, 15719665922390530868, 1410385001961507597)
TIPS = dict(i=(-3, 0, 41), j=(7, -12, 0), arm=(0, 1, 2))
THE_NAMES_OF_THREE_TIPS = (15727595818011285066, 12728385519943476296, 5079668609039442818)
THE_GAINS_OF_THE_TIPS = (0.8976590315058668, 0.5491720873220499, 0.035895558218178136)
THE_RANKS_OF_THE_TIPS = (12309906986339727193, 2737456780889710186, 4750257879752120274)
THE_TURNS_OF_THE_TIPS = (-0.38142137041303625, -0.17628270369686233, 1.0076202526639597)
BRANCHES = (0, 1, 0)
THE_NAMES_OF_THEIR_BRANCHES = (
    14744859137680866264,
    13669246574325372859,
    14534221849033770746,
)
# the uniform numbers of the three tips (columns) at the knots 4 and 5 (rows)
THE_NUMBERS_OF_TWO_KNOTS = (
    (0.8753902770762044, 0.9304618399522416, 0.4204108203949002),
    (0.3860427675203535, 0.2139523232394841, 0.09046024707753653),
)
TWO_PLACES = dict(x=(0.31337, -1.20004), y=(-0.0004, 2.5))
THE_CELLS_OF_THE_PLACES = ((313, -1201), (-1, 2500))
THE_NUMBERS_OF_THE_PLACES = (0.4235481871508534, 0.7496712327117676)
# The names of ten pieces of the superficial bed of that eye, by the cells (100, -5) to
# (109, 4); each mixed once more; and the normal number of each mixed name, which is
# the number of the strand that the piece would name.
THE_NAMES_OF_TEN_PIECES = (
    12946554214877266363,
    12196971609951039165,
    15146037106456381833,
    11029559724491698304,
    9842495422664618240,
    7249373645486193352,
    4205187033328706288,
    13434038570642254413,
    17188824380827136036,
    15991229663837742861,
)
THE_TEN_NAMES_MIXED_AGAIN = (
    3468308341249192135,
    10377965286046473862,
    16181624486119574817,
    5559766512616121944,
    8122003081216029960,
    3861771694374706778,
    16582121228137510578,
    13051889585009913675,
    9810526728212912350,
    11711701918990941900,
)
THE_NORMAL_NUMBERS_OF_THE_MIXED_NAMES = (
    -0.8852260152575202,
    0.15754068134167212,
    1.1611405224079236,
    -0.5203909835105884,
    -0.1502221657878351,
    -0.8086888799213434,
    1.2754138077225554,
    0.5462249820099664,
    0.07987011228903113,
    0.34483990181827767,
)
# The first numbers of the splitmix64 generator from the states 0 and 1234567, as they
# are published (those from 1234567 with the task "Pseudo-random numbers/Splitmix64" of
# Rosetta Code).
SPLITMIX64_FROM_0 = (0xE220A8397B1DCDAF, 0x6E789E6AA1B965F4, 0x06C45D188009454F)
SPLITMIX64_FROM_1234567 = (
    6457827717110365317,
    3203168211198807973,
    9817491932198370423,
    4593380528125082431,
    16408922859458223821,
)
# What is made from the hashes of SEED, as this version makes it: the normal numbers of
# the keys -2 to 2 in stream 43, the first six traits, the points of two small lattices
# with their cells, the first two waves of a noise and the noise at three places.
THE_NORMAL_NUMBERS_OF_FIVE_KEYS = (
    -0.8449550489230518,
    -0.9422609855852878,
    -0.15610015694118914,
    0.41510883137572724,
    -0.47009054748656276,
)
THE_FIRST_TRAITS = (
    2.0,
    0.4897385342913422,
    1.7094446199445046,
    1.127104500407738,
    1.446043475584651,
    0.6132251878556245,
)
A_TRIANGULAR_LATTICE = dict(
    stream=3,
    spacing=0.023,
    box=(0.0, 0.05, 0.0, 0.05),
    jitter=0.45,
    points=(
        (0.032496806399838984, 0.0013649256629157448),
        (0.04490678312065458, 0.009768477360982583),
        (0.013273962988553491, 0.010204447430811994),
        (0.03262695130502343, 0.026386849466779168),
        (0.022054505350907305, 0.042699849906915895),
        (0.04355845211010042, 0.037954160686283905),
    ),
    i=(1, 2, 0, 1, 1, 2),
    j=(0, 0, 1, 1, 2, 2),
)
A_SQUARE_LATTICE = dict(
    stream=33,
    pitch=0.25,
    angle=0.6,
    box=(0.0, 0.5, 0.0, 0.5),
    jitter=0.2,
    points=(
        (0.3776024057419594, 0.1364540831992308),
        (0.0638086522069066, 0.1943939058028838),
        (0.19323379859349504, 0.30741843434671423),
        (0.4294037850485524, 0.42559706680147164),
    ),
    i=(1, 0, 1, 2),
    j=(-1, 0, 0, 0),
)
A_NOISE = dict(
    stream=41,
    lengths=(0.06, 0.25),
    vectors=(
        (27.394597372685574, -24.59905194460353),
        (-1.8140875203823927, -34.80712964906109),
    ),
    phases=(2.32363683175517, 4.581352040284728),
    places=((0.3, -0.2), (-4.24, 4.24), (0.0, 0.0)),
    values=(-0.7198429428683333, 0.5246910099404718, -0.4344137727818744),
)
# A noise of the pattern of the capillary beds, as the generator of that pattern made it
# for the eye of seed 6001: the first three waves of component 0 of the orientation that
# is the tissue's own, and that component and the last of its six at five places within
# 3 mm of the fovea.
A_NOISE_OF_THE_PATTERN = dict(
    stream="axis",
    lengths=(0.4, 1.0),
    vectors=(
        (-8.470717997115967, -5.2721738589023),
        (1.2968967036641317, 8.250264396991131),
        (-1.222825089372446, 13.649475355867342),
    ),
    phases=(0.7916262811795037, 1.4739874192484572, 2.879329303709158),
    places=((0.3, -0.2), (-1.4, 1.1), (0.0, 0.0), (2.1, 2.1), (-2.9, -0.4)),
    values=(
        1.7604894742197505,
        0.5685444861752615,
        -0.10147442175597153,
        0.9332092175811935,
        1.370548179948089,
    ),
    values_of_component_5=(
        -0.38893334228839715,
        -0.4407950933808903,
        -0.35296565898513943,
        -0.23584099302622272,
        1.7017053499058319,
    ),
)
# mm: what a number that passed through a cosine or a quantile may differ by between
# numerical libraries, with room to spare
LAST_DIGITS = 1e-9

# A box and a larger box that holds it (x0, x1, y0, y1; mm): about the fovea, in the
# periphery, where every coordinate keeps its sign, at the edge of the disc, and a small
# one with a corner at the origin, which holds a handful of points.
BOXES = {
    "fovea": ((-0.6, 0.6, -0.6, 0.6), (-2.1, 2.1, -2.1, 2.1)),
    "periphery": ((-4.99, -3.49, 3.49, 4.99), (-6.49, -1.99, 1.99, 6.49)),
    "disc edge": ((3.63, 5.13, -0.25, 1.25), (2.9, 6.3, -1.4, 2.1)),
    "small": ((0.0, 0.115, 0.0, 0.092), (-0.31, 0.47, -0.2, 0.33)),
}


@pytest.fixture(scope="module")
def key() -> np.uint64:
    return tissue.seed_key(SEED)


@pytest.fixture(autouse=True)
def the_uses_of_the_tests(monkeypatch: pytest.MonkeyPatch) -> None:
    """The stream table with the uses of these tests beside its own, for one test."""
    for name, number in THE_USES_OF_THE_TESTS.items():
        monkeypatch.setitem(tissue.STREAMS, name, number)


def mixed(z: int) -> int:
    """The finaliser of splitmix64 in whole-number arithmetic."""
    z = (z + GOLDEN) & ALL_64_BITS
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & ALL_64_BITS
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & ALL_64_BITS
    return z ^ (z >> 31)


def hash_of_whole_numbers(key: int, stream: int, *keys: int) -> int:
    """The hash as it is defined, in whole numbers of any length cut to 64 bits."""
    h = mixed(key ^ mixed(stream))
    for k in keys:
        h = mixed(h ^ mixed(k & ALL_64_BITS))
    return h


def inside(points: np.ndarray, box: tissue.Box) -> np.ndarray:
    x0, x1, y0, y1 = box
    x, y = points[:, 0], points[:, 1]
    return (x >= x0) & (x < x1) & (y >= y0) & (y < y1)


def assert_is_the_part_in_the_box(
    of_the_box: tuple[np.ndarray, ...],
    of_a_larger_box: tuple[np.ndarray, ...],
    box: tissue.Box,
) -> None:
    """The points and cells of a box are those of a larger box that fall in it, to the
    last bit and in the same order."""
    points, i, j = of_the_box
    more_points, more_i, more_j = of_a_larger_box
    part = inside(more_points, box)
    assert len(points) >= 8, "too few points for the comparison to say anything"
    assert len(more_points) > 2 * len(points)
    assert points.shape == (len(points), 2) and points.dtype == np.float64
    assert i.dtype == np.int64 and j.dtype == np.int64
    assert inside(points, box).all()
    assert more_points[part].tobytes() == points.tobytes()
    np.testing.assert_array_equal(more_i[part], i)
    np.testing.assert_array_equal(more_j[part], j)


def everything(key: np.uint64) -> list[np.ndarray]:
    """One result of every public function that takes a key or names, the noise, and
    the cells of places."""
    cells = np.arange(-40, 40)
    field = tissue.waves(key, 41, (0.06, 0.25))
    part = tissue.waves(key, 41, (0.06, 0.25), component=2)
    places = np.column_stack([cells * 0.11, cells * -0.07])
    names = tissue.hash_u64(key, 5, cells)
    return [
        np.asarray(tissue.hash_u64(key, 5)),
        tissue.hash_u64(key, 5, cells, np.int64(2)),
        tissue.hash01(key, 6, cells[:, None], cells[None, :]),
        tissue.hash_normal(key, 7, cells),
        np.array([tissue.trait(key, index) for index in range(20)]),
        *tissue.lattice(key, 3, 0.023, (-0.2, 0.3, 0.1, 0.5), 0.45),
        *tissue.square_lattice(key, 33, 0.05, 0.4, (-0.6, 0.3, 0.1, 0.9), 0.2),
        *field,
        tissue.noise(places, field),
        *part,
        tissue.noise(places, part),
        tissue.hash_u64(names, 5, cells, np.int64(3)),
        tissue.hash01(names[:, None], 6, cells[None, :7]),
        tissue.hash_normal(names, 7),
        tissue.rehash(names),
        tissue.normal_of(names),
        *tissue.cell_names(places[:, 0], places[:, 1]),
    ]


##########
# Hashes #
##########


def test_the_key_and_the_hashes_of_a_seed_are_the_numbers_they_were() -> None:
    """Whatever the length of the seed. A change of the hash changes every pattern of
    every eye, and these numbers with it."""
    for name, seed in SEEDS.items():
        key = tissue.seed_key(seed)
        assert isinstance(key, np.uint64)
        assert int(key) == THE_KEY_OF_A_SEED[name], name
        for (stream, keys), expected in zip(HASHED, THE_HASHES_OF_A_SEED[name]):
            assert int(tissue.hash_u64(key, stream, *keys)) == expected, (name, stream)


def test_the_hash_of_an_array_is_the_number_it_was(key: np.uint64) -> None:
    cells = np.arange(-2, 3)
    hashes = tissue.hash_u64(key, 3, cells, np.int64(7), np.int64(1))
    assert hashes.dtype == np.uint64
    assert tuple(int(h) for h in hashes) == THE_HASHES_OF_FIVE_CELLS
    uniform = tissue.hash01(key, 3, cells, np.int64(7), np.int64(1))
    assert uniform.dtype == np.float64
    # exactly: a multiple of 2^-53 has one way to be written as a floating-point number
    assert tuple(uniform.tolist()) == THE_UNIFORM_NUMBERS_OF_FIVE_CELLS
    assert tuple((hashes >> np.uint64(11)).tolist()) == tuple(
        int(u * 2**53) for u in THE_UNIFORM_NUMBERS_OF_FIVE_CELLS
    )


def test_seeds_of_any_length_are_different_eyes() -> None:
    """A seed taken modulo 2^63 or 2^64 would give 1, 2^63 + 1 and 2^64 + 1 one eye."""
    seeds = (1, 2**63 + 1, 2**64 + 1, 10**30)
    keys = [tissue.seed_key(seed) for seed in seeds]
    assert len({int(key) for key in keys}) == len(seeds)
    cells = np.arange(1000)
    numbers = [tissue.hash01(key, 3, cells) for key in keys]
    for first in range(len(seeds)):
        for second in range(first):
            together = np.corrcoef(numbers[first], numbers[second])[0, 1]
            assert abs(together) < 0.1, (seeds[first], seeds[second])
    # and whatever kind of whole number holds a seed, it is the same eye
    assert tissue.seed_key(np.int64(SEED)) == tissue.seed_key(SEED)
    assert tissue.seed_key(np.uint8(SEED)) == tissue.seed_key(SEED)


def test_a_seed_is_a_whole_number_from_zero_up() -> None:
    """As for the growth engine, which refuses a negative seed in the same words."""
    for refuse in (tissue.seed_key, plexus.init_state):
        with pytest.raises(ValueError, match="seed of an eye.*-3"):
            refuse(-3)
    for no_whole_number in (11.0, 0.5, "11", None, [1, 2]):
        with pytest.raises(TypeError):
            tissue.seed_key(no_whole_number)


def test_the_hash_is_the_finaliser_of_splitmix64() -> None:
    """With the key that cancels the mixed stream number, a hash without keys is the
    finaliser alone, and the published numbers of the generator come out."""
    assert mixed(0) == SPLITMIX64_FROM_0[0]
    for start, published in ((0, SPLITMIX64_FROM_0), (1234567, SPLITMIX64_FROM_1234567)):
        for count, number in enumerate(published):
            # the generator adds the golden number to its state and mixes the sum; the
            # finaliser does that addition itself, so it is given the state before it
            state = (start + count * GOLDEN) & ALL_64_BITS
            assert int(tissue.hash_u64(np.uint64(state ^ mixed(0)), 0)) == number


def test_a_hash_folds_the_finaliser_over_stream_and_keys() -> None:
    """Against the definition in whole numbers of any length, cut to 64 bits: for keys
    of both signs up to the largest that 64 bits hold, alone and in arrays."""
    numbers = np.random.default_rng(5)
    lowest, highest = -(2**63), 2**63 - 1
    for _ in range(200):
        key = int(numbers.integers(0, highest, endpoint=True)) * 2 + int(numbers.integers(2))
        stream = int(numbers.integers(0, 2**32))
        keys = [
            int(k)
            for k in numbers.integers(
                lowest, highest, int(numbers.integers(5)), endpoint=True
            )
        ]
        expected = hash_of_whole_numbers(key, stream, *keys)
        hashed = tissue.hash_u64(np.uint64(key), stream, *keys, any_stream=True)
        assert int(hashed) == expected

    key = tissue.seed_key(SEED)
    first = numbers.integers(lowest, highest, 300, endpoint=True)
    second = numbers.integers(-5000, 5000, 300)
    hashes = tissue.hash_u64(key, 46, first, second, np.int64(2))
    assert hashes.shape == (300,) and hashes.dtype == np.uint64
    assert [int(h) for h in hashes] == [
        hash_of_whole_numbers(int(key), 46, int(a), int(b), 2) for a, b in zip(first, second)
    ]


def test_the_hash_of_an_array_holds_the_hash_of_every_entry(key: np.uint64) -> None:
    cells = np.arange(-100, 100)
    hashes = tissue.hash_u64(key, 7, cells, np.int64(2))
    alone = [int(tissue.hash_u64(key, 7, int(cell), 2)) for cell in cells]
    assert [int(h) for h in hashes] == alone
    assert isinstance(tissue.hash_u64(key, 7, 5, 2), np.uint64)
    assert isinstance(tissue.hash01(key, 7, 5, 2), np.float64)

    # keys are broadcast together
    table = tissue.hash_u64(key, 7, cells[:, None], cells[None, :30])
    assert table.shape == (200, 30)
    assert int(table[17, 4]) == int(tissue.hash_u64(key, 7, cells[17], cells[4]))
    assert tissue.hash_u64(key, 7, cells[:0]).shape == (0,)

    # a whole number is the same key in whatever type it is held
    for held_as in (np.int8, np.int16, np.int32, np.int64):
        again = tissue.hash_u64(key, 7, cells.astype(held_as), held_as(2))
        np.testing.assert_array_equal(again, hashes)
    for held_as in (np.uint8, np.uint16, np.uint32, np.uint64):
        again = tissue.hash_u64(key, 7, cells[100:].astype(held_as), held_as(2))
        np.testing.assert_array_equal(again, hashes[100:])
    # a negative number is the key of the number 2^64 above it
    assert tissue.hash_u64(key, 7, -1) == tissue.hash_u64(key, 7, np.uint64(2**64 - 1))
    assert tissue.hash_u64(key, 7, -(2**63)) == tissue.hash_u64(key, 7, 2**63)


def test_a_hash_is_another_number_for_another_eye_stream_key_or_order(
    key: np.uint64,
) -> None:
    different = {
        int(tissue.hash_u64(key, 7, 1, 2)),
        int(tissue.hash_u64(key, 7, 2, 1)),
        int(tissue.hash_u64(key, 8, 1, 2)),
        int(tissue.hash_u64(tissue.seed_key(SEED + 1), 7, 1, 2)),
        int(tissue.hash_u64(key, 7, 1)),
        int(tissue.hash_u64(key, 7, 1, 2, 0)),
        int(tissue.hash_u64(key, 7)),
    }
    assert len(different) == 7


def test_a_hash_takes_whole_numbers_and_nothing_else(key: np.uint64) -> None:
    """A place or a length as a key would make of its last digit, which differs between
    processors, another random number."""
    no_whole_numbers = (
        0.5,
        np.float32(3.0),
        np.array([1.0, 2.0]),
        True,
        np.array([True, False]),
        "7",
        None,
        2**64,
        -(2**63) - 1,
        [-1, 2**63],
    )
    for wrong in no_whole_numbers:
        with pytest.raises(TypeError, match="whole numbers"):
            tissue.hash_u64(key, 0, np.int64(1), wrong)
        with pytest.raises(TypeError, match="whole numbers"):
            tissue.hash01(key, 0, wrong)
    # the seed itself is not the key of its eye
    for no_key in (SEED, int(key), float(key), np.int64(SEED)):
        with pytest.raises(TypeError, match="seed_key"):
            tissue.hash_u64(no_key, 0, np.int64(1))
    # and a stream is a whole number from 0 up, whatever version of numpy would make of
    # a negative one
    for no_stream in (0.5, "traits", None, [3]):
        with pytest.raises(TypeError, match="stream of a hash is a number of tissue.STREAMS"):
            tissue.hash_u64(key, no_stream, np.int64(1))
    with pytest.raises(ValueError, match="stream of a hash.*-1"):
        tissue.hash_u64(key, -1, np.int64(1))


def test_a_stream_that_is_not_listed_is_refused_unless_it_is_asked_for(
    key: np.uint64,
) -> None:
    """Two uses that each took a number of their own outside the table would share
    every random number without a word, so a use has to be listed first. The numbers of
    the table are not consecutive: one between two of them is no stream either."""
    cells = np.arange(5)
    names = tissue.hash_u64(key, THE_STREAMS["bed"], cells)
    for stream in THE_STREAMS.values():
        listed = tissue.hash_u64(key, stream, cells)
        assert [int(h) for h in listed] == [
            hash_of_whole_numbers(int(key), stream, cell) for cell in range(5)
        ]
        # a listed stream is the same number whether or not any stream is asked for
        again = tissue.hash_u64(key, stream, cells, any_stream=True)
        np.testing.assert_array_equal(again, listed)
    refusal = "number of tissue.STREAMS, one for every use; got {}. A new use takes"
    not_listed = (2, 9, 47, 99, 776, 51000, 51015, 51033, 52009, 52019, *GIVEN_UP, 52066)
    not_listed += (2**32, 2**64, 10**30)
    for stream in not_listed:
        assert stream not in tissue.STREAMS.values()
        for hashed in (tissue.hash_u64, tissue.hash01, tissue.hash_normal):
            with pytest.raises(ValueError, match=refusal.format(stream)):
                hashed(key, stream, cells)
            with pytest.raises(ValueError, match=refusal.format(stream)):
                hashed(names, stream, np.int64(1))
        with pytest.raises(ValueError, match=refusal.format(stream)):
            tissue.lattice(key, stream, 0.05, (0.0, 1.0, 0.0, 1.0), 0.3)
        with pytest.raises(ValueError, match=refusal.format(stream)):
            tissue.square_lattice(key, stream, 0.05, 0.3, (0.0, 1.0, 0.0, 1.0), 0.3)
        with pytest.raises(ValueError, match=refusal.format(stream)):
            tissue.waves(key, stream, (0.1, 0.4))
    # asked for, any whole number of 64 bits is a stream, with the hash of the definition
    for stream in (2, 47, 99, 51015, 2**64 - 1):
        asked = tissue.hash_u64(key, stream, cells, any_stream=True)
        assert [int(h) for h in asked] == [
            hash_of_whole_numbers(int(key), stream, cell) for cell in range(5)
        ]
        uniform = tissue.hash01(key, stream, cells, any_stream=True)
        np.testing.assert_array_equal(
            uniform, (asked >> np.uint64(11)).astype(float) / 2.0**53
        )
        np.testing.assert_array_equal(
            tissue.hash_normal(key, stream, cells, any_stream=True), ndtri(uniform)
        )
    with pytest.raises(ValueError, match="whole number of at most 64 bits"):
        tissue.hash_u64(key, 2**64, cells, any_stream=True)
    with pytest.raises(ValueError, match="stream of a hash.*-1"):
        tissue.hash_u64(key, -1, cells, any_stream=True)


def test_a_new_use_is_a_stream_once_the_table_lists_it(
    key: np.uint64, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The table is read when a hash is asked for, so a use that is added to it is a
    stream from then on: the tests of this file hash under numbers of their own in
    that way."""
    cells = np.arange(5)
    for name, number in THE_USES_OF_THE_TESTS.items():
        assert tissue.STREAMS[name] == number
        assert number not in THE_TABLE_OF_THE_MODULE.values()
    new_use = 60001
    with pytest.raises(ValueError, match="one for every use; got 60001"):
        tissue.waves(key, new_use, (0.1, 0.4))
    monkeypatch.setitem(tissue.STREAMS, "a new use", new_use)
    vectors, phases = tissue.waves(key, new_use, (0.1, 0.4))
    assert vectors.shape == (24, 2) and phases.shape == (24,)
    assert [int(h) for h in tissue.hash_u64(key, new_use, cells)] == [
        hash_of_whole_numbers(int(key), new_use, cell) for cell in range(5)
    ]
    monkeypatch.delitem(tissue.STREAMS, "a new use")
    with pytest.raises(ValueError, match="one for every use; got 60001"):
        tissue.hash_u64(key, new_use, cells)


def test_hashes_do_not_depend_on_how_numpy_reports_errors(key: np.uint64) -> None:
    """Their arithmetic overflows by intent. Vivarium makes numpy raise on an overflow,
    and by itself numpy warns of one between two single numbers."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        ordinary = everything(key)
        with np.errstate(all="raise"):
            strict = everything(tissue.seed_key(SEED))
    assert len(strict) == len(ordinary) == 24
    for raised, warned in zip(strict, ordinary):
        assert raised.dtype == warned.dtype
        assert raised.tobytes() == warned.tobytes()


def test_uniform_numbers_are_multiples_of_two_to_the_minus_53_below_one(
    key: np.uint64,
) -> None:
    cells = np.arange(-100_000, 100_000)
    uniform = tissue.hash01(key, 3, cells, np.int64(4))
    assert uniform.min() >= 0.0 and uniform.max() < 1.0
    scaled = uniform * 2.0**53
    np.testing.assert_array_equal(scaled, np.floor(scaled))
    assert len(np.unique(uniform)) == len(uniform)
    assert uniform.mean() == pytest.approx(0.5, abs=0.003)
    assert uniform.std() == pytest.approx(np.sqrt(1 / 12), abs=0.003)
    assert np.histogram(uniform, bins=20, range=(0, 1))[0].min() > 0.9 * len(cells) / 20

    # neighbouring cells, neighbouring streams, the other index and another eye know
    # nothing of each other
    others = {
        "the next cell": np.roll(uniform, 1),
        "the next stream": tissue.hash01(key, 4, cells, np.int64(4)),
        "the next draw": tissue.hash01(key, 3, cells, np.int64(5)),
        "the indices exchanged": tissue.hash01(key, 3, np.int64(4), cells),
        "the next eye": tissue.hash01(tissue.seed_key(SEED + 1), 3, cells, np.int64(4)),
    }
    for name, other in others.items():
        assert abs(np.corrcoef(uniform, other)[0, 1]) < 0.01, name


def test_normal_numbers_are_the_normal_quantiles_of_the_hashes(key: np.uint64) -> None:
    cells = np.arange(-100_000, 100_000)
    normal = tissue.hash_normal(key, 43, cells)
    uniform = tissue.hash01(key, 43, cells)
    assert uniform.min() > 0.0
    np.testing.assert_array_equal(normal, ndtri(uniform))
    assert normal.mean() == pytest.approx(0.0, abs=0.01)
    assert normal.std() == pytest.approx(1.0, abs=0.01)
    assert (np.abs(normal) > 2.0).mean() == pytest.approx(0.0455, abs=0.003)
    assert np.abs(normal).max() < 8.3
    np.testing.assert_allclose(
        tissue.hash_normal(key, 43, np.arange(-2, 3)),
        THE_NORMAL_NUMBERS_OF_FIVE_KEYS,
        rtol=0,
        atol=LAST_DIGITS,
    )


def test_a_trait_is_a_normal_number_cut_off_at_two_standard_deviations(
    key: np.uint64,
) -> None:
    traits = [tissue.trait(key, index) for index in range(len(THE_FIRST_TRAITS))]
    assert all(type(value) is float for value in traits)
    np.testing.assert_allclose(traits, THE_FIRST_TRAITS, rtol=0, atol=LAST_DIGITS)
    # the first trait of this eye is one that the cut holds back
    uncut = tissue.hash_normal(key, tissue.STREAMS["traits"], np.arange(len(traits)))
    assert uncut[0] > 2.0 and traits[0] == 2.0
    np.testing.assert_array_equal(traits, np.clip(uncut, -2.0, 2.0))

    eyes = [tissue.seed_key(seed) for seed in range(2000)]
    first, second = (np.array([tissue.trait(eye, index) for eye in eyes]) for index in (0, 1))
    assert np.abs(first).max() == 2.0
    assert (np.abs(first) == 2.0).mean() == pytest.approx(0.0455, abs=0.015)
    assert first.mean() == pytest.approx(0.0, abs=0.07)
    # the standard deviation of a normal number that is cut off at two
    assert first.std() == pytest.approx(0.959, abs=0.04)
    assert abs(np.corrcoef(first, second)[0, 1]) < 0.08


######################################
# Names that a hash made, and places #
######################################


def test_the_hashes_of_the_pattern_are_the_numbers_it_was_measured_with() -> None:
    """Under the key of an eye, under the key of a bed and under an array of names: for
    the stream numbers of the table the hashes are those with which the pattern of the
    beds was built and measured. Twenty of them are held here."""
    stream = tissue.STREAMS
    eye = tissue.seed_key(EYE_OF_THE_PATTERN)
    assert isinstance(eye, np.uint64) and int(eye) == THE_KEY_OF_THAT_EYE

    beds = tissue.hash_u64(eye, stream["bed"], np.array([1, 2, 3]))
    assert beds.dtype == np.uint64
    assert tuple(int(bed) for bed in beds) == THE_KEYS_OF_ITS_BEDS
    superficial = tissue.hash_u64(eye, stream["bed"], 1)
    assert isinstance(superficial, np.uint64) and int(superficial) == THE_KEYS_OF_ITS_BEDS[0]

    # the key of a bed is one number that a hash made; the names of its tips are an array
    i, j, arm = (np.array(TIPS[name]) for name in ("i", "j", "arm"))
    tips = tissue.hash_u64(superficial, stream["seeds_1"], i, j, 10 + arm)
    assert tips.dtype == np.uint64 and tips.shape == (3,)
    assert tuple(int(tip) for tip in tips) == THE_NAMES_OF_THREE_TIPS

    # and the name of a tip is the key of the numbers that belong to the tip
    gains = tissue.hash01(tips, stream["wobble"], 7)
    assert gains.dtype == np.float64 and gains.shape == (3,)
    assert tuple(gains.tolist()) == THE_GAINS_OF_THE_TIPS
    ranks = tissue.hash_u64(tips, stream["rank"], 1)
    assert tuple(int(rank) for rank in ranks) == THE_RANKS_OF_THE_TIPS
    turns = tissue.hash_normal(tips, stream["wobble"], np.array([0, 1, 2]))
    np.testing.assert_allclose(turns, THE_TURNS_OF_THE_TIPS, rtol=0, atol=LAST_DIGITS)
    branches = tissue.hash_u64(tips, stream["branch"], np.array(BRANCHES), 3)
    assert tuple(int(branch) for branch in branches) == THE_NAMES_OF_THEIR_BRANCHES

    # a place is named by its 1 um cell
    cell_i, cell_j = tissue.cell_names(np.array(TWO_PLACES["x"]), np.array(TWO_PLACES["y"]))
    assert (tuple(cell_i.tolist()), tuple(cell_j.tolist())) == THE_CELLS_OF_THE_PLACES
    numbers = tissue.hash01(eye, stream["place"], cell_i, cell_j, 19)
    assert tuple(numbers.tolist()) == THE_NUMBERS_OF_THE_PLACES


def test_an_array_of_names_as_the_key_is_broadcast_with_the_keys() -> None:
    bed, seeds, branch, wobble = (
        tissue.STREAMS[name] for name in ("bed", "seeds_2", "branch", "wobble")
    )
    eye = tissue.seed_key(EYE_OF_THE_PATTERN)
    tips = np.array(THE_NAMES_OF_THREE_TIPS, dtype=np.uint64)
    knots = np.array([[4], [5]])
    table = tissue.hash01(tips[None, :], wobble, knots)
    assert table.shape == (2, 3)
    assert tuple(tuple(row) for row in table.tolist()) == THE_NUMBERS_OF_TWO_KNOTS
    # names of one axis against keys of another, without a new axis written out
    np.testing.assert_array_equal(tissue.hash01(tips, wobble, knots), table)

    # every entry is the hash under the name of that entry alone, by the definition
    cells = np.arange(-60, 60)
    names = tissue.hash_u64(tissue.hash_u64(eye, bed, 2), seeds, cells, cells[::-1], 10)
    assert names.dtype == np.uint64 and len(set(names.tolist())) == len(cells)
    hashes = tissue.hash_u64(names, branch, cells % 5, np.int64(3))
    assert hashes.shape == names.shape and hashes.dtype == np.uint64
    assert [int(h) for h in hashes] == [
        hash_of_whole_numbers(int(name), branch, int(cell) % 5, 3)
        for name, cell in zip(names, cells)
    ]
    assert [int(h) for h in hashes] == [
        int(tissue.hash_u64(name, branch, int(cell) % 5, 3))
        for name, cell in zip(names, cells)
    ]
    # the names alone are a key, and so is an array that holds one name or none
    alone = tissue.hash_u64(names, wobble)
    assert alone.shape == names.shape
    assert int(alone[17]) == hash_of_whole_numbers(int(names[17]), wobble)
    assert tissue.hash_u64(names[:1], wobble, 7).shape == (1,)
    assert tissue.hash_u64(names[:0], wobble, 7).shape == (0,)
    assert tissue.hash01(names[:0], wobble, cells[:0]).dtype == np.float64
    in_a_table = tissue.hash_u64(names.reshape(4, 30), wobble, np.int64(7))
    np.testing.assert_array_equal(in_a_table.ravel(), tissue.hash_u64(names, wobble, 7))
    one_name = tissue.hash_u64(np.array(names[3]), wobble, 7)
    assert int(one_name) == int(tissue.hash_u64(names[3], wobble, 7))
    # uniform and normal numbers of names are made of the same hashes
    uniform = tissue.hash01(names, wobble, 7)
    np.testing.assert_array_equal(
        uniform, (tissue.hash_u64(names, wobble, 7) >> np.uint64(11)).astype(float) / 2.0**53
    )
    np.testing.assert_array_equal(tissue.hash_normal(names, wobble, 7), ndtri(uniform))
    # however the names lie in memory, and the names are left as they were
    before = names.copy()
    backwards = tissue.hash_u64(names[::-1], wobble, 7)
    np.testing.assert_array_equal(backwards[::-1], tissue.hash_u64(names, wobble, 7))
    frozen = names.copy()
    frozen.setflags(write=False)
    np.testing.assert_array_equal(
        tissue.hash_u64(frozen, wobble, 7), tissue.hash_u64(names, wobble, 7)
    )
    np.testing.assert_array_equal(names, before)
    # names and keys that cannot be broadcast together are refused by numpy
    with pytest.raises(ValueError, match="broadcast"):
        tissue.hash_u64(names, wobble, cells[:7])


def test_a_key_is_the_key_of_an_eye_or_names_of_the_type_uint64(key: np.uint64) -> None:
    """An array of another type is no array of names: whole numbers of another type are
    keys of a hash, not what a hash made, and a floating-point number is neither."""
    names = tissue.hash_u64(key, 5, np.arange(4))
    no_names = (
        names.astype(np.int64),
        names.astype(np.uint32),
        names.astype(float),
        names.astype(object),
        names.tolist(),
        tuple(names),
        np.arange(4),
        np.array([True, False]),
        np.array(["7"]),
        float(key),
        0.5,
        np.float64(3.0),
        np.float32(3.0),
        int(key),
        np.int64(SEED),
        np.uint32(SEED),
        True,
        "7",
        None,
    )
    for wrong in no_names:
        for hashed in (tissue.hash_u64, tissue.hash01, tissue.hash_normal):
            with pytest.raises(TypeError, match="seed_key.*array of the type uint64"):
                hashed(wrong, 5, np.int64(1))
        for of_names in (tissue.rehash, tissue.normal_of):
            with pytest.raises(TypeError, match="names that a hash made.*uint64"):
                of_names(wrong)
    with pytest.raises(TypeError, match="got an array of the type int64"):
        tissue.hash_u64(names.astype(np.int64), 5)
    with pytest.raises(TypeError, match="got 0.5"):
        tissue.rehash(0.5)

    # a trait, a lattice and a noise belong to one key, as they did: an array of names
    # would be broadcast with their cells and waves
    box = (0.0, 0.2, 0.0, 0.2)
    for several in (names, names[:1], names.tolist(), int(key), float(key)):
        with pytest.raises(TypeError, match="one unsigned 64-bit number.*seed_key"):
            tissue.trait(several, 0)
        with pytest.raises(TypeError, match="one unsigned 64-bit number.*seed_key"):
            tissue.lattice(several, 3, 0.023, box, 0.45)
        with pytest.raises(TypeError, match="one unsigned 64-bit number.*seed_key"):
            tissue.square_lattice(several, 33, 0.05, 0.4, box, 0.2)
        with pytest.raises(TypeError, match="one unsigned 64-bit number.*seed_key"):
            tissue.waves(several, 41, (0.06, 0.25))
    # one name that a hash made is such a key: the key of a bed has its own lattice
    bed = tissue.hash_u64(key, tissue.STREAMS["bed"], 1)
    points, _, _ = tissue.lattice(bed, 3, 0.023, box, 0.45)
    of_the_eye, _, _ = tissue.lattice(key, 3, 0.023, box, 0.45)
    assert len(points) > 50 and points.tobytes() != of_the_eye.tobytes()
    assert type(tissue.trait(bed, 0)) is float
    assert tissue.waves(bed, 41, (0.06, 0.25))[0].shape == (24, 2)


def test_rehash_is_the_finaliser_of_splitmix64() -> None:
    """Once, on names: the published numbers of the generator come out of its states,
    and of ten names of the pattern the numbers with which it was measured."""
    assert int(tissue.rehash(np.uint64(0))) == SPLITMIX64_FROM_0[0] == mixed(0)
    for start, published in ((0, SPLITMIX64_FROM_0), (1234567, SPLITMIX64_FROM_1234567)):
        states = [(start + count * GOLDEN) & ALL_64_BITS for count in range(len(published))]
        mixed_again = tissue.rehash(np.array(states, dtype=np.uint64))
        assert mixed_again.dtype == np.uint64
        assert tuple(int(number) for number in mixed_again) == published
        for state, number in zip(states, published):
            alone = tissue.rehash(np.uint64(state))
            assert isinstance(alone, np.uint64) and int(alone) == number

    numbers = np.random.default_rng(6)
    names = numbers.integers(0, ALL_64_BITS, 500, dtype=np.uint64, endpoint=True)
    names[:3] = (0, ALL_64_BITS, 2**63)
    before = names.copy()
    again = tissue.rehash(names)
    assert again.shape == names.shape and again.dtype == np.uint64
    assert [int(name) for name in again] == [mixed(int(name)) for name in names]
    np.testing.assert_array_equal(names, before)
    assert len(set(again.tolist())) == len(names), "the finaliser is one to one"
    np.testing.assert_array_equal(tissue.rehash(names.reshape(5, 100)), again.reshape(5, 100))
    assert tissue.rehash(names[:0]).shape == (0,)
    # a hash is the finaliser folded over stream and keys: with no key, mixed once
    key = tissue.seed_key(SEED)
    assert tissue.hash_u64(key, 7) == tissue.rehash(key ^ tissue.rehash(np.uint64(7)))

    pieces = np.array(THE_NAMES_OF_TEN_PIECES, dtype=np.uint64)
    assert tuple(int(name) for name in tissue.rehash(pieces)) == THE_TEN_NAMES_MIXED_AGAIN


def test_the_normal_number_of_a_name_is_the_one_that_a_hash_gets(key: np.uint64) -> None:
    """The same conversion as in hash_normal: the normal quantile of the upper 53 bits,
    held within 2^-53 of 0 and of 1. The number of a strand is that of its name mixed
    once more, and for ten names of the pattern it is the number that was measured."""
    cells = np.arange(-5000, 5000)
    names = tissue.hash_u64(key, 43, cells)
    normal = tissue.normal_of(names)
    assert normal.shape == names.shape and normal.dtype == np.float64
    np.testing.assert_array_equal(normal, tissue.hash_normal(key, 43, cells))
    np.testing.assert_array_equal(
        normal, ndtri((names >> np.uint64(11)).astype(float) / 2.0**53)
    )
    assert isinstance(tissue.normal_of(names[0]), np.float64)
    assert float(tissue.normal_of(names[0])) == float(normal[0])
    np.testing.assert_array_equal(
        tissue.normal_of(names.reshape(100, 100)), normal.reshape(100, 100)
    )
    assert tissue.normal_of(names[:0]).shape == (0,)

    # the two ends: a name whose upper 53 bits are all 0 or all 1 has a finite number
    ends = tissue.normal_of(np.array([0, 2**11 - 1, ALL_64_BITS], dtype=np.uint64))
    assert np.isfinite(ends).all()
    assert ends[0] == ends[1] == ndtri(2.0**-53) and ends[0] < -8.2
    assert ends[2] == ndtri(1.0 - 2.0**-53) and 8.2 < ends[2] < 8.3

    pieces = np.array(THE_NAMES_OF_TEN_PIECES, dtype=np.uint64)
    eye = tissue.seed_key(EYE_OF_THE_PATTERN)
    superficial = tissue.hash_u64(eye, tissue.STREAMS["bed"], 1)
    named = tissue.hash_u64(
        superficial, tissue.STREAMS["lumen"], np.arange(100, 110), np.arange(-5, 5)
    )
    np.testing.assert_array_equal(named, pieces)
    np.testing.assert_allclose(
        tissue.normal_of(tissue.rehash(pieces)),
        THE_NORMAL_NUMBERS_OF_THE_MIXED_NAMES,
        rtol=0,
        atol=LAST_DIGITS,
    )


def test_a_place_is_named_by_the_cell_that_holds_it() -> None:
    """The index of a cell is the floor of the coordinate over the pitch: a place just
    below zero lies in the cell -1, not in the cell 0 with its neighbour above."""
    i, j = tissue.cell_names(np.array([-0.0004, 0.0004, 0.0]), np.array([0.0015, -2.0, 3.25]))
    assert i.dtype == np.int64 and j.dtype == np.int64
    assert i.tolist() == [-1, 0, 0] and j.tolist() == [1, -2000, 3250]
    # by the definition, in the arithmetic of the definition: one division, one floor
    numbers = np.random.default_rng(8)
    x, y = numbers.uniform(-12.0, 12.0, (2, 20_000))
    i, j = tissue.cell_names(x, y)
    assert i.shape == x.shape and j.shape == y.shape
    assert i.tolist() == [math.floor(value / 0.001) for value in x.tolist()]
    assert j.tolist() == [math.floor(value / 0.001) for value in y.tolist()]
    # every place lies in its cell, to the last digit of the division
    assert ((x / 0.001 >= i) & (x / 0.001 < i + 1)).all()
    assert len(set(zip(i.tolist(), j.tolist()))) > 19_990
    # On the border between two cells the last digit decides, and it is the last digit
    # of that division: a product with the inverse of the pitch names hundreds of these
    # places otherwise, and each of them would get another random number.
    for pitch in (0.001, 0.012, 0.02):
        on_borders = np.arange(-3000, 3001) * pitch
        i, j = tissue.cell_names(on_borders, -on_borders, pitch)
        assert i.tolist() == [math.floor(value / pitch) for value in on_borders.tolist()]
        assert j.tolist() == [math.floor(-value / pitch) for value in on_borders.tolist()]
        assert (i != np.floor(on_borders * (1.0 / pitch))).sum() > 100
        assert np.abs(i - np.arange(-3000, 3001)).max() == 1

    # another pitch: the cells of 20 um, and a pitch given as a whole number of mm
    i, j = tissue.cell_names(
        np.array([0.039, 0.040, -0.001]), np.array([1.0, -1.0, 0.0]), 0.02
    )
    assert i.tolist() == [1, 2, -1] and j.tolist() == [50, -50, 0]
    i, j = tissue.cell_names(np.array([2.5, -2.5]), np.array([0.0, 7.0]), 1)
    assert i.tolist() == [2, -3] and j.tolist() == [0, 7]

    # x and y each keep their shape; a single place gives two whole numbers
    i, j = tissue.cell_names(x.reshape(100, 200), y[:7])
    assert i.shape == (100, 200) and j.shape == (7,)
    i, j = tissue.cell_names(0.31337, -1.20004)
    assert isinstance(i, np.int64) and isinstance(j, np.int64) and (i, j) == (313, -1201)
    i, j = tissue.cell_names([0.5, 1.5], (2.5,))
    assert i.tolist() == [500, 1500] and j.tolist() == [2500]
    i, j = tissue.cell_names(np.zeros(0), np.zeros((0, 3)))
    assert i.shape == (0,) and j.shape == (0, 3) and i.dtype == np.int64
    # whole numbers of mm and single precision are places too
    i, j = tissue.cell_names(np.array([-2, 3]), np.array([0.25, -0.25], dtype=np.float32))
    assert i.tolist() == [-2000, 3000] and j.tolist() == [250, -250]


def test_the_cell_of_a_place_does_not_depend_on_where_it_stands_in_the_array() -> None:
    numbers = np.random.default_rng(9)
    x, y = numbers.uniform(-8.0, 8.0, (2, 3000))
    i, j = tissue.cell_names(x, y)
    alone = [tissue.cell_names(float(a), float(b)) for a, b in zip(x[:300], y[:300])]
    assert [int(cell) for cell, _ in alone] == i[:300].tolist()
    assert [int(cell) for _, cell in alone] == j[:300].tolist()
    order = numbers.permutation(len(x))
    for cells, again in zip(tissue.cell_names(x[order], y[order]), (i[order], j[order])):
        np.testing.assert_array_equal(cells, again)
    for length in (2, 3, 5, 7, 8, 9, 15, 16, 17, 31, 33, 63, 65, 127, 129):
        for start in range(0, 600, 53):
            part = slice(start, start + length)
            for cells, whole in zip(tissue.cell_names(x[part], y[part]), (i, j)):
                np.testing.assert_array_equal(cells, whole[part])
    for cells, whole in zip(tissue.cell_names(x[::-3], y[::-3]), (i, j)):
        np.testing.assert_array_equal(cells, whole[::-3])
    # and the hash of a place under its cell is the hash of that place alone
    key = tissue.seed_key(SEED)
    hashes = tissue.hash_u64(key, tissue.STREAMS["place"], i, j, 19)
    assert [int(h) for h in hashes[:50]] == [
        int(tissue.hash_u64(key, tissue.STREAMS["place"], *tissue.cell_names(a, b), 19))
        for a, b in zip(x[:50].tolist(), y[:50].tolist())
    ]


def test_what_has_no_cell_is_refused() -> None:
    """A pitch that is no length above zero, and a place whose coordinate is no finite
    number or whose cell has no 64-bit number: as whole numbers they would be
    anything."""
    places = np.array([0.5, -0.25])
    for pitch in (0.0, -0.001, float("nan"), float("inf"), True, "0.001", None, [0.001]):
        with pytest.raises(ValueError, match="pitch of the cells.*above 0 mm"):
            tissue.cell_names(places, places, pitch)
    for nowhere in (float("nan"), float("inf"), -float("inf"), 1e300):
        for x, y in ((np.array([0.5, nowhere]), places), (places, np.array([nowhere, 0.5]))):
            with warnings.catch_warnings():
                warnings.simplefilter("error")
                with pytest.raises(ValueError, match="A place has a cell where"):
                    tissue.cell_names(x, y)
                with np.errstate(all="raise"):
                    with pytest.raises(ValueError, match="A place has a cell where"):
                        tissue.cell_names(x, y)
        with pytest.raises(ValueError, match="A place has a cell where"):
            tissue.cell_names(nowhere, 0.5)
    with pytest.raises(ValueError, match="cells of 1e-300 mm"):
        tissue.cell_names(places, places, 1e-300)
    # the largest cells that have a number
    i, j = tissue.cell_names(np.array([9.0e15, -9.0e15]), np.array([0.0, 0.0]))
    assert i.tolist() == [math.floor(9.0e15 / 0.001), math.floor(-9.0e15 / 0.001)]
    with pytest.raises(ValueError, match="A place has a cell where"):
        tissue.cell_names(np.array([1.0e16]), np.array([0.0]))


############
# Lattices #
############


@pytest.mark.parametrize("boxes", BOXES)
@pytest.mark.parametrize(
    "spacing, jitter", [(0.023, 0.45), (0.035, 0.5), (0.023, 0.0), (0.011, 1.6), (0.011, 3.0)]
)
def test_the_triangular_lattice_of_a_box_is_the_part_of_a_larger_lattice_that_falls_in_it(
    key: np.uint64, boxes: str, spacing: float, jitter: float
) -> None:
    box, larger_box = BOXES[boxes]
    assert_is_the_part_in_the_box(
        tissue.lattice(key, 3, spacing, box, jitter),
        tissue.lattice(key, 3, spacing, larger_box, jitter),
        box,
    )


@pytest.mark.parametrize("boxes", BOXES)
@pytest.mark.parametrize(
    "pitch, angle, jitter",
    [
        (0.02, 0.6, 0.2),
        (0.02, 0.0, 0.3),
        (0.011, np.pi / 2 - 0.01, 0.0),
        (0.011, -2.2, 1.6),
        (0.011, 4.0, 3.0),
    ],
)
def test_the_square_lattice_of_a_box_is_the_part_of_a_larger_lattice_that_falls_in_it(
    key: np.uint64, boxes: str, pitch: float, angle: float, jitter: float
) -> None:
    box, larger_box = BOXES[boxes]
    assert_is_the_part_in_the_box(
        tissue.square_lattice(key, 33, pitch, angle, box, jitter),
        tissue.square_lattice(key, 33, pitch, angle, larger_box, jitter),
        box,
    )


def test_the_lattice_of_the_places_of_an_eye_is_the_part_of_a_larger_one(
    key: np.uint64,
) -> None:
    """At the pitch at which the places of an eye stand, over the whole fine retina."""
    box, larger_box = (-6.0, 6.5, -5.5, 5.0), (-13.0, 13.5, -11.0, 12.0)
    assert_is_the_part_in_the_box(
        tissue.square_lattice(key, 33, 0.25, 0.6, box, 0.2),
        tissue.square_lattice(key, 33, 0.25, 0.6, larger_box, 0.2),
        box,
    )


@pytest.mark.parametrize("box", [(-1.0, 1.0, -1.0, 1.0), (-5.3, -3.3, 3.2, 5.2)])
def test_every_cell_of_a_triangular_lattice_has_one_point_near_its_place(
    key: np.uint64, box: tissue.Box
) -> None:
    spacing, jitter = 0.023, 0.45
    reach = jitter * spacing
    points, i, j = tissue.lattice(key, 3, spacing, box, jitter)
    place = spacing * np.column_stack([i + (j % 2) / 2, j * np.sqrt(3.0) / 2])
    away = points - place
    distance = np.hypot(away[:, 0], away[:, 1])
    assert distance.max() <= reach * (1 + 1e-9)
    assert inside(points, box).all()
    cells = set(zip(i.tolist(), j.tolist()))
    assert len(cells) == len(i), "a cell has two points"

    # every cell whose point cannot lie outside the box is there
    x0, x1, y0, y1 = box
    row = spacing * np.sqrt(3.0) / 2
    all_i, all_j = np.meshgrid(
        np.arange(int(x0 / spacing) - 5, int(x1 / spacing) + 6),
        np.arange(int(y0 / row) - 5, int(y1 / row) + 6),
    )
    all_i, all_j = all_i.ravel(), all_j.ravel()
    places = spacing * np.column_stack([all_i + (all_j % 2) / 2, all_j * np.sqrt(3.0) / 2])
    sure = inside(places, (x0 + reach, x1 - reach, y0 + reach, y1 - reach))
    assert sure.sum() > 8000
    assert set(zip(all_i[sure].tolist(), all_j[sure].tolist())) <= cells
    # and one cell takes the area of a triangular lattice
    area = (x1 - x0) * (y1 - y0)
    assert len(points) == pytest.approx(area / (spacing * row), rel=0.01)

    # the point lies anywhere in the disc about its place with the same chance
    assert ((distance / reach) ** 2).mean() == pytest.approx(0.5, abs=0.015)
    assert np.histogram((distance / reach) ** 2, bins=4, range=(0, 1))[0].min() > 2000
    direction = np.arctan2(away[:, 1], away[:, 0])
    assert abs(np.cos(direction).mean()) < 0.03 and abs(np.sin(direction).mean()) < 0.03
    assert np.histogram(direction, bins=8, range=(-np.pi, np.pi))[0].min() > 900

    # without jitter the points are the places; another stream and another eye have
    # other points in the same cells
    still, still_i, still_j = tissue.lattice(key, 3, spacing, box, 0.0)
    still_place = spacing * np.column_stack(
        [still_i + (still_j % 2) / 2, still_j * np.sqrt(3.0) / 2]
    )
    np.testing.assert_allclose(still, still_place, rtol=0, atol=1e-12)
    for other in (
        tissue.lattice(key, 4, spacing, box, jitter),
        tissue.lattice(tissue.seed_key(SEED + 1), 3, spacing, box, jitter),
    ):
        assert len(other[0]) != len(points) or not np.allclose(other[0], points)


@pytest.mark.parametrize("box", [(-1.0, 1.0, -1.0, 1.0), (-5.3, -3.3, 3.2, 5.2)])
@pytest.mark.parametrize("angle", [0.0, 0.6, -1.9])
def test_every_cell_of_a_square_lattice_has_one_point_near_its_turned_place(
    key: np.uint64, box: tissue.Box, angle: float
) -> None:
    pitch, jitter = 0.02, 0.2
    reach = jitter * pitch
    points, i, j = tissue.square_lattice(key, 33, pitch, angle, box, jitter)

    def places_of(cell_i: np.ndarray, cell_j: np.ndarray) -> np.ndarray:
        u, v = pitch * (cell_i + 0.5), pitch * (cell_j + 0.5)
        return np.column_stack(
            [u * np.cos(angle) - v * np.sin(angle), u * np.sin(angle) + v * np.cos(angle)]
        )

    away = points - places_of(i, j)
    distance = np.hypot(away[:, 0], away[:, 1])
    assert distance.max() <= reach * (1 + 1e-9)
    assert inside(points, box).all()
    cells = set(zip(i.tolist(), j.tolist()))
    assert len(cells) == len(i), "a cell has two points"

    # every cell whose point cannot lie outside the box is there: of all cells within
    # the circle about the origin that holds the box
    x0, x1, y0, y1 = box
    farthest = int(np.hypot(max(abs(x0), abs(x1)), max(abs(y0), abs(y1))) / pitch) + 3
    index = np.arange(-farthest, farthest + 1)
    all_i, all_j = (grid.ravel() for grid in np.meshgrid(index, index))
    sure = inside(places_of(all_i, all_j), (x0 + reach, x1 - reach, y0 + reach, y1 - reach))
    assert sure.sum() > 9000
    assert set(zip(all_i[sure].tolist(), all_j[sure].tolist())) <= cells
    assert len(points) == pytest.approx((x1 - x0) * (y1 - y0) / pitch**2, rel=0.01)

    assert ((distance / reach) ** 2).mean() == pytest.approx(0.5, abs=0.015)
    direction = np.arctan2(away[:, 1], away[:, 0])
    assert abs(np.cos(direction).mean()) < 0.03 and abs(np.sin(direction).mean()) < 0.03


def test_a_lattice_is_the_one_it_was(key: np.uint64) -> None:
    for lattice, expected in (
        (tissue.lattice, A_TRIANGULAR_LATTICE),
        (tissue.square_lattice, A_SQUARE_LATTICE),
    ):
        arguments = {
            name: value
            for name, value in expected.items()
            if name not in ("points", "i", "j")
        }
        points, i, j = lattice(key, **arguments)
        assert (tuple(i.tolist()), tuple(j.tolist())) == (expected["i"], expected["j"])
        np.testing.assert_allclose(points, expected["points"], rtol=0, atol=LAST_DIGITS)


def test_a_lattice_needs_a_spacing_above_zero_and_a_jitter_from_zero_up(
    key: np.uint64,
) -> None:
    box = (0.0, 1.0, 0.0, 1.0)
    for spacing in (0.0, -0.023, float("nan")):
        with pytest.raises(ValueError, match="spacing of a lattice"):
            tissue.lattice(key, 3, spacing, box, 0.45)
        with pytest.raises(ValueError, match="pitch of a lattice"):
            tissue.square_lattice(key, 33, spacing, 0.6, box, 0.2)
    for jitter in (-0.1, float("nan")):
        with pytest.raises(ValueError, match="jitter of a lattice"):
            tissue.lattice(key, 3, 0.023, box, jitter)
        with pytest.raises(ValueError, match="jitter of a lattice"):
            tissue.square_lattice(key, 33, 0.25, 0.6, box, jitter)
    # a box that holds nothing has no points
    points, i, j = tissue.lattice(key, 3, 0.023, (1.0, 1.0, 0.0, 1.0), 0.45)
    assert points.shape == (0, 2) and len(i) == len(j) == 0
    points, i, j = tissue.square_lattice(key, 33, 0.25, 0.6, (0.0, 1.0, 0.5, 0.5), 0.2)
    assert points.shape == (0, 2) and len(i) == len(j) == 0


def test_a_lattice_needs_a_box_of_four_numbers_that_is_not_inside_out(
    key: np.uint64,
) -> None:
    """A box is x0, x1, y0, y1. Inside out it would hold no point without a word, and
    with a number that is none it has no cells to look through."""
    no_boxes = (
        (1.0, -1.0, -1.0, 1.0),
        (-1.0, 1.0, 1.0, -1.0),
        (float("nan"), 1.0, -1.0, 1.0),
        (-1.0, float("inf"), -1.0, 1.0),
        (-1.0, 1.0, -1.0),
        (-1.0, 1.0, -1.0, 1.0, 0.0),
        (-1.0, 1.0, -1.0, "1"),
        (-1.0, 1.0, -1.0, None),
        1.0,
        None,
    )
    for box in no_boxes:
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            tissue.lattice(key, 3, 0.023, box, 0.45)
        with pytest.raises(ValueError, match="A box is x0, x1, y0, y1 in mm"):
            tissue.square_lattice(key, 33, 0.25, 0.6, box, 0.2)
    for angle in (float("nan"), float("inf")):
        with pytest.raises(ValueError, match="angle of a lattice is a number of radians"):
            tissue.square_lattice(key, 33, 0.25, angle, (0.0, 1.0, 0.0, 1.0), 0.2)
    # a box given as a list or as an array is a box
    as_tuple = tissue.lattice(key, 3, 0.023, (0.0, 0.2, 0.0, 0.2), 0.45)
    for box in ([0.0, 0.2, 0.0, 0.2], np.array([0.0, 0.2, 0.0, 0.2])):
        for one, other in zip(tissue.lattice(key, 3, 0.023, box, 0.45), as_tuple):
            np.testing.assert_array_equal(one, other)


#########
# Noise #
#########


def test_the_noise_of_a_place_does_not_depend_on_where_it_stands_in_the_array(
    key: np.uint64,
) -> None:
    field = tissue.waves(key, 41, (0.06, 0.25))
    numbers = np.random.default_rng(3)
    places = numbers.uniform(-8.0, 8.0, (3000, 2))
    noise = tissue.noise(places, field)
    assert noise.shape == (3000,) and noise.dtype == np.float64

    alone = [float(tissue.noise(place[None, :], field)[0]) for place in places[:300]]
    assert alone == noise[:300].tolist()
    assert [float(tissue.noise(place, field)) for place in places[:20]] == noise[:20].tolist()
    order = numbers.permutation(len(places))
    np.testing.assert_array_equal(tissue.noise(places[order], field), noise[order])
    # in arrays of every length, which numpy cuts into other groups for its instructions
    for length in (2, 3, 5, 7, 8, 9, 15, 16, 17, 31, 33, 63, 65, 127, 129):
        for start in range(0, 600, 53):
            part = slice(start, start + length)
            np.testing.assert_array_equal(tissue.noise(places[part], field), noise[part])
    # and however the array lies in memory
    np.testing.assert_array_equal(tissue.noise(places[::-3], field), noise[::-3])
    np.testing.assert_array_equal(tissue.noise(np.asfortranarray(places), field), noise)
    in_a_table = tissue.noise(places.reshape(60, 50, 2), field)
    np.testing.assert_array_equal(in_a_table, noise.reshape(60, 50))


def test_a_noise_has_unit_variance_and_the_wavelengths_asked_for(key: np.uint64) -> None:
    shortest, longest = 0.06, 0.25
    vectors, phases = tissue.waves(key, 41, (shortest, longest))
    assert vectors.shape == (24, 2) and phases.shape == (24,)
    wavelength = 2.0 * np.pi / np.hypot(vectors[:, 0], vectors[:, 1])
    assert shortest <= wavelength.min() and wavelength.max() < longest
    assert 0.0 <= phases.min() and phases.max() < 2.0 * np.pi

    numbers = np.random.default_rng(4)
    places = numbers.uniform(-10.0, 10.0, (200_000, 2))
    noise = tissue.noise(places, (vectors, phases))
    assert noise.mean() == pytest.approx(0.0, abs=0.02)
    assert noise.var() == pytest.approx(1.0, abs=0.05)
    assert np.abs(noise).max() <= np.sqrt(2.0 * 24)
    # smooth: places a tenth of the shortest wave apart have nearly the same noise
    beside = places + np.array([shortest / 10.0, 0.0])
    assert np.corrcoef(noise, tissue.noise(beside, (vectors, phases)))[0, 1] > 0.9
    # another stream and another eye have another noise
    for other in (
        tissue.waves(key, 42, (shortest, longest)),
        tissue.waves(tissue.seed_key(SEED + 1), 41, (shortest, longest)),
    ):
        assert abs(np.corrcoef(noise, tissue.noise(places, other))[0, 1]) < 0.03

    # a wave is fixed by its number: more waves leave the first ones as they are
    many_vectors, many_phases = tissue.waves(key, 41, (shortest, longest), count=4000)
    assert many_vectors[:24].tobytes() == vectors.tobytes()
    assert many_phases[:24].tobytes() == phases.tobytes()
    # directions and phases are uniform, wavelengths uniform in their logarithm
    wavelength = 2.0 * np.pi / np.hypot(many_vectors[:, 0], many_vectors[:, 1])
    share = np.log(wavelength / shortest) / np.log(longest / shortest)
    assert -1e-12 <= share.min() and share.max() < 1.0 + 1e-12
    direction = np.arctan2(many_vectors[:, 1], many_vectors[:, 0]) % (2.0 * np.pi)
    for uniform, upper in (
        (share, 1.0),
        (direction, 2.0 * np.pi),
        (many_phases, 2.0 * np.pi),
    ):
        assert uniform.mean() / upper == pytest.approx(0.5, abs=0.02)
        assert np.histogram(uniform, bins=10, range=(0.0, upper))[0].min() > 320
    for first, second in ((share, direction), (share, many_phases), (direction, many_phases)):
        assert abs(np.corrcoef(first, second)[0, 1]) < 0.06
    # one wavelength is asked for with twice the same length, in either order of two
    one_length, _ = tissue.waves(key, 41, (0.1, 0.1))
    np.testing.assert_allclose(
        np.hypot(one_length[:, 0], one_length[:, 1]), 2.0 * np.pi / 0.1
    )
    turned_round, _ = tissue.waves(key, 41, (longest, shortest))
    wavelength = 2.0 * np.pi / np.hypot(turned_round[:, 0], turned_round[:, 1])
    assert shortest < wavelength.min() and wavelength.max() <= longest


def test_a_noise_is_the_one_it_was(key: np.uint64) -> None:
    vectors, phases = tissue.waves(key, A_NOISE["stream"], A_NOISE["lengths"])
    np.testing.assert_allclose(vectors[:2], A_NOISE["vectors"], rtol=0, atol=LAST_DIGITS)
    np.testing.assert_allclose(phases[:2], A_NOISE["phases"], rtol=0, atol=LAST_DIGITS)
    noise = tissue.noise(np.array(A_NOISE["places"]), (vectors, phases))
    np.testing.assert_allclose(noise, A_NOISE["values"], rtol=0, atol=LAST_DIGITS)


def test_a_noise_of_the_pattern_is_the_one_it_was_measured_with() -> None:
    """Its waves to 1e-12 of their size and its values to 1e-10: the numbers are those
    of one machine, and the functions of numpy with which a wave vector is made can give
    another last digit on another."""
    pinned = A_NOISE_OF_THE_PATTERN
    key = tissue.seed_key(EYE_OF_THE_PATTERN)
    stream = THE_STREAMS[pinned["stream"]]
    vectors, phases = tissue.waves(key, stream, pinned["lengths"], component=0)
    assert vectors.shape == (24, 2) and phases.shape == (24,)
    expected = np.array(pinned["vectors"])
    size = np.hypot(expected[:, 0], expected[:, 1])
    off = np.hypot(*(vectors[:3] - expected).T) / size
    assert off.max() < 1e-12
    np.testing.assert_allclose(phases[:3], pinned["phases"], rtol=0, atol=1e-12)
    places = np.array(pinned["places"])
    assert np.hypot(places[:, 0], places[:, 1]).max() < 3.0
    np.testing.assert_allclose(
        tissue.noise(places, (vectors, phases)), pinned["values"], rtol=0, atol=1e-10
    )
    last = tissue.waves(key, stream, pinned["lengths"], component=5)
    np.testing.assert_allclose(
        tissue.noise(places, last), pinned["values_of_component_5"], rtol=0, atol=1e-10
    )


def test_the_waves_of_a_noise_are_computed_in_the_way_of_the_tissue_that_reads_them(
    key: np.uint64,
) -> None:
    """To the last bit, because a bed that is grown from a noise is another bed when a
    wave vector differs in its last digit. With a component: the wavelength as the
    exponential of a logarithm and the direction by numpy's functions, over all waves at
    once, as the pattern of the beds was measured. Without one: one wave at a time with
    the functions of the C library, as the layer model was pinned."""
    wave = np.arange(24)
    places = np.random.default_rng(8).uniform(-3.0, 3.0, (500, 2))
    for lengths, components in (((0.4, 1.0), 6), ((0.025, 0.07), 1), ((0.06, 0.18), 2)):
        shortest, longest = lengths
        for c in range(components):
            share = tissue.hash01(key, 41, c, wave, 0)
            wavelength = np.exp(
                np.log(shortest) + (np.log(longest) - np.log(shortest)) * share
            )
            angle = 2 * np.pi * tissue.hash01(key, 41, c, wave, 1)
            phase = 2 * np.pi * tissue.hash01(key, 41, c, wave, 2)
            vectors, phases = tissue.waves(key, 41, lengths, component=c)
            along_x = 2 * np.pi / wavelength * np.cos(angle)
            along_y = 2 * np.pi / wavelength * np.sin(angle)
            assert vectors[:, 0].tobytes() == along_x.tobytes(), (lengths, c)
            assert vectors[:, 1].tobytes() == along_y.tobytes(), (lengths, c)
            assert phases.tobytes() == phase.tobytes(), (lengths, c)
            # the noise is the sum of the cosines, wave after wave
            total = np.zeros(len(places))
            for per_x, per_y, shift in zip(along_x, along_y, phase):
                total += np.cos(per_x * places[:, 0] + per_y * places[:, 1] + shift)
            summed = np.sqrt(2.0 / 24) * total
            assert tissue.noise(places, (vectors, phases)).tobytes() == summed.tobytes()

        vectors, phases = tissue.waves(key, 41, lengths)
        shares = tissue.hash01(key, 41, wave, 3).tolist()
        angles = (2.0 * np.pi * tissue.hash01(key, 41, wave, 1)).tolist()
        one_by_one = []
        for share, angle in zip(shares, angles):
            per_mm = 2.0 * math.pi / (shortest * (longest / shortest) ** share)
            one_by_one.append((per_mm * math.cos(angle), per_mm * math.sin(angle)))
        assert vectors.tobytes() == np.array(one_by_one).tobytes(), lengths
        assert phases.tobytes() == (2.0 * np.pi * tissue.hash01(key, 41, wave, 2)).tobytes()


def test_a_component_of_a_noise_is_a_noise_of_its_own(key: np.uint64) -> None:
    shortest, longest = 0.06, 0.25
    numbers = np.random.default_rng(6)
    places = numbers.uniform(-10.0, 10.0, (100_000, 2))
    without = tissue.waves(key, 41, (shortest, longest))
    components = [tissue.waves(key, 41, (shortest, longest), component=c) for c in range(4)]
    for vectors, phases in components:
        assert vectors.shape == (24, 2) and phases.shape == (24,)
        assert vectors.dtype == np.float64 and phases.dtype == np.float64
        wavelength = 2.0 * np.pi / np.hypot(vectors[:, 0], vectors[:, 1])
        assert shortest <= wavelength.min() and wavelength.max() < longest
        assert 0.0 <= phases.min() and phases.max() < 2.0 * np.pi
        noise = tissue.noise(places, (vectors, phases))
        assert noise.mean() == pytest.approx(0.0, abs=0.03)
        assert noise.var() == pytest.approx(1.0, abs=0.07)
    # no two components are one noise, and none is the noise that has no component
    noises = [tissue.noise(places, field) for field in (without, *components)]
    for first in range(len(noises)):
        for second in range(first):
            assert abs(np.corrcoef(noises[first], noises[second])[0, 1]) < 0.04
    assert without[0].tobytes() != components[0][0].tobytes()
    assert without[1].tobytes() != components[0][1].tobytes()

    # the three numbers of wave n of component c are the hashes of (c, n, 0), (c, n, 1)
    # and (c, n, 2): wavelength, direction, phase
    for component, (vectors, phases) in enumerate(components):
        for wave in range(24):
            share, turn, shift = (
                hash_of_whole_numbers(int(key), 41, component, wave, draw_) / 2**64
                for draw_ in (0, 1, 2)
            )
            length = math.exp(
                math.log(shortest) + (math.log(longest) - math.log(shortest)) * share
            )
            per_mm = 2.0 * math.pi / length
            direction = 2.0 * math.pi * turn
            assert vectors[wave] == pytest.approx(
                (per_mm * math.cos(direction), per_mm * math.sin(direction)),
                rel=1e-9,
                abs=1e-9,
            )
            assert phases[wave] == pytest.approx(2.0 * math.pi * shift, abs=1e-9)
    # and without a component those of (n, 3), (n, 1) and (n, 2), as they were
    vectors, phases = without
    for wave in range(24):
        share, turn, shift = (
            hash_of_whole_numbers(int(key), 41, wave, draw_) / 2**64 for draw_ in (3, 1, 2)
        )
        per_mm = 2.0 * math.pi / (shortest * (longest / shortest) ** share)
        direction = 2.0 * math.pi * turn
        assert vectors[wave] == pytest.approx(
            (per_mm * math.cos(direction), per_mm * math.sin(direction)), rel=1e-9, abs=1e-9
        )
        assert phases[wave] == pytest.approx(2.0 * math.pi * shift, abs=1e-9)

    # a wave of a component is fixed by its number, as one without
    many = tissue.waves(key, 41, (shortest, longest), count=300, component=3)
    assert many[0][:24].tobytes() == components[3][0].tobytes()
    assert many[1][:24].tobytes() == components[3][1].tobytes()
    # the component is a whole number of any type of whole numbers
    as_numpy = tissue.waves(key, 41, (shortest, longest), component=np.int64(3))
    assert as_numpy[0].tobytes() == components[3][0].tobytes()
    assert as_numpy[1].tobytes() == components[3][1].tobytes()


def test_a_component_is_a_whole_number_from_zero_up_or_none(key: np.uint64) -> None:
    """True or false is no component: taken for 1 or 0 it would be another noise than the
    one without components that was meant."""
    for component in (0.0, 1.5, "0", True, False, np.bool_(True), (0,), np.float64(2.0)):
        with pytest.raises(TypeError, match="component of a noise is a whole number from 0"):
            tissue.waves(key, 41, (0.06, 0.25), component=component)  # type: ignore[arg-type]
    for component in (-1, np.int64(-3), 2**63):
        with pytest.raises(ValueError, match="or None for a noise that is made without"):
            tissue.waves(key, 41, (0.06, 0.25), component=component)
    # a noise with a component is refused what one without is
    with pytest.raises(ValueError, match="wavelengths of a noise"):
        tissue.waves(key, 41, (0.0, 0.25), component=0)
    with pytest.raises(ValueError, match="one wave or more, got 0 waves"):
        tissue.waves(key, 41, (0.06, 0.25), count=0, component=0)
    with pytest.raises(ValueError, match="one for every use; got 40"):
        tissue.waves(key, 40, (0.06, 0.25), component=0)
    with pytest.raises(TypeError, match="one unsigned 64-bit number"):
        tissue.waves(np.array([key, key]), 41, (0.06, 0.25), component=0)  # type: ignore[arg-type]


def test_a_noise_needs_two_wavelengths_above_zero(key: np.uint64) -> None:
    for lengths in ((0.0, 0.25), (0.06, -0.25), (float("nan"), 0.25)):
        with pytest.raises(ValueError, match="wavelengths of a noise"):
            tissue.waves(key, 41, lengths)
    for lengths in ((0.06,), (0.06, 0.15, 0.25), 0.2, None, (0.06, float("inf")), ("a", "b")):
        with pytest.raises(ValueError, match="wavelengths of a noise are two lengths"):
            tissue.waves(key, 41, lengths)


def test_a_noise_needs_a_wave_and_places_of_x_and_y(key: np.uint64) -> None:
    """A noise of no waves would divide by nothing, and of a place that is not x and y
    the first two numbers would be taken for it without a word."""
    for count in (0, -3):
        with pytest.raises(ValueError, match=f"one wave or more, got {count} waves"):
            tissue.waves(key, 41, (0.06, 0.25), count=count)
    with pytest.raises(TypeError):
        tissue.waves(key, 41, (0.06, 0.25), count=2.5)  # type: ignore[arg-type]
    one_wave = tissue.waves(key, 41, (0.06, 0.25), count=1)
    assert one_wave[0].shape == (1, 2) and one_wave[1].shape == (1,)
    assert abs(float(tissue.noise(np.zeros(2), one_wave))) <= math.sqrt(2.0)

    field = tissue.waves(key, 41, (0.06, 0.25))
    for places in (np.zeros(3), np.zeros((3, 3)), np.zeros((4, 1)), 0.5, np.zeros((2, 0))):
        with pytest.raises(ValueError, match="x and y along the last axis"):
            tissue.noise(places, field)
    assert tissue.noise(np.zeros((0, 2)), field).shape == (0,)
    no_waves = (np.zeros((0, 2)), np.zeros(0))
    with pytest.raises(ValueError, match="this field has none"):
        tissue.noise(np.zeros((3, 2)), no_waves)


#############################
# No generator; the streams #
#############################


def test_the_module_makes_no_random_generator() -> None:
    """All that it takes from numpy's random numbers is the seed sequence, which makes
    a whole number of a seed and is no generator."""
    tree = ast.parse(Path(tissue.__file__).read_text(encoding="utf-8"))
    names = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
    attributes = {node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)}
    assert len(names) > 30 and "SeedSequence" in attributes, "the module was not read"
    generators = {"default_rng", "RandomState", "Generator"}
    assert not (names | attributes) & generators
    of_numpy_random = {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Attribute)
        and node.value.attr == "random"
    }
    assert of_numpy_random == {"SeedSequence"}

    # and it imports no module of random numbers and nothing of this package: every
    # other module of the capillary beds may import it
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            imported.add(node.module)
    assert {"numpy", "scipy.special"} <= imported
    for module in imported:
        assert "random" not in module and not module.startswith("vivarium"), module


def test_nothing_advances_a_generator() -> None:
    """Numpy's own generator and Python's are where they were."""
    numpy_before, python_before = np.random.get_state(), random.getstate()
    everything(tissue.seed_key(SEED))
    numpy_after = np.random.get_state()
    assert numpy_after[0] == numpy_before[0] and numpy_after[2:] == numpy_before[2:]
    np.testing.assert_array_equal(numpy_after[1], numpy_before[1])
    assert random.getstate() == python_before


def test_the_streams_are_the_listed_uses_with_their_numbers() -> None:
    """Name for name and number for number, in the order of the numbers, and no number
    twice: two uses under one number would share every random number. The 24 uses of a
    field with side trees stand last, under numbers above every other: the 37 uses that
    the table had before them are the uses that they were. The seven numbers that were given
    up are those of no use."""
    assert THE_TABLE_OF_THE_MODULE == THE_STREAMS
    assert list(THE_TABLE_OF_THE_MODULE) == list(THE_STREAMS)
    numbers = list(THE_TABLE_OF_THE_MODULE.values())
    assert len(numbers) == len(set(numbers)) == 61
    assert numbers == sorted(numbers)
    assert all(type(number) is int for number in numbers)
    assert tuple(THE_TABLE_OF_THE_MODULE)[37:] == OF_THE_SIDE_TREES
    of_side_trees = [n for n in range(52040, 52066) if n not in GIVEN_UP]
    assert numbers[37:] == of_side_trees and numbers[36] == 52012
    assert not set(GIVEN_UP) & set(numbers)
    # what a test lists for itself is gone with the test: the table is the module's
    assert set(tissue.STREAMS) - set(THE_USES_OF_THE_TESTS) == set(THE_STREAMS)


def test_the_streams_of_the_layer_model_keep_their_numbers_and_no_other_does() -> None:
    """The layers of every eye follow from five numbers, which are those of the places
    that their names had in the table of an earlier design. Of its other 42 names, 35
    are gone and seven are names of other uses under other numbers."""
    assert len(EARLIER_NAMES) == len(set(EARLIER_NAMES)) == 47
    earlier = {name: number for number, name in enumerate(EARLIER_NAMES)}
    for name in READ_BY_THE_LAYER_MODEL:
        assert THE_TABLE_OF_THE_MODULE[name] == earlier[name], name
    assert [earlier[name] for name in READ_BY_THE_LAYER_MODEL] == [0, 1, 8, 14, 20]
    others = [name for name in EARLIER_NAMES if name not in READ_BY_THE_LAYER_MODEL]
    assert len(others) == 42
    kept = [name for name in others if name in THE_TABLE_OF_THE_MODULE]
    assert sorted(kept) == sorted(NAMED_AGAIN)
    for name in NAMED_AGAIN:
        assert THE_TABLE_OF_THE_MODULE[name] >= 51014 > earlier[name], name
    # and no number of that table but the five is a stream today
    assert set(range(47)) & set(THE_TABLE_OF_THE_MODULE.values()) == {0, 1, 8, 14, 20}

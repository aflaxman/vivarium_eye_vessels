"""Randomness that is fixed in the tissue of an eye: hashes, lattices and smooth noise.

A hash is whole-number arithmetic, so its numbers are the same on every machine. The
numbers that are written out in full below hold that: the keys of seeds of several
lengths, hashes of fixed keys under them, and the first numbers of the published
generator whose finaliser the hash is. What is made from hashes with a square root, a
cosine or a normal quantile can differ in its last digit from one numerical library to
another: where such a number is written out it is compared to nine decimals, and it is
compared exactly where two calls on one machine have to agree, the lattice of a box
with the lattice of a larger box, and the noise of a place with the noise of the same
place elsewhere in an array.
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

# The uses of the hashes in their order: the number of a stream is its place in this list.
STREAM_NAMES = """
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
    """One result of every public function that takes a key, and the noise."""
    cells = np.arange(-40, 40)
    field = tissue.waves(key, 41, (0.06, 0.25))
    places = np.column_stack([cells * 0.11, cells * -0.07])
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
    """Two uses that each took a number of their own beyond the list would share every
    random number without a word, so a use has to be listed first."""
    last = max(tissue.STREAMS.values())
    assert last == 46
    cells = np.arange(5)
    listed = tissue.hash_u64(key, last, cells)
    assert [int(h) for h in listed] == [
        hash_of_whole_numbers(int(key), last, cell) for cell in range(5)
    ]
    refusal = "number of tissue.STREAMS, 0 to 46, one for every use; got {}"
    for stream in (last + 1, 99, 2**32, 2**64, 10**30):
        for hashed in (tissue.hash_u64, tissue.hash01, tissue.hash_normal):
            with pytest.raises(ValueError, match=refusal.format(stream)):
                hashed(key, stream, cells)
        with pytest.raises(ValueError, match=refusal.format(stream)):
            tissue.lattice(key, stream, 0.05, (0.0, 1.0, 0.0, 1.0), 0.3)
        with pytest.raises(ValueError, match=refusal.format(stream)):
            tissue.square_lattice(key, stream, 0.05, 0.3, (0.0, 1.0, 0.0, 1.0), 0.3)
        with pytest.raises(ValueError, match=refusal.format(stream)):
            tissue.waves(key, stream, (0.1, 0.4))
    # asked for, any whole number of 64 bits is a stream, with the hash of the definition
    for stream in (last + 1, 99, 2**64 - 1):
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
    # and a listed stream is the same number either way
    np.testing.assert_array_equal(tissue.hash_u64(key, last, cells, any_stream=True), listed)


def test_hashes_do_not_depend_on_how_numpy_reports_errors(key: np.uint64) -> None:
    """Their arithmetic overflows by intent. Vivarium makes numpy raise on an overflow,
    and by itself numpy warns of one between two single numbers."""
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        ordinary = everything(key)
        with np.errstate(all="raise"):
            strict = everything(tissue.seed_key(SEED))
    assert len(strict) == len(ordinary) == 14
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


def test_the_streams_are_the_listed_uses_in_their_order() -> None:
    assert len(STREAM_NAMES) == len(set(STREAM_NAMES)) == 47
    assert list(tissue.STREAMS) == STREAM_NAMES
    assert list(tissue.STREAMS.values()) == list(range(47))
    assert all(type(number) is int for number in tissue.STREAMS.values())

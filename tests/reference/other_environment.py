"""What another numerical environment does to a network: measured here, and held by
nothing.

Growth turns the last digit of an exponential or a cosine into another course of a
capillary, and numpy computes these functions with other instructions on another
processor. The tests hold two builds of one field together with tolerances
(``ELSEWHERE`` and ``OTHERWISE`` of ``tests/test_retina_capillaries.py``); the numbers
behind the tolerances were measured with this module, and whoever changes a tolerance
measures again:

    NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR" \
        python -m reference.other_environment
    python -m reference.other_environment --eye 31337

both run from ``tests``. The first is the generator with which the pattern was built
and measured, as it is, run where numpy computes as the process is told, against the
networks that it saved for the three eyes of the reference: what ``ELSEWHERE`` is
three times of. It needs the files of the reference and ``networkx``. The second is the
package alone: the eye of a seed is grown and one field of it is built in this process,
and again in a process that is told to leave numpy's code beyond AVX2 unused, and the
two fields are held together. There the node table of the eye can have a node more or
fewer as well, and the beds about such a node differ in more than they do when both
processes are handed one node table, which is the case that the tests hold.

``matched`` holds two networks together by the places of their nodes, and the tests
use it too. The module holds no rule of the pattern.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from reference import compare, convert, sources
from scipy.spatial import cKDTree

from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus

Tables = tuple[pd.DataFrame, pd.DataFrame]

# The field that the package is measured on unless another is given: centre (x, y) and
# side in mm, the small field of the tests.
CENTRE, SIDE = (0.6137, -0.4051), 1.5

# What a process of its own runs to grow the eye of a seed and to build one field of it:
# it is given the places where Python looks for modules, the seed, the centre and the
# side of the field and the beginning of the names of the files, and prints the rows of
# the node table that it grew.
_ELSEWHERE = """
import json, sys
sys.path[:0] = json.loads(sys.argv[1])
from vivarium_eye_vessels.retina import capillaries, interchange, network, plexus
seed = int(sys.argv[2])
centre, side = (float(sys.argv[3]), float(sys.argv[4])), float(sys.argv[5])
state = plexus.run(seed)
table = network.vessel_network(state, seed)
interchange.save(sys.argv[6], *capillaries.network(state, table, centre, side))
print(json.dumps({"rows": len(table)}))
"""


def numpy_features_beyond_avx2() -> list[str]:
    """The sets of instructions beyond AVX2 for which numpy has code of its own and
    which this processor has: what a process can be told to leave unused. None where
    numpy does not say what it was built for."""
    built: Any = None
    for package in ("numpy._core", "numpy.core"):
        try:
            built = importlib.import_module(f"{package}._multiarray_umath")
            break
        except ImportError:
            continue
    has = getattr(built, "__cpu_features__", {})
    return [
        name
        for name in getattr(built, "__cpu_dispatch__", [])
        if has.get(name) and (name.startswith("AVX512") or name == "X86_V4")
    ]


def matched(ours: Tables, theirs: Tables, within: float = 1e-9) -> dict[str, Any]:
    """Two networks of the format held together by the places of their nodes.

    A node has a partner when a node of the other network lies within ``within`` mm of
    it in (x, y, depth); a piece when a piece of the other joins the partners of its
    two ends. Given: the numbers of nodes and of pieces without a partner in either
    network (``nodes_alone``, ``pieces_alone``), how far the loneliest node lies from
    any node of the other (``farthest``, mm), and the matched pieces as rows of the two
    segment tables (``ours``, ``theirs``).
    """
    (nodes, pieces), (other_nodes, other_pieces) = ours, theirs
    place = nodes[["x", "y", "depth"]].to_numpy()
    other_place = other_nodes[["x", "y", "depth"]].to_numpy()
    tree, other_tree = cKDTree(place), cKDTree(other_place)
    far, partner = other_tree.query(place, distance_upper_bound=within)
    partner = np.where(np.isfinite(far), partner, -1)
    back, _ = tree.query(other_place, distance_upper_bound=within)
    lone, other_lone = partner < 0, ~np.isfinite(back)
    farthest = 0.0
    if lone.any():
        farthest = max(farthest, float(other_tree.query(place[lone])[0].max()))
    if other_lone.any():
        farthest = max(farthest, float(tree.query(other_place[other_lone])[0].max()))
    count = len(other_place)
    a, b = (partner[pieces[end].to_numpy()] for end in ("a", "b"))
    other_a, other_b = (other_pieces[end].to_numpy() for end in ("a", "b"))
    pair = np.where((a >= 0) & (b >= 0), np.minimum(a, b) * count + np.maximum(a, b), -1)
    other_pair = np.minimum(other_a, other_b) * count + np.maximum(other_a, other_b)
    order = np.argsort(other_pair, kind="stable")
    at = np.minimum(np.searchsorted(other_pair[order], pair), len(order) - 1)
    found = (pair >= 0) & (other_pair[order][at] == pair)
    met = np.zeros(len(other_pair), dtype=bool)
    met[order[at[found]]] = True
    return {
        "nodes_alone": (int(lone.sum()), int(other_lone.sum())),
        "farthest": farthest,
        "pieces_alone": (int((~found).sum()), int((~met).sum())),
        "ours": np.flatnonzero(found),
        "theirs": order[at[found]],
    }


def apart(ours: Tables, theirs: Tables) -> dict[str, Any]:
    """What two networks of one field differ in, in round numbers: their nodes and
    pieces, those of either without a partner in the other, how far the loneliest node
    lies from any node of the other (mm), and how many pieces with a partner have
    another lumen than it, by more than 1e-12 mm."""
    pairs = matched(ours, theirs)
    lumen = np.abs(
        ours[1]["radius"].to_numpy()[pairs["ours"]]
        - theirs[1]["radius"].to_numpy()[pairs["theirs"]]
    )
    return {
        "nodes": (len(ours[0]), len(theirs[0])),
        "pieces": (len(ours[1]), len(theirs[1])),
        "nodes_without_a_partner": pairs["nodes_alone"],
        "pieces_without_a_partner": pairs["pieces_alone"],
        "farthest_mm": pairs["farthest"],
        "pieces_with_another_lumen": int((lumen > 1e-12).sum()),
    }


def in_words(found: dict[str, Any]) -> str:
    """What :func:`apart` found, as lines to print."""
    (nodes, other_nodes), (pieces, other_pieces) = found["nodes"], found["pieces"]
    lone, other_lone = found["nodes_without_a_partner"]
    alone, other_alone = found["pieces_without_a_partner"]
    return (
        f"   {nodes} nodes against {other_nodes} ({nodes - other_nodes:+d}), {pieces} "
        f"pieces against {other_pieces} ({pieces - other_pieces:+d})\n"
        f"   nodes without a partner within 1e-9 mm: {lone} and {other_lone} "
        f"({max(lone, other_lone) / max(nodes, 1):.2e} of the nodes); the farthest "
        f"{found['farthest_mm']:.4f} mm from any node of the other\n"
        f"   pieces without a partner: {alone} and {other_alone}; pieces with a partner "
        f"and another lumen: {found['pieces_with_another_lumen']}"
    )


def the_generator_here(seeds: Sequence[int]) -> None:
    """Run the generator as it is on eyes of the reference, where numpy computes as
    this process is told, and print what its networks differ in from those that it
    saved."""
    here = "as" if sources.in_reference_environment() else "otherwise than"
    print(f"numpy computes here {here} where the reference networks were made")
    for seed in seeds:
        nodes, segments = sources.substituted(seed)
        prefix = sources.network_prefix(seed)
        saved_nodes, saved_segments, _ = convert.delivered(prefix)
        print(f"eye {seed}, the generator against its saved network:")
        print(in_words(apart((nodes, segments), (saved_nodes, saved_segments))))
        for equality in compare.compare_prototype(nodes, segments, prefix).equalities:
            holds = "holds" if equality.holds else "does not hold"
            print(
                f"   {equality.name} {holds}: {' '.join(str(equality.found).split())[:300]}"
            )


def the_package_elsewhere(seed: int, centre: tuple[float, float], side: float) -> None:
    """Grow the eye of a seed and build one field of it here, and again in a process
    that leaves numpy's code beyond AVX2 unused, and print what the two differ in."""
    unused = numpy_features_beyond_avx2()
    if not unused:
        print("numpy has no code beyond AVX2 that this processor runs: nothing to measure")
        return
    state = plexus.run(seed)
    table = network.vessel_network(state, seed)
    here = capillaries.network(state, table, centre, side)
    with tempfile.TemporaryDirectory() as directory:
        prefix = Path(directory) / "elsewhere"
        given = [json.dumps(sys.path), seed, *centre, side, prefix]
        run = subprocess.run(
            [sys.executable, "-c", _ELSEWHERE, *(str(argument) for argument in given)],
            env={**os.environ, "NPY_DISABLE_CPU_FEATURES": " ".join(unused)},
            capture_output=True,
            text=True,
            check=False,
        )
        if run.returncode != 0:
            raise RuntimeError(f"The other process failed: {run.stderr[-2000:]}")
        rows = json.loads(run.stdout.strip().splitlines()[-1])["rows"]
        there = interchange.load(prefix)
    print(
        f"eye {seed}, a field of {side:g} mm at {centre}, here against a process without "
        f"{', '.join(unused)}:"
    )
    print(f"   the node table has {len(table)} rows here and {rows} there")
    print(in_words(apart(here[:2], there[:2])))


def main(arguments: Sequence[str] | None = None) -> None:
    """Measure what another numerical environment does to a network."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument(
        "--eye",
        type=int,
        help="a seed: the package alone, here against a process that leaves numpy's code "
        "beyond AVX2 unused; without it, the generator against its saved networks",
    )
    parser.add_argument(
        "--field",
        type=float,
        nargs=3,
        default=(*CENTRE, SIDE),
        metavar=("X", "Y", "SIDE"),
        help="with --eye: centre and side of the field in mm",
    )
    parser.add_argument(
        "--seeds",
        type=int,
        nargs="+",
        default=(6001, 6002, 6003),
        help="without --eye: the eyes of the reference that are run",
    )
    given = parser.parse_args(arguments)
    if given.eye is None:
        the_generator_here(given.seeds)
    else:
        x, y, side = given.field
        the_package_elsewhere(given.eye, (x, y), side)


if __name__ == "__main__":
    main()

"""Settings of the whole test session: no test opens a window or waits for one.

The default model comes with a viewer that opens a window where there is a display and
keeps it open at the end of a run until somebody closes it. Under SDL's dummy video
driver it draws to memory instead and never waits; matplotlib's Agg backend writes
figures to files. Both are set here, before any test module imports pygame or
matplotlib, and whatever the environment says: with a video driver that it names for a
desktop the viewers would open windows, where a test can only fail or wait.

The session also has one eye of the default model, which takes several seconds to grow,
for the tests that look at an eye at its full resolution, and the fields of the
capillary beds that the tests of a field share: four fields of one eye with its plan,
each built once, which takes about half a minute for all of them. A field fixture is
the build of its field with every stage; its ``result`` is the network: nodes, segments,
description and layer grid.

- **fovea**: 3 x 3 mm at the fovea, the field that the pattern of the beds was measured
  on;
- **small**: 1.5 x 1.5 mm at (0.6137, -0.4051), a centre on no lattice, inside the
  first;
- **disc edge**: 1.5 x 1.5 mm centred on the temporal edge of the nerve head;
- **temporal**: 1.5 x 1.5 mm at (-4.24, 4.24), far from fovea and nerve head.

The eye of these fields is the eye of the seed ``CAPILLARY_EYE_SEED`` with the defaults
of the engine. The seed is pinned for what its fovea field holds, which tests ask of
it: more than 1 mm of drawn artery of 20 um and more, twigs that end within 0.3 mm of
the declared outline of the avascular zone, and a terminal ring of more than 180 nodes,
so that the ring alone carries its role. The eye of the default model has a ring of
fewer nodes, and is the second eye of the tests that need one.

``field_in_a_process`` builds a field of an eye in a process of its own, for the tests
that ask what a fresh process makes of it, how long it takes, or what another setting
of the numerical library does to it.
"""

import importlib
import json
import os
import pickle
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pandas as pd
import pytest

import vivarium_eye_vessels
from vivarium_eye_vessels.retina import network, plexus, wiring

DRAW_TO_MEMORY = {"SDL_VIDEODRIVER": "dummy", "MPLBACKEND": "Agg"}
DEFAULT_EYE_SEED = 11
CAPILLARY_EYE_SEED = 12
# The fields of the capillary beds that are not centred on a landmark: centre and side
# in mm.
FOVEA_FIELD = ((0.0, 0.0), 3.0)
SMALL_FIELD = ((0.6137, -0.4051), 1.5)
TEMPORAL_FIELD = ((-4.24, 4.24), 1.5)
DISC_EDGE_SIDE = 1.5

os.environ.update(DRAW_TO_MEMORY)

Eye = tuple[dict[str, Any], pd.DataFrame]

# What a process of its own runs to build one field of a pickled eye and to save it as
# the four files of a network. It is given where the package and the tests lie, the file
# of the eye, the centre and the side of the field and the beginning of the names of the
# files, and prints what it took and where numpy computes as the reference of the
# capillary beds was made.
FIELD_IN_A_PROCESS = """
import json, pickle, resource, sys, time
sys.path[:0] = sys.argv[1:3]
from reference import sources
from vivarium_eye_vessels.retina import capillaries, interchange
with open(sys.argv[3], "rb") as file:
    state, table = pickle.load(file)
centre, side = (float(sys.argv[4]), float(sys.argv[5])), float(sys.argv[6])
start = time.perf_counter()
made = capillaries.network(state, table, centre, side)
seconds = time.perf_counter() - start
interchange.save(sys.argv[7], *made)
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
peak *= 1 if sys.platform == "darwin" else 1024
told = {"seconds": seconds, "peak_bytes": peak, "environment": sources.environment()}
print(json.dumps(told))
"""


def capillaries_module() -> ModuleType:
    """The module that builds a field of an eye. The places at which the beds of a
    field meet its trees are a module of their own; a test that needs a field is
    skipped where the package does not have it."""
    pytest.importorskip(
        "vivarium_eye_vessels.retina.places",
        reason="the places of a field (retina/places.py) are not in the package",
    )
    return importlib.import_module("vivarium_eye_vessels.retina.capillaries")


def field_in_a_process(
    eye: Path, centre: tuple[float, float], side: float, prefix: Path, **environment: str
) -> dict[str, Any]:
    """Build a field of a pickled eye in a fresh process, with the defaults of the beds,
    and save it under ``prefix`` as the four files of a network. ``environment`` is set
    for that process beside what this one has. Given: what the process reports of
    itself: ``seconds`` for the build, ``peak_bytes``, the most memory that it held
    (``resource.getrusage``), and ``environment``, the mark of how its numpy computes
    (``reference.sources.environment``)."""
    package = Path(os.path.abspath(vivarium_eye_vessels.__file__)).parents[1]
    tests = Path(os.path.abspath(__file__)).parent
    arguments = [package, tests, eye, centre[0], centre[1], side, prefix]
    run = subprocess.run(
        [
            sys.executable,
            "-c",
            FIELD_IN_A_PROCESS,
            *(str(argument) for argument in arguments),
        ],
        env={**os.environ, **environment},
        capture_output=True,
        text=True,
        timeout=900,
    )
    assert run.returncode == 0, (run.stdout + run.stderr)[-3000:]
    return dict(json.loads(run.stdout.strip().splitlines()[-1]))


def grown(seed: int) -> Eye:
    """The growth state of the eye of a seed with the defaults of the engine, and its
    node table: the eye that ``network.generate`` gives."""
    state = plexus.run(seed)
    return state, network.vessel_network(state, seed)


@pytest.fixture(scope="session")
def grown_default_eye() -> Eye:
    """One eye, grown with the defaults of the engine: its growth state and its node
    table."""
    return grown(DEFAULT_EYE_SEED)


@pytest.fixture(scope="session")
def default_eye(grown_default_eye: Eye) -> pd.DataFrame:
    """The vessel network of one eye, grown with the defaults of the engine."""
    return grown_default_eye[1]


@pytest.fixture(scope="session")
def capillary_eye() -> Eye:
    """The eye of the fields of the capillary beds: its growth state and its node
    table."""
    return grown(CAPILLARY_EYE_SEED)


@pytest.fixture(scope="session")
def capillary_eye_file(capillary_eye: Eye, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The eye of the fields of the capillary beds in a file, for a test that builds a
    field of it in a process of its own: growth state and node table, pickled."""
    path = tmp_path_factory.mktemp("capillary_eye") / "eye.pkl"
    with open(path, "wb") as file:
        pickle.dump(capillary_eye, file)
    return path


@pytest.fixture(scope="session")
def capillary_plan(capillary_eye: Eye) -> wiring.EyePlan:
    """The plan of the eye of the fields of the capillary beds, made once for all of
    them, with the parameters and the layer model that a field has by default."""
    return wiring.eye_plan(*capillary_eye)


@pytest.fixture(scope="session")
def fovea_field(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The field of 3 mm at the fovea, as its build with every stage."""
    centre, side = FOVEA_FIELD
    return capillaries_module()._built(*capillary_eye, centre, side, plan=capillary_plan)


@pytest.fixture(scope="session")
def small_field(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The field of 1.5 mm at a centre on no lattice, inside the field at the fovea,
    as its build with every stage."""
    centre, side = SMALL_FIELD
    return capillaries_module()._built(*capillary_eye, centre, side, plan=capillary_plan)


@pytest.fixture(scope="session")
def disc_edge_field(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The field of 1.5 mm centred on the temporal edge of the nerve head, one disc
    radius from the centre of the disc towards the fovea, as its build with every
    stage."""
    anatomy = capillary_eye[0]["anat"]
    centre = (
        float(anatomy["disc"][0]) - float(anatomy["disc_radius"]),
        float(anatomy["disc"][1]),
    )
    return capillaries_module()._built(
        *capillary_eye, centre, DISC_EDGE_SIDE, plan=capillary_plan
    )


@pytest.fixture(scope="session")
def temporal_field(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The field of 1.5 mm temporal and superior of the fovea, far from it and from
    the nerve head, as its build with every stage."""
    centre, side = TEMPORAL_FIELD
    return capillaries_module()._built(*capillary_eye, centre, side, plan=capillary_plan)


@pytest.fixture(scope="session")
def small_field_again(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The network of the small field, built a second time in this process, while numpy
    raises wherever it would warn or say nothing, as a simulation sets it for its whole
    process."""
    centre, side = SMALL_FIELD
    with np.errstate(all="raise"):
        return capillaries_module().network(*capillary_eye, centre, side, plan=capillary_plan)

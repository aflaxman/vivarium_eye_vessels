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

The four fields are built with the parameters of the beds in force. What a network draws
of the node table has two rules, and the parameter ``stems`` says which is in force:
every row as it is (0), or kept segments and stems (1). The plans and the fields of
the eye under either rule come from ``capillary_fields``, each made once however many
fixtures and tests ask for it: ``small_field_of_every_row`` and
``small_field_with_stems`` are the small field under the rule that their names say,
``fovea_field_with_stems`` the field at the fovea with stems, and
``small_field_under_the_other_rule`` and ``fovea_field_under_the_other_rule`` the two
under the rule that is not in force, so that a test can hold what must not hang on the
rule under both of them.

``field_in_a_process`` builds a field of an eye in a process of its own, for the tests
that ask what a fresh process makes of it, how long it takes and how much memory, or
what another setting of the numerical library does to it.

What several test files share lies beside them in modules that are no test files
(``octa_helpers``, ``octa_presets_noncommercial`` and the package ``reference``) and
are imported by their names. The directory of the tests is put on the path here for
that, so that the import does not depend on the import mode of pytest: in the mode
"importlib" pytest leaves the path as it is.
"""

import json
import os
import pickle
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

import vivarium_eye_vessels
from vivarium_eye_vessels.retina import bed_params, capillaries, network, plexus, wiring

DRAW_TO_MEMORY = {"SDL_VIDEODRIVER": "dummy", "MPLBACKEND": "Agg"}
DEFAULT_EYE_SEED = 11
TESTS = str(Path(__file__).resolve().parent)
CAPILLARY_EYE_SEED = 12
# The fields of the capillary beds that are not centred on a landmark: centre and side
# in mm.
FOVEA_FIELD = ((0.0, 0.0), 3.0)
SMALL_FIELD = ((0.6137, -0.4051), 1.5)
TEMPORAL_FIELD = ((-4.24, 4.24), 1.5)
DISC_EDGE_SIDE = 1.5
# The two rules for what a network draws of the node table, by the value of the
# parameter ``stems`` that asks for each.
EVERY_ROW, STEMS = 0, 1

os.environ.update(DRAW_TO_MEMORY)
if TESTS not in sys.path:
    sys.path.insert(0, TESTS)
# an assertion that fails in a helper is explained as one of a test file is
pytest.register_assert_rewrite("octa_helpers")

Eye = tuple[dict[str, Any], pd.DataFrame]

# How a process reads the most memory that it has held, in bytes, into ``peak``. Where
# the system keeps it, that is the high-water mark of the process itself (``VmHWM`` of
# ``/proc/self/status``). What ``resource.getrusage`` counts begins before the program
# of a process is loaded, so it is never less than the most that the process which
# started it has held: late in a test session, the memory of the session and not that
# of the field.
PEAK_OF_A_PROCESS = """
import resource, sys
peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
peak *= 1 if sys.platform == "darwin" else 1024
try:
    with open("/proc/self/status") as status:
        marks = [line for line in status if line.startswith("VmHWM:")]
    peak = 1024 * int(marks[0].split()[1])
except (OSError, IndexError, ValueError):
    pass
"""

# What a process of its own runs to build one field of a pickled eye and to save it as
# the four files of a network. It is given where the package and the tests lie, the file
# of the eye, the centre and the side of the field, the beginning of the names of the
# files, overrides of the parameters of the beds and whether the blood is solved ("1"),
# and prints what it took and where numpy computes as the reference of the capillary
# beds was made.
FIELD_IN_A_PROCESS = (
    """
import json, pickle, sys, time
sys.path[:0] = sys.argv[1:3]
from reference import sources
from vivarium_eye_vessels.retina import capillaries, interchange
with open(sys.argv[3], "rb") as file:
    state, table = pickle.load(file)
centre, side = (float(sys.argv[4]), float(sys.argv[5])), float(sys.argv[6])
start = time.perf_counter()
made = capillaries.network(
    state, table, centre, side, json.loads(sys.argv[8]), flow=sys.argv[9] == "1"
)
seconds = time.perf_counter() - start
interchange.save(sys.argv[7], *made)
"""
    + PEAK_OF_A_PROCESS
    + """
told = {"seconds": seconds, "peak_bytes": peak, "environment": sources.environment()}
print(json.dumps(told))
"""
)


def field_in_a_process(
    eye: Path,
    centre: tuple[float, float],
    side: float,
    prefix: Path,
    params: dict[str, Any] | None = None,
    flow: bool = False,
    **environment: str,
) -> dict[str, Any]:
    """Build a field of a pickled eye in a fresh process and save it under ``prefix``
    as the four files of a network. ``params`` are overrides of the parameters of the
    beds, the defaults without them; with ``flow`` the blood of the field is solved;
    ``environment`` is set for that process beside what this one has. Given: what the
    process reports of itself: ``seconds`` for the
    build, ``peak_bytes``, the most memory that it held itself (``PEAK_OF_A_PROCESS``),
    and ``environment``, the mark of how its numpy computes
    (``reference.sources.environment``)."""
    package = Path(os.path.abspath(vivarium_eye_vessels.__file__)).parents[1]
    tests = Path(os.path.abspath(__file__)).parent
    overrides = json.dumps(params or {})
    arguments = [package, tests, eye, centre[0], centre[1], side, prefix, overrides]
    arguments.append("1" if flow else "0")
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


class FieldsOfAnEye:
    """The plans and the fields of one eye for a test session: each is made when it is
    first asked for and kept, so that every fixture and every test that asks for the
    same one is given the same object.

    A plan is that of the eye with the defaults of the beds, but for the rule by which
    its drawn table is made, which the parameter ``stems`` names: ``EVERY_ROW`` or
    ``STEMS``, and without one the rule in force. A field is the build of a square
    field on such a plan, with every stage.
    """

    def __init__(self, eye: Eye) -> None:
        self.eye = eye
        self._plans: dict[int, wiring.EyePlan] = {}
        self._builds: dict[tuple[float, float, float, int], Any] = {}

    @staticmethod
    def in_force() -> int:
        """The rule for what a network draws that is in force: the default of the
        parameter ``stems``."""
        return int(bed_params.PARAMS["stems"])

    @classmethod
    def other(cls) -> int:
        """The rule for what a network draws that is not in force."""
        return EVERY_ROW if cls.in_force() == STEMS else STEMS

    def plan(self, stems: int | None = None) -> wiring.EyePlan:
        """The plan of the eye under a rule; under the rule in force without one."""
        rule = self.in_force() if stems is None else stems
        if rule not in self._plans:
            self._plans[rule] = wiring.eye_plan(*self.eye, {"stems": rule})
        return self._plans[rule]

    def field(
        self, centre: tuple[float, float], side: float, stems: int | None = None
    ) -> Any:
        """The build of the field of ``side`` mm at ``centre`` under a rule; under the
        rule in force without one."""
        rule = self.in_force() if stems is None else stems
        key = (float(centre[0]), float(centre[1]), float(side), rule)
        if key not in self._builds:
            self._builds[key] = capillaries._built(
                *self.eye, centre, side, plan=self.plan(rule)
            )
        return self._builds[key]


@pytest.fixture(scope="session")
def capillary_fields(capillary_eye: Eye) -> FieldsOfAnEye:
    """The plans and the fields of the eye of the capillary beds, under either rule
    for what a network draws of the node table, each made once."""
    return FieldsOfAnEye(capillary_eye)


@pytest.fixture(scope="session")
def capillary_plan(capillary_fields: FieldsOfAnEye) -> wiring.EyePlan:
    """The plan of the eye of the fields of the capillary beds, made once for all of
    them, with the parameters and the layer model that a field has by default."""
    return capillary_fields.plan()


@pytest.fixture(scope="session")
def fovea_field(capillary_fields: FieldsOfAnEye) -> Any:
    """The field of 3 mm at the fovea, as its build with every stage."""
    return capillary_fields.field(*FOVEA_FIELD)


@pytest.fixture(scope="session")
def small_field(capillary_fields: FieldsOfAnEye) -> Any:
    """The field of 1.5 mm at a centre on no lattice, inside the field at the fovea,
    as its build with every stage."""
    return capillary_fields.field(*SMALL_FIELD)


@pytest.fixture(scope="session")
def disc_edge_field(capillary_fields: FieldsOfAnEye) -> Any:
    """The field of 1.5 mm centred on the temporal edge of the nerve head, one disc
    radius from the centre of the disc towards the fovea, as its build with every
    stage."""
    anatomy = capillary_fields.eye[0]["anat"]
    centre = (
        float(anatomy["disc"][0]) - float(anatomy["disc_radius"]),
        float(anatomy["disc"][1]),
    )
    return capillary_fields.field(centre, DISC_EDGE_SIDE)


@pytest.fixture(scope="session")
def temporal_field(capillary_fields: FieldsOfAnEye) -> Any:
    """The field of 1.5 mm temporal and superior of the fovea, far from it and from
    the nerve head, as its build with every stage."""
    return capillary_fields.field(*TEMPORAL_FIELD)


@pytest.fixture(scope="session")
def small_field_of_every_row(capillary_fields: FieldsOfAnEye) -> Any:
    """The small field with every row of the node table drawn, whatever rule is in
    force, as its build with every stage."""
    return capillary_fields.field(*SMALL_FIELD, EVERY_ROW)


@pytest.fixture(scope="session")
def small_field_with_stems(capillary_fields: FieldsOfAnEye) -> Any:
    """The small field with kept segments and stems drawn, whatever rule is in force,
    as its build with every stage."""
    return capillary_fields.field(*SMALL_FIELD, STEMS)


@pytest.fixture(scope="session")
def fovea_field_with_stems(capillary_fields: FieldsOfAnEye) -> Any:
    """The field of 3 mm at the fovea with kept segments and stems drawn, whatever
    rule is in force, as its build with every stage."""
    return capillary_fields.field(*FOVEA_FIELD, STEMS)


@pytest.fixture(scope="session")
def small_field_under_the_other_rule(capillary_fields: FieldsOfAnEye) -> Any:
    """The small field under the rule for what a network draws that is not in force,
    as its build with every stage."""
    return capillary_fields.field(*SMALL_FIELD, capillary_fields.other())


@pytest.fixture(scope="session")
def fovea_field_under_the_other_rule(capillary_fields: FieldsOfAnEye) -> Any:
    """The field of 3 mm at the fovea under the rule for what a network draws that is
    not in force, as its build with every stage."""
    return capillary_fields.field(*FOVEA_FIELD, capillary_fields.other())


@pytest.fixture(scope="session")
def small_field_again(capillary_eye: Eye, capillary_plan: wiring.EyePlan) -> Any:
    """The network of the small field, built a second time in this process, while numpy
    raises wherever it would warn or say nothing, as a simulation sets it for its whole
    process."""
    centre, side = SMALL_FIELD
    with np.errstate(all="raise"):
        return capillaries.network(*capillary_eye, centre, side, plan=capillary_plan)

"""Settings of the whole test session: no test opens a window or waits for one.

The default model comes with a viewer that opens a window where there is a display and
keeps it open at the end of a run until somebody closes it. Under SDL's dummy video
driver it draws to memory instead and never waits; matplotlib's Agg backend writes
figures to files. Both are set here, before any test module imports pygame or
matplotlib, and whatever the environment says: with a video driver that it names for a
desktop the viewers would open windows, where a test can only fail or wait.

The session also has one eye of the default model, which takes several seconds to grow,
for the tests that look at an eye at its full resolution.

What several test files share lies beside them in modules that are no test files
(``octa_helpers``, ``octa_presets_noncommercial``) and are imported by their names. The
directory of the tests is put on the path here for that, so that the import does not
depend on the import mode of pytest: in the mode "importlib" pytest leaves the path as
it is.
"""

import os
import sys
from pathlib import Path

import pandas as pd
import pytest

from vivarium_eye_vessels.retina import network

DRAW_TO_MEMORY = {"SDL_VIDEODRIVER": "dummy", "MPLBACKEND": "Agg"}
DEFAULT_EYE_SEED = 11
TESTS = str(Path(__file__).resolve().parent)

os.environ.update(DRAW_TO_MEMORY)
if TESTS not in sys.path:
    sys.path.insert(0, TESTS)
# an assertion that fails in a helper is explained as one of a test file is
pytest.register_assert_rewrite("octa_helpers")


@pytest.fixture(scope="session")
def default_eye() -> pd.DataFrame:
    """The vessel network of one eye, grown with the defaults of the engine."""
    return network.generate(DEFAULT_EYE_SEED)

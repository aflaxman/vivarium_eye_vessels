"""Settings of the whole test session: no test opens a window or waits for one.

The default model comes with a viewer that opens a window where there is a display and
keeps it open at the end of a run until somebody closes it. Under SDL's dummy video
driver it draws to memory instead and never waits; matplotlib's Agg backend writes
figures to files. Both are set here, before any test module imports pygame or
matplotlib, and whatever the environment says: with a video driver that it names for a
desktop the viewers would open windows, where a test can only fail or wait.

The session also has one eye of the default model, which takes several seconds to grow,
for the tests that look at an eye at its full resolution.
"""

import os

import pandas as pd
import pytest

from vivarium_eye_vessels.retina import network

DRAW_TO_MEMORY = {"SDL_VIDEODRIVER": "dummy", "MPLBACKEND": "Agg"}
DEFAULT_EYE_SEED = 11

os.environ.update(DRAW_TO_MEMORY)


@pytest.fixture(scope="session")
def default_eye() -> pd.DataFrame:
    """The vessel network of one eye, grown with the defaults of the engine."""
    return network.generate(DEFAULT_EYE_SEED)

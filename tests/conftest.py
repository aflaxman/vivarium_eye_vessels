"""Settings of the whole test session: no test opens a window or waits for one.

The default model comes with a viewer that opens a window where there is a display and
keeps it open at the end of a run until somebody closes it. Under SDL's dummy video
driver it draws to memory instead and never waits; matplotlib's Agg backend writes
figures to files. Both are set here, before any test module imports pygame or
matplotlib, and whatever the environment says: with a video driver that it names for a
desktop the viewers would open windows, where a test can only fail or wait.
"""

import os

DRAW_TO_MEMORY = {"SDL_VIDEODRIVER": "dummy", "MPLBACKEND": "Agg"}

os.environ.update(DRAW_TO_MEMORY)

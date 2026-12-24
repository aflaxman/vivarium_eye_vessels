"""on_other_fields.py SEED,X,Y,SIDE ...: the tests of the small field with side trees that speak of the corners, of the places of a description, of the label of
the zone and of the blood, asked of other fields of other eyes, with the defaults of the tree."""
import pickle
import sys
import tempfile
import time
import traceback
from pathlib import Path

import numpy as np
import test_retina_capillaries_side_trees as tests
from build_a_field import made
from common import eye

AT_THE_FOVEA = (
    "test_the_vessels_of_a_field_have_corners_where_branches_leave_them",
    "test_the_places_of_a_description_lie_on_the_vessels_of_the_network",
    "test_the_corners_leave_the_avascular_zone_where_it_is",
    "test_the_label_of_the_zone_is_the_innermost_closed_way_of_the_vessels",
    "test_the_deep_bed_of_a_field_with_side_trees_drains_by_its_crowns",
    "test_nothing_of_a_field_with_side_trees_ends_blind_or_lies_on_no_way",
)
BLOOD = "test_a_field_with_side_trees_from_another_process_and_with_its_blood_is_the_field"


def asked(name, *given):
    """Whether a test passes on what it is given, and else the line at which it stops."""
    begin = time.time()
    with np.errstate(all="raise"):
        try:
            getattr(tests, name)(*given)
        except Exception as error:
            frame = [one for one in traceback.extract_tb(error.__traceback__) if one.name == name]
            line = frame[-1].line if frame else ""
            return f"FAILS at {line!r}: {type(error).__name__} {str(error).splitlines()[0][:160] if str(error) else ''} ({time.time() - begin:.0f} s)"
    return f"holds ({time.time() - begin:.0f} s)"


for text in sys.argv[1:]:
    seed, x, y, side = (float(part) for part in text.split(","))
    seed = int(seed)
    begin = time.time()
    build = made(seed, x, y, side)
    state, table = eye(seed)
    build.state, build.table = state, table
    print(f"eye {seed}, {side:g} mm at ({x:g}, {y:g}): built in {time.time() - begin:.0f} s, {len(build.result[1])} pieces, {len(build.feet)} feet", flush=True)
    for name in AT_THE_FOVEA:
        print(f"   {name}: {asked(name, build)}", flush=True)
    with tempfile.TemporaryDirectory(dir="/dev/shm/pull_g/tmp") as folder:
        path = Path(folder) / "eye.pkl"
        with open(path, "wb") as file:
            pickle.dump((state, table), file, protocol=5)
        tests.SMALL_FIELD = ((x, y), side)
        print(f"   {BLOOD}: {asked(BLOOD, build, (state, table), path, Path(folder))}", flush=True)

"""mutants_of_the_field.py: the rules of the corners that a whole field alone shows, each taken out of the module in this process: the small field of the tests
is built once with the sources as they are, then its last steps are made again without the rule, and the tests of the field are asked. run.sh wt. A word asks
for the rules alone whose name has it."""
import ast
import copy
import inspect
import pickle
import sys
import tempfile
import time
import traceback
from pathlib import Path

import numpy as np
import test_retina_capillaries_side_trees as tests
from build_a_field import made
from common import eye, plan_of

from vivarium_eye_vessels.retina import capillaries

CORNERS = "test_the_vessels_of_a_field_have_corners_where_branches_leave_them"
PLACES = "test_the_places_of_a_description_lie_on_the_vessels_of_the_network"
CROWNS = "test_the_deep_bed_of_a_field_with_side_trees_drains_by_its_crowns"
LABEL = "test_the_label_of_the_zone_is_the_innermost_closed_way_of_the_vessels"
UPRIGHT = "test_a_capillary_that_runs_straight_down_is_one_place_of_the_label"
ZONE = "test_the_corners_leave_the_avascular_zone_where_it_is"
FORMAT = "test_a_field_with_side_trees_is_a_network_of_the_format"
# name: the function that is changed, what stands there, what stands in its place, the tests that are asked
MUTANTS = {
    "the forks of the crowns are feet": ("_feet_of_the_box", "| _of_side_trees(build)", "| np.isin(graph.role, (2, 3))", (CORNERS, ZONE)),
    "branches of side trees draw nothing": ("_feet_of_the_box", " | _of_side_trees(build)", "", (CORNERS,)),
    "the feet lie where the waviness did not bring them": ("_courses", "_feet_of_the_box(build, node_x, node_y)", "_feet_of_the_box(build, graph.x, graph.y)", (CORNERS,)),
    "the drawn vessels alone get corners": ("_courses", "    x, y = _with_corners(build, wavy_x, wavy_y)\n", "    x, y = _with_corners(build, wavy_x, wavy_y)\n    x[len(node_x):], y[len(node_x):] = at_x, at_y\n", (CORNERS,)),
    "the crossings of a description stay": ("_description", "    crossings_x, crossings_y = _with_corners(\n        build, *(crossings[name].to_numpy(dtype=float) for name in (\"x\", \"y\"))\n    )\n", "    crossings_x, crossings_y = (crossings[name].to_numpy(dtype=float) for name in (\"x\", \"y\"))\n", (PLACES,)),
    "the ends of the pathways stay": ("_description", "    ends = np.column_stack(_with_corners(build, *of_plan[[\"x\", \"y\"]].to_numpy()[at].T))\n", "    ends = of_plan[[\"x\", \"y\"]].to_numpy()[at]\n", (PLACES,)),
    "the feet of the venules stay": ("_description", "    feet = np.column_stack(_with_corners(build, *_made(build.beds[_DEEP]).places.xy.T))\n", "    feet = _made(build.beds[_DEEP]).places.xy\n", (CROWNS, PLACES)),
    "a capillary that runs straight down is two places": ("_outline_of_the_zone", "long < 1.0 / _NM", "long < -1.0", (LABEL, UPRIGHT)),
    "the description does not count the feet": ("_side_trees_described", "\"feet\": len(_made(build.feet))", "\"feet\": 0", (FORMAT,)),
    "the description does not say how far a point moved": ("_side_trees_described", "_made(build.courses).cornered", "0.0", (FORMAT,)),
}
SMALL = Path("/dev/shm/pull_g/builds/small_now.pkl")
(centre, side), seed = tests.SMALL_FIELD, 12


def asked(name, build):
    """The line at which a test stops, or nothing where it holds."""
    with np.errstate(all="raise"):
        try:
            if name == UPRIGHT:
                for turn in range(0, 360, 40):
                    getattr(tests, name)(turn, build)
            elif name == FORMAT:
                with tempfile.TemporaryDirectory(dir="/dev/shm/pull_g/tmp") as folder:
                    getattr(tests, name)(build, Path(folder))
            else:
                getattr(tests, name)(build)
        except Exception as error:
            frame = [one for one in traceback.extract_tb(error.__traceback__) if one.name == name]
            return f"{name}: {type(error).__name__} at {frame[-1].line[:90] if frame else ''!r}"
    return ""


def finished(build):
    """The last steps of a field anew on a build whose vessels stand."""
    again = copy.copy(build)
    again.feet = again.courses = again.points = again.result = None
    with np.errstate(all="raise"):
        return capillaries._network(capillaries._courses(again))


state, table = eye(seed)
if SMALL.exists():
    with open(SMALL, "rb") as file:
        build = pickle.load(file)
    build.plan = build.given_plan = plan_of(*build.of)
else:
    build = made(seed, *centre, side)
build.state, build.table = state, table
source = inspect.getsource(capillaries)
functions = {node.name: ast.get_source_segment(source, node) for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
every = dict.fromkeys(name for of in MUTANTS.values() for name in of[3])
begin = time.time()
plain = finished(build)
print("as it is:", {name: asked(name, plain) or "holds" for name in every}, f"({time.time() - begin:.0f} s)", flush=True)
for name, (function, old, new, which) in MUTANTS.items():
    if sys.argv[1:] and not any(word in name for word in sys.argv[1:]):
        continue
    begin, text = time.time(), functions[function]
    if text.count(old) != 1:
        print("NOT TRIED", name, text.count(old), flush=True)
        continue
    was = getattr(capillaries, function)
    try:
        exec(compile("from __future__ import annotations\n" + text.replace(old, new), "mutant", "exec"), capillaries.__dict__)
        other = finished(build)
        said = [found for found in (asked(one, other) for one in which) if found]
    finally:
        setattr(capillaries, function, was)
    print(f"{'held' if said else 'NOT HELD'}: {name}: {said} ({time.time() - begin:.0f} s)", flush=True)

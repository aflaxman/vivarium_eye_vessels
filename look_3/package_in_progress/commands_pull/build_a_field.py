"""build_a_field.py EYE X Y SIDE [NAME=VALUE ...] [--as NAME]: one field with side trees on the layers of side trees, its build with every stage kept in
/dev/shm/pull_g/builds/NAME.pkl (without the growth state, the node table and the plan, which common.plan gives again)."""
import pickle
import sys
import time
from pathlib import Path

import numpy as np
from common import eye, plan_of

from vivarium_eye_vessels.retina import bed_params, capillaries

BUILDS = Path("/dev/shm/pull_g/builds")


def number(name, said):
    """A value of the kind of the default."""
    old = bed_params.PARAMS[name]
    parts = [float(part) for part in said.split(",")]
    parts = [int(part) if isinstance(one, int) else part for one, part in zip(old if isinstance(old, tuple) else (old,), parts)]
    return tuple(parts) if isinstance(old, tuple) else parts[0]


def made(seed, x, y, side, **given):
    """The build of a field, every stage made."""
    state, table = eye(seed)
    params = {"side_trees": 1, **given}
    plan = plan_of(seed, {k: v for k, v in params.items()})
    np.seterr(all="raise")
    build = capillaries._built(state, table, (x, y), side, params, plan=plan)
    np.seterr(all="warn")
    return build


if __name__ == "__main__":
    words = [word for word in sys.argv[1:] if not word.startswith("--")]
    seed, (x, y, side) = int(words[0]), map(float, words[1:4])
    given = {name: number(name, said) for name, said in (word.split("=", 1) for word in words[4:] if "=" in word)}
    name = sys.argv[sys.argv.index("--as") + 1] if "--as" in sys.argv else f"{seed}_{x:g}_{y:g}_{side:g}"
    begin = time.time()
    build = made(seed, x, y, side, **given)
    nodes, segments, meta, _ = build.result
    print(f"{name}: {len(nodes)} nodes, {len(segments)} pieces, {time.time() - begin:.0f} s", flush=True)
    BUILDS.mkdir(parents=True, exist_ok=True)
    if "--with-its-fields" not in sys.argv:
        build.fields = None
    build.state = build.table = build.plan = build.given_plan = build.generator = build.nerve_fibre = None
    build.of = (seed, {"side_trees": 1, **given})
    with open(BUILDS / f"{name}.pkl", "wb") as file:
        pickle.dump(build, file, protocol=5)

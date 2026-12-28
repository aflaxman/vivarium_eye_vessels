"""What the scripts of this folder share: the copy of the sources, the eyes, their plans and one
field built with what its deep bed was made of caught on the way.

The package is read from src_as_read, a copy of wt/src that sha_at_start.txt holds to it."""
import os
import pickle
import resource
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/src_as_read")
import numpy as np  # noqa: E402

from vivarium_eye_vessels.retina import capillaries, lines, network, plexus, wiring  # noqa: E402

assert capillaries.__file__.startswith(HERE), capillaries.__file__
OUT = HERE + "/out"
PARAMS = {1.5: {"side_trees": 1}, 2.0: {"side_trees": 1, "halo": 2.0}}


def _kept(path, make):
    """What a pickle holds, made and written where there is none."""
    if not os.path.exists(path):
        made = make()
        with open(path + ".part", "wb") as file:
            pickle.dump(made, file, protocol=5)
        os.replace(path + ".part", path)
        return made
    with open(path, "rb") as file:
        return pickle.load(file)


def eye(seed):
    """The growth state of an eye and its node table."""

    def make():
        state = plexus.run(seed)
        return state, network.vessel_network(state, seed)

    return _kept(f"{HERE}/eye_{seed}.pkl", make)


def plan(seed, halo):
    """The plan of an eye with the parameters of a halo."""

    def make():
        state, table = eye(seed)
        return wiring.eye_plan(state, table, PARAMS[halo])

    return _kept(f"{HERE}/plan_{seed}_{halo:g}.pkl", make)


def columns(bed):
    """The arrays of a bed that a comparison reads."""
    names = ("x", "y", "depth", "a", "b", "radius", "kind", "role", "name", "strand")
    names += ("place_node", "of_place")
    return {name: np.array(getattr(bed, name)) for name in names} | {"counts": dict(bed.counts)}


def of_banks(banks):
    if banks is None:
        return None
    names = ("x", "y", "radius", "vtype", "parent", "tip")
    return {name: np.array(getattr(banks, name)) for name in names}


class Caught(dict):
    """What a build handed on: the beds as they were laid (raw, by their label), and the deep
    bed before and after what drains through it widened it."""

    def __enter__(self):
        self["raw"], self["banks"], self["beyond"], self["laid_in"] = {}, {}, {}, None
        self.lay, self.widen = lines.lay, capillaries._wider_towards_the_feet

        def lay(key, bed, box, length, depth, stands, banks, *more, **given):
            made = self.lay(key, bed, box, length, depth, stands, banks, *more, **given)
            self["raw"][bed] = columns(made)
            self["laid_in"] = tuple(float(v) for v in box)
            if bed == 3:
                self["banks"], self["beyond"] = of_banks(banks), of_banks(given.get("beyond"))
            return made

        def widen(build, bed, drains_at):
            made = self.widen(build, bed, drains_at)
            feet = bed.place_node[drains_at]
            self["drains"] = dict(
                x=np.array(bed.x),
                y=np.array(bed.y),
                a=np.array(bed.a),
                b=np.array(bed.b),
                before=np.array(bed.radius),
                after=np.array(made.radius),
                feet=feet[feet >= 0],
                lumen=float(build.lumen),
            )
            self["box"], self["saved"] = tuple(build.box), tuple(build.saved)
            return made

        lines.lay, capillaries._wider_towards_the_feet = lay, widen
        return self

    def __exit__(self, *_):
        lines.lay, capillaries._wider_towards_the_feet = self.lay, self.widen


def name_of(seed, centre, side, halo):
    return f"{seed}_{centre[0]:g}_{centre[1]:g}_{side:g}_h{halo:g}"


def build(seed, centre, side, halo, of_eye, of_plan):
    """One field, written with what was caught."""
    start = time.time()
    caught = Caught()
    with caught:
        net = capillaries.network(*of_eye, centre, side, plan=of_plan)
    done = dict(caught)
    done["net"] = net
    done["seconds"] = time.time() - start
    done["peak_gb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
    done["given"] = (seed, centre, side, halo)
    path = f"{OUT}/{name_of(seed, centre, side, halo)}.pkl"
    with open(path + ".part", "wb") as file:
        pickle.dump(done, file, protocol=5)
    os.replace(path + ".part", path)
    return done

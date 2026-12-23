"""A field of an eye built with the port of the package, and its time.

    python build_field.py EYE OUT_PREFIX [OVERRIDES.json] [SIDE] [whole]

OVERRIDES holds the sections "capillaries" and "layers"; "whole" grows the fine trees over the
whole fine mesh as the package does, without it over the built box and 0.6 mm more alone.
"""
from __future__ import annotations

import json
import pickle
import sys
import time
from pathlib import Path

N = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
sys.path.insert(0, str(N / "wt" / "port" / "src"))

EYES = {"6001": N / "capillary_look" / "slice_b_kit" / "reference" / "eye_6001.pkl"}


def state_of(eye: str) -> dict:
    path = EYES.get(eye, N / "capillary_look" / "look3_my" / "eyes" / f"eye_{eye}.pkl")
    with open(path, "rb") as file:
        held = pickle.load(file)
    if isinstance(held, dict) and "pts" in held:
        return held
    if isinstance(held, dict) and "state" in held:
        return held["state"]
    if isinstance(held, (tuple, list)):
        return next(one for one in held if isinstance(one, dict) and "pts" in one)
    raise SystemExit(f"no growth state in {path}: {type(held)}")


def build(eye: str, params: dict, layer_params: dict | None, side: float = 3.0, whole: bool = False):
    from vivarium_eye_vessels.retina import capillaries, network, wiring

    state = state_of(eye)
    clock = [time.time()]
    nodes = network.vessel_network(state, int(state["seed"]))
    layers = capillaries.eye_layers(state, layer_params)
    clock.append(time.time())
    if not whole:
        grown = capillaries._box_of_the_trees

        def near(build):
            x0, x1, y0, y1 = grown(build)
            u0, u1, v0, v1 = build.box
            return (max(x0, u0 - 0.6), min(x1, u1 + 0.6), max(y0, v0 - 0.6), min(y1, v1 + 0.6))

        capillaries._box_of_the_trees = near
    plan = wiring.eye_plan(state, nodes, capillaries.parameters(params), layers)
    clock.append(time.time())
    made = capillaries.network(state, nodes, (0.0, 0.0), side, params, plan=plan)
    clock.append(time.time())
    return made, [round(b - a, 1) for a, b in zip(clock, clock[1:])]


if __name__ == "__main__":
    eye, out = sys.argv[1:3]
    given = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 and sys.argv[3] != "-" else {}
    side = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
    made, seconds = build(eye, given.get("capillaries", {}), given.get("layers"), side, "whole" in sys.argv)
    from vivarium_eye_vessels.retina import interchange

    interchange.save(out, *made)
    meta = made[2]
    print("seconds: node table, plan, field", seconds)
    print(json.dumps(meta.get("fine_trees", {}), indent=None)[:1500])
    print(made[1].groupby("role").size().to_dict())

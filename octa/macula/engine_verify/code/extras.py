"""Four small checks in one process (patched copy).  -> work/extras.json, printed.

1. pins: the two eyes that the tests of the development branch pin (THE_EYE_OF_THE_SEED,
   THE_DEFAULT_EYE_OF_THE_SEED), from what was kept: unchanged = the pinned numbers; best variant = the
   study's numbers for it.
2. dormant: on the coarse pinned eye, every new parameter set ALONE to another value while the three switches
   stay off (refine_rounds 0, fine_during 0, template_thin 1): is the eye still the unchanged eye? And the
   three switches alone: do they act?
3. the same eye through Vivarium and through network.generate with the stage ON: the node tables of my best
   report (grown by the report through Vivarium) against network.generate(seed, best), seeds 101 to 104.
4. seconds of growth with and without the stage, from the kept records of the fourteen default eyes.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from common import COARSE, WORK, best_variant, digest
from vivarium_eye_vessels.retina import geometry, network, plexus

out: dict = {}

# 1. pins
pins = {}
for eye in ("11c", "11"):
    for mode in ("base", "best"):
        inv = json.loads((WORK / "invariants" / f"{eye}.json").read_text())[mode]
        trees = dict(np.load(WORK / "eyes" / f"{eye}__{mode}.npz"))
        pins[f"{eye}/{mode}"] = dict(
            steps=inv["meta"]["steps"],
            sites=inv["meta"]["sites"],
            branch_points=inv["table"]["branch_points"],
            terminals=inv["table"]["terminals"],
            nodes=inv["table"]["rows"],
            vessel_length_mm=round(inv["table"]["length_mm"], 6),
            sum_of_parents=[int(trees["par_a"].sum()), int(trees["par_v"].sum())],
            arterial_flow_at_the_root=float(trees["flow_a"][int(trees["root_a"])]),
        )
        print(eye, mode, pins[f"{eye}/{mode}"], flush=True)
out["pins"] = pins

# 2. dormant parameters
base = plexus.run(11, COARSE)
reference = digest({k: vars(t) for k, t in base["trees"].items()}) | digest(geometry.vessel_nodes(base), "/nodes")
trials = {
    "fine_gain 1.5": {"fine_gain": 1.5},
    "fine_q 0.1": {"fine_q": 0.1},
    "fine_power 4": {"fine_power": 4.0},
    "fine_reach (1.0, 3.0)": {"fine_reach": (1.0, 3.0)},
    "refine_below 0.3": {"refine_below": 0.3},
    "refine_template -1": {"refine_template": -1.0},
    "refine_carry ()": {"refine_carry": ()},
    "refine_touch 0": {"refine_touch": 0.0},
    "refine_hold 1": {"refine_hold": 1},
    "template_q 0.25": {"template_q": 0.25},
    "all of the best variant but refine_rounds": {k: v for k, v in best_variant().items() if k != "refine_rounds"},
    "fine_during 1 (fine_gain 0)": {"fine_during": 1},
    "SWITCH refine_rounds 40 alone": {"refine_rounds": 40},
    "SWITCH template_thin 0 alone": {"template_thin": 0.0},
    "SWITCH fine_during 1 with fine_gain 1.5": {"fine_during": 1, "fine_gain": 1.5},
    "fine_gain -1.5 with refine_rounds 40 against refine_rounds 40 alone": None,
}
dormant = {}
for name, override in trials.items():
    if override is None:
        a = plexus.run(11, {**COARSE, "refine_rounds": 40})
        b = plexus.run(11, {**COARSE, "refine_rounds": 40, "fine_gain": -1.5})
        same = digest({k: vars(t) for k, t in a["trees"].items()}) == digest({k: vars(t) for k, t in b["trees"].items()})
        dormant[name] = bool(same)
    else:
        state = plexus.run(11, {**COARSE, **override})
        mine = digest({k: vars(t) for k, t in state["trees"].items()}) | digest(geometry.vessel_nodes(state), "/nodes")
        dormant[name] = bool(mine == reference)
    print("same eye as unchanged:" if override is not None else "same eye:", name, dormant[name], flush=True)
out["dormant"] = dormant

# 3. Vivarium and generate, stage on
same = {}
params = best_variant()
for seed in (101, 102, 103, 104):
    through_vivarium = network.load_network(WORK / "reports" / "best" / "networks" / f"seed{seed}.parquet")
    direct = network.generate(seed, params)
    columns = ["x", "y", "z", "parent", "radius", "vtype", "layer", "link", "flow", "site"]
    equal = len(through_vivarium) == len(direct) and all(
        np.array_equal(through_vivarium[c].to_numpy(), direct[c].to_numpy(), equal_nan=True) for c in columns
    )
    in_force = (through_vivarium.attrs.get("metadata") or {}).get("plexus_parameters") or {}
    same[str(seed)] = dict(
        rows=int(len(direct)),
        equal_in_every_column=bool(equal),
        refine_rounds_recorded=in_force.get("refine_rounds"),
        refine_hold_recorded=in_force.get("refine_hold"),
        parameters_recorded=len(in_force),
    )
    print("Vivarium against generate, best variant, seed", seed, same[str(seed)], flush=True)
out["vivarium_and_generate"] = same

# 4. seconds
eyes = ["6001", "6002", "6003", "6004", "6005", "6006", "6007", "6008", "7009", "7008", "103", "2001", "11", "0"]
sec = {m: [json.loads((WORK / "digests" / f"{e}__{m}.json").read_text())["meta"]["seconds_growth"] for e in eyes] for m in ("pin_base", "base", "best")}
out["seconds_growth"] = {m: dict(mean=float(np.mean(v)), min=float(np.min(v)), max=float(np.max(v))) for m, v in sec.items()}
out["seconds_growth"]["stage_adds_mean"] = float(np.mean(np.array(sec["best"]) - np.array(sec["base"])))
out["seconds_growth"]["stage_adds_share"] = float(np.mean(np.array(sec["best"]) / np.array(sec["base"]) - 1.0))
print(out["seconds_growth"])
(WORK / "extras.json").write_text(json.dumps(out, indent=1))

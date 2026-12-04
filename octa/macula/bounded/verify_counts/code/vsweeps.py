"""Does the bound hold after EVERY sweep of the stage, not only at its end?

    vsweeps.py SEED VARIANT   -> one line of work/sweeps.jsonl

The colleague's copy of the engine is run as it is; two of its functions are wrapped from outside (nothing in
the source is changed): `_territories`, to keep the held channels, the labels and the flows as they are when
the stage begins, and `_take_back`, which the stage calls at the end of every guarded sweep. After each call:
no channel that is not held carries refine_below; no held channel has another parent; without a slack every
site of the eye has the label it had and every held flow is what it was (relative 1e-12); with a slack every
held flow lies within its limits. The eye must still be the eye of vgrow.py (digest of the trees)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "eng" / "bounded" / "src"))
sys.path.insert(1, str(HERE / "code"))
import numpy as np  # noqa: E402

from vivarium_eye_vessels.retina import ARTERY, VEIN, plexus  # noqa: E402
from vgrow import VARIANTS  # noqa: E402

seed, variant = int(sys.argv[1]), sys.argv[2]
params = dict(VARIANTS[variant])
slack = float(params.get("refine_slack", 0.0))
below = float(params.get("refine_below", plexus.PARAMS["refine_below"]))
init: dict[int, dict] = {}
stats = dict(sweeps=0, cap_broken=0, held_moved=0, label_changed=0, flow_off_1e12=0, below_low=0, above_high=0,
             largest_change=0.0, moves_taken_back=0, sweeps_with_a_take_back=0)
orig_territories, orig_take_back = plexus._territories, plexus._take_back


def territories(tree, held):
    out = orig_territories(tree, held)
    if id(tree) not in init:
        init[id(tree)] = dict(label=out.copy(), flow=tree.flow.copy(), held=held.copy(), par=tree.par.copy())
    return out


def take_back(tree, mesh, pen, p, stage, before, held, cap, limits):
    count = orig_take_back(tree, mesh, pen, p, stage, before, held, cap, limits)
    rec = init[id(tree)]
    assert np.array_equal(held, rec["held"])
    stats["sweeps"] += 1
    stats["moves_taken_back"] += int(count)
    stats["sweeps_with_a_take_back"] += int(count > 0)
    grown = tree.attached & ~held & (tree.par >= 0) & (tree.flow >= p["refine_below"])
    stats["cap_broken"] += int(grown.sum()) if cap else 0
    stats["held_moved"] += int((tree.par[held] != rec["par"][held]).sum())
    ratio = tree.flow[held] / rec["flow"][held]
    stats["largest_change"] = max(stats["largest_change"], float(np.abs(ratio - 1.0).max()))
    if limits is None:
        stats["label_changed"] += int((orig_territories(tree, held) != rec["label"]).sum())
        stats["flow_off_1e12"] += int((np.abs(ratio - 1.0) > 1e-12).sum())
    else:
        low = np.maximum((1.0 - slack) * rec["flow"][held], below) * (1.0 - 1e-9)
        high = (1.0 + slack) * rec["flow"][held] * (1.0 + 1e-9)
        stats["below_low"] += int((tree.flow[held] < low).sum())
        stats["above_high"] += int((tree.flow[held] > high).sum())
    return count


plexus._territories, plexus._take_back = territories, take_back
state = plexus.run(seed, params)
trees = state["trees"]
digest = hashlib.sha256()
for kind in (ARTERY, VEIN):
    digest.update(trees[kind].par.tobytes())
    digest.update(trees[kind].flow.tobytes())
kept = HERE / "work" / "eyes" / f"bounded_{seed}_{variant}.npz"
same = None
if kept.exists():
    z = np.load(kept)
    same = bool(all(np.array_equal(z[f"{n}_{a}"], getattr(trees[k], a)) for k, n in ((ARTERY, "a"), (VEIN, "v")) for a in ("par", "flow")))
out = dict(seed=seed, variant=variant, params=params, trees_equal_to_the_run_of_vgrow=same, trees_sha=digest.hexdigest()[:16], **stats)
with open(HERE / "work" / "sweeps.jsonl", "a") as handle:
    handle.write(json.dumps(out) + "\n")
print(json.dumps(out))

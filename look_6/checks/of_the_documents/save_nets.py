"""save_nets.py IN OUT EYE[,EYE]: the networks IN/net_EYE.pkl as the four files OUT/EYE_fovea_* of the exchange format.
save_nets.py disc OUT EYE: the field of 3 mm about the nerve head of an eye, grown on the tree of PYTHONPATH, as OUT/EYE_disc_*."""
import os, pickle, sys, time
from pathlib import Path
import numpy as np
from vivarium_eye_vessels.retina import capillaries, interchange, network
np.seterr(all="raise")
out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
if sys.argv[1] == "disc":
    seed = int(sys.argv[3]); t = time.time()
    state = pickle.loads(Path(f"/dev/shm/d/states/eye_{seed}.pkl").read_bytes())
    at = tuple(float(v) for v in state["anat"]["disc"])
    made = capillaries.network(state, network.vessel_network(state, seed), at, 3.0, {"side_trees": 1})
    interchange.save(out / f"{seed}_disc", *made); print("disc", seed, at, len(made[1]), round(time.time() - t), "s")
else:
    for seed in sys.argv[3].split(","):
        if (out / f"{seed}_fovea.json").exists(): continue
        interchange.save(out / f"{seed}_fovea", *pickle.loads((Path(sys.argv[1]) / f"net_{seed}.pkl").read_bytes())); print("saved", seed, flush=True)

"""Seeding statements of section 6.2, checked on seed 2001 (and the keys of all cached eyes)."""
import json, glob, pickle, resource, sys, time
import numpy as np
from vivarium_eye_vessels.retina import plexus, geometry, network, ARTERY, VEIN
import chk_lib as L

out = {}
rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
out["rss_after_imports_mb"] = rss0

# one extra draw before the first step
a = plexus.init_state(2001)
b = plexus.init_state(2001)
out["init_state_twice_same_sites"] = bool(np.array_equal(a["pts"], b["pts"]))
out["rng_type"] = type(a["rng"]).__name__ + " / " + type(a["rng"].bit_generator).__name__
b["rng"].random()
for _ in range(40):
    plexus.step(a)
    plexus.step(b)
differ = {v: int((a["trees"][v].par != b["trees"][v].par).sum()) for v in (ARTERY, VEIN)}
out["channels_that_differ_after_40_steps"] = differ
out["channels_that_differ_after_40_steps_total"] = sum(differ.values())
attached = {v: int(a["trees"][v].attached.sum()) for v in (ARTERY, VEIN)}
out["attached_after_40_steps"] = attached

# the generator is consumed by a step: eight draws of n numbers
c = plexus.init_state(2001)
n = len(c["pts"])
before = c["rng"].bit_generator.state["state"]["state"]
plexus.step(c)
ref = np.random.default_rng()
ref.bit_generator.state = {**c["rng"].bit_generator.state, "state": {**c["rng"].bit_generator.state["state"], "state": before}}
ref.random(8 * n)
out["one_step_draws_exactly_8n_numbers"] = bool(ref.bit_generator.state["state"]["state"] == c["rng"].bit_generator.state["state"]["state"])

# keys of the geometry
keys = {}
for path in sorted(glob.glob(str(L.CACHE / "eye_*.pkl"))):
    seed = int(path.split("_")[-1].split(".")[0])
    with open(path, "rb") as f:
        state, nodes = pickle.load(f)
    keys[seed] = geometry._eye_key(state)
out["eye_keys"] = keys
out["eye_keys_distinct"] = len(set(keys.values())) == len(keys)
out["eye_key_step0_equals_finished_2001"] = bool(geometry._eye_key(plexus.init_state(2001)) == keys.get(2001))

# what a saved table carries
state, nodes = L.grow(2001)
meta = nodes.attrs["metadata"]
out["table_metadata_keys"] = sorted(meta)
out["table_anat_keys"] = sorted(nodes.attrs["anat"])
out["table_seed"] = meta["seed"]
out["vessel_network_without_seed_gives"] = network.vessel_network(state).attrs["metadata"]["seed"]
out["direction_parameters_in_metadata"] = all(k in meta["plexus_parameters"] for k in ("fibre_gain", "fibre_sector", "collar_gain", "collar_reach", "foveal_gain", "foveal_reach"))
out["faz_axis_or_lobes_in_table"] = any(k in nodes.attrs["anat"]["eye"] for k in ("faz_axis", "axis", "lobes", "faz_lobes"))
out["anat_eye_keys"] = sorted(nodes.attrs["anat"]["eye"])

# negative entries, long seeds
try:
    np.random.default_rng([1, 2, -1, 0])
    out["negative_entry"] = "accepted"
except Exception as e:
    out["negative_entry"] = f"{type(e).__name__}: {e}"
out["thirty_digit_seed_in_a_list"] = float(np.random.default_rng([10**29 + 7, 3]).random())
print(json.dumps(out, indent=1, default=str))

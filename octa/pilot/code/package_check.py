"""Experiment: does it matter which version of the package a stage ran with?

    py.sh package_check.py eye SEED                 grow the eye again with the package on the import path and
                                                   compare it with the stored one (work/eyes)
    py.sh package_check.py network NETWORK SEED     build the network again and compare the bytes of its tables
                                                   with the stored ones (work/networks)

The working tree of the repository moved from commit c632059 to 3c41a5f at 01:37 while the pilot ran
(the avascular zone's outline became a public function and the private one changed its argument).
py.sh runs the snapshot of c632059; to run the working tree instead, call the interpreter with
PYTHONPATH=/home/user/vivarium_eye_vessels/src:<code>/proto/kit:<code>. Nothing is written to work/.
"""

from __future__ import annotations

import hashlib
import importlib.util
import pickle
import sys
import tempfile
from pathlib import Path

import numpy as np

import common as c


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def main() -> None:
    import vivarium_eye_vessels

    c.say("package:", Path(vivarium_eye_vessels.__file__).parent)
    if sys.argv[1] == "eye":
        from vivarium_eye_vessels.retina import network, plexus

        seed = int(sys.argv[2])
        with open(c.EYES / f"eye{seed}.pkl", "rb") as handle:
            stored_state, stored_nodes = pickle.load(handle)
        state = plexus.run(seed)
        nodes = network.vessel_network(state, seed)
        same_table = bool(nodes.equals(stored_nodes)) and list(nodes.columns) == list(stored_nodes.columns)
        same_sites = bool(np.array_equal(state["pts"], stored_state["pts"]))
        same_trees = all(np.array_equal(getattr(state["trees"][vt], name), getattr(stored_state["trees"][vt], name)) for vt in (1, 2) for name in ("par", "flow", "attached"))
        anat_keys = (sorted(set(state["anat"]) - set(stored_state["anat"])), sorted(set(stored_state["anat"]) - set(state["anat"])))
        c.say(f"eye {seed}: node table identical {same_table} ({len(nodes)} rows); tissue sites identical {same_sites}; trees identical {same_trees};",
              f"entries of the anatomy only here {anat_keys[0]}, only in the stored eye {anat_keys[1]}")
    else:
        network_name, seed = sys.argv[2], int(sys.argv[3])
        spec = importlib.util.spec_from_file_location("build_networks", Path(__file__).with_name("02_build_networks.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory(dir=c.WORK) as folder:
            prefix = Path(folder) / f"e{seed}"
            {"mesh": lambda: module.build_mesh(seed, prefix, pruned=False), "meshnotwigs": lambda: module.build_mesh(seed, prefix, pruned=True),
             "units": lambda: module.build_units(seed, prefix), "growth": lambda: module.build_growth(seed, prefix)}[network_name]()
            stored = c.network_prefix(network_name, seed)
            for suffix in ("_nodes.parquet", "_segments.parquet"):
                a, b = digest(Path(f"{prefix}{suffix}")), digest(Path(f"{stored}{suffix}"))
                c.say(f"{network_name} {seed} {suffix}: built now {a}, stored {b}, identical bytes {a == b}")
            with np.load(f"{prefix}_bounds.npz") as now, np.load(f"{stored}_bounds.npz") as then:  # a zip file carries the time it was written
                same = sorted(now.files) == sorted(then.files) and all(np.array_equal(now[k], then[k]) for k in now.files)
            c.say(f"{network_name} {seed} _bounds.npz: identical arrays {same}")


if __name__ == "__main__":
    main()

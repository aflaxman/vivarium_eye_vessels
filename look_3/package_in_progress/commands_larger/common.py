"""What the scripts of this folder share: the eyes that may be grown, grown once and kept in /dev/shm/larger_f/keep."""
import os
import pickle
from pathlib import Path

KEEP = Path("/dev/shm/larger_f/keep")
EYES = (6001, 11, 12, *range(2001, 2009))


def eye(seed):
    """The growth state and the node table of an eye."""
    from vivarium_eye_vessels.retina import network, plexus

    if seed not in EYES:
        raise SystemExit(f"seed {seed} is not to be grown")
    path = KEEP / f"eye_{seed}.pkl"
    if not path.exists():
        KEEP.mkdir(parents=True, exist_ok=True)
        state = plexus.run(seed)
        table = network.vessel_network(state, seed)
        part = path.with_suffix(".part")
        with open(part, "wb") as file:
            pickle.dump((state, table, dict(table.attrs)), file, protocol=5)
        os.replace(part, path)
    with open(path, "rb") as file:
        state, table, attrs = pickle.load(file)
    table.attrs.update(attrs)
    return state, table

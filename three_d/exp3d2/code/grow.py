"""Grows the eyes of experiment 3D-2 with the frozen copy of the package.

grow.py EYES          the networks of these eyes -> eyes/nets/pk_EYE.pkl
grow.py test COUNT    the eyes of the test: the numbers 444001 to 444999 in the order of the SHA-256 of
                      "digest/number", with the digest of the protocol in protocol/fixed.json; the first
                      COUNT that the package grows and whose vessels stay in the volume. Those that were
                      passed over are written down with the reason -> data/test_eyes.json"""

from __future__ import annotations

import hashlib
import json
import os
import pickle
import sys
from multiprocessing import Pool

import numpy as np

import data

FROM, TO = 444001, 444999


def grow(eye: int) -> str:
    """One eye: 3 mm at the fovea, its middle up to 0.3 mm beside it, all beds, with side trees. The
    answer is "" or why there is no such eye."""
    from vivarium_eye_vessels.retina import capillaries, network, plexus

    file = data.NETS / f"pk_{eye}.pkl"
    if file.exists():
        return ""
    try:
        state = plexus.run(eye)
        nodes = network.vessel_network(state, eye)
        x, y = np.clip(0.12 * np.random.default_rng([13, eye]).normal(size=2), -0.3, 0.3)
        net = capillaries.network(state, nodes, (float(x), float(y)), 3.0, {"side_trees": 1})
    except ValueError as error:
        return f"refused by the package: {error}"
    with open(f"{file}.tmp", "wb") as f:
        pickle.dump(net, f)
    os.replace(f"{file}.tmp", file)
    return ""


def fits(eye: int) -> str:
    import maker

    outside = maker.Eye(data.NETS / f"pk_{eye}.pkl", eye).outside
    return f"{outside} voxels of its vessels lie outside the volume" if outside else ""


def of_the_test(eye: int) -> str:
    return grow(eye) or fits(eye)


def order(digest: str) -> list[int]:
    return sorted(range(FROM, TO + 1), key=lambda n: hashlib.sha256(f"{digest}/{n}".encode()).hexdigest())


if __name__ == "__main__":
    data.NETS.mkdir(parents=True, exist_ok=True)
    with Pool(int(os.environ.get("JOBS", 2)), maxtasksperchild=1) as pool:
        if sys.argv[1] != "test":
            for eye, why in zip(
                data.eyes_of(sys.argv[1]), pool.map(grow, data.eyes_of(sys.argv[1]), chunksize=1)
            ):
                print(eye, why or "grown", flush=True)
            sys.exit()
        count = int(sys.argv[2])
        digest = json.loads((data.HERE / "protocol" / "fixed.json").read_text())["protocol"]
        seeds, taken, passed = order(digest), [], {}
        while len(taken) < count:
            batch, seeds = seeds[: count - len(taken)], seeds[count - len(taken) :]
            for eye, why in zip(batch, pool.map(of_the_test, batch, chunksize=1)):
                passed.update({eye: why} if why else {})
                taken += [] if why else [eye]
        (data.DATA / "test_eyes.json").write_text(
            json.dumps({"digest": digest, "eyes": taken, "passed over": passed}, indent=1)
        )
        print(len(taken), "eyes,", len(passed), "passed over")

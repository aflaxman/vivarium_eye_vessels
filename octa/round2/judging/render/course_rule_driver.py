"""Driver of the switch `course_rule`: the course rule of the thin-twigs experiment, applied by its own code.

    octa/twigs/run.sh -B course_rule_driver.py PREFIX RULE OUT_PREFIX EYES_FOLDER

Run by `octa_render._course_rule` through the interpreter of the twigs experiment (pinned engine, design kit and
octa/twigs/code on the path). Reads the network PREFIX in the exchange format, takes the node table of its eye
(from the cache of the twigs experiment if it holds the eye; else from EYES_FOLDER; else grown once with the
pinned engine, 7 to 11 s, and kept in EYES_FOLDER: nothing is written into the twigs folder), applies
`twigs.apply(net, RULE, eye=...)` and writes the four files of the result to OUT_PREFIX. Only "T6@20" is
taken: the dive T3 and the taper T1 are not to be applied (twigs/verify/verify_answer.md; the coordinator's note
of 15:04).
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import eyes as E
import twigs as T


def node_table(seed: int, folder: Path):
    for path in (E.CACHE / f"eye{seed}.pkl", folder / f"eye{seed}.pkl"):
        if path.exists():
            with open(path, "rb") as handle:
                return pickle.load(handle)
    from vivarium_eye_vessels.retina import network, plexus

    eye = network.vessel_network(plexus.run(seed), seed)
    folder.mkdir(parents=True, exist_ok=True)
    tmp = folder / f"eye{seed}.tmp"
    with open(tmp, "wb") as handle:
        pickle.dump(eye, handle)
    tmp.rename(folder / f"eye{seed}.pkl")
    return eye


def main() -> None:
    prefix, rule, out, folder = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
    if rule != "T6@20":
        raise SystemExit(f"the course rule is T6@20, not {rule!r}")
    net = T.load(prefix)
    T.save(out, T.apply(net, rule, eye=node_table(int(net.meta["seed"]), folder)))


if __name__ == "__main__":
    main()

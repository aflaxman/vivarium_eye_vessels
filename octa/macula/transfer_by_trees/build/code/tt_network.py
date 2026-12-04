"""The 3 x 3 mm network at the fovea of one eye on the trees of one root, by the bed generator of the copied sets.

    octa/macula/bounded/build/py.sh code/tt_network.py ROOT SEED               the field of the sets
    octa/macula/bounded/build/py.sh code/tt_network.py ROOT SEED --far CX CY   a 3 mm field elsewhere (the check that the
                                                                               bed is the same where the trees are)

The work is round 2's own `build_network.main()` (octa/round2/judging/sets/code/build_network.py, imported from where
it lies, unchanged): the capillary design "units" of round 1 (octa/design/units/proto), `assemble.make(seed, (0, 0),
3.0, 0.6, prefix)`, default parameters, with the prototype's cache of grown eyes pointed at a folder of this
experiment. Round 2's common.py is given this experiment's folders first (tt_paths.patch_round2_common), so nothing is
written into round 2's folder or the prototype's. The ONE difference to the copied sets: the eye in the cache is not
grown by the prototype's grow.py on the pinned engine but put there by tt_eyes.py (the patched copy, closed under the
trees of ROOT). The run refuses to go on without that file, because the prototype would otherwise grow the default eye
by itself and the root would silently be U.

Writes work/networks/ROOT/units/e<SEED>_{nodes.parquet,segments.parquet,layers.npz} and .json, and
work/records/ROOT/net_units_<SEED>.json (round 2's record: the call, the checksum of every file of the prototype that
was imported, a checksum of what the renderer reads of the network).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tt_paths as tp  # noqa: E402


def main() -> None:
    root, seed = sys.argv[1], int(sys.argv[2])
    far = None
    if "--far" in sys.argv:
        i = sys.argv.index("--far")
        far = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
    c = tp.patch_round2_common(root)
    eye = c.EYES / f"eye{seed}.pkl"
    if not eye.exists():
        raise SystemExit(f"{eye} is missing: the eye of root {root} must be put into the cache by tt_eyes.py before the network is built")
    from vivarium_eye_vessels.retina import plexus

    assert "/bounded/build/src/" in plexus.__file__, plexus.__file__
    if far is None:
        import build_network as bn

        assert Path(bn.__file__).resolve().parent == tp.R2CODE.resolve()
        sys.argv = ["build_network.py", tp.DESIGN, str(seed)]
        bn.main()
        record = json.loads((c.RECORDS / f"net_{tp.DESIGN}_{seed}.json").read_text())
        if not record["eye_from_cache"]:
            raise SystemExit(f"the eye {seed} of root {root} was not read from the cache")
        import grow as proto_grow

        assert Path(proto_grow.__file__).resolve().parent == tp.UNITS_PROTO.resolve() and proto_grow.CACHE == c.EYES
        return
    # a field elsewhere: the prototype's make, called as round 2's build_network calls it, with another centre
    sys.path.insert(0, str(tp.UNITS_PROTO))
    import grow as proto_grow

    proto_grow.CACHE = c.EYES
    import assemble as A
    import build_network as bn

    prefix = c.NETWORKS / tp.DESIGN / f"e{seed}_far"
    prefix.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = A.make(seed, far, tp.SIDE_MM, tp.MARGIN, prefix=prefix)
    nodes, segments = res["nodes"], res["segments"]
    record = dict(root=root, seed=seed, centre=list(far), side_mm=tp.SIDE_MM, margin_mm=tp.MARGIN, nodes=int(len(nodes)), segments=int(len(segments)),
                  content_sha256=bn.content_hash(nodes, segments), seconds=round(time.time() - t0, 1))
    c.write_json(c.RECORDS / f"far_{tp.DESIGN}_{seed}.json", record)
    print(time.strftime("%H:%M:%S", time.gmtime()), "far field", root, seed, record, flush=True)


if __name__ == "__main__":
    main()

"""Grow ONE eye in a fresh process, from the first step to the last, and write a digest of every leaf of its
growth state and of its node table.

    pyp.sh code/digest_eye.py SEED pin            the pinned engine (wt/engine_pin/src), default parameters
    py.sh  code/digest_eye.py SEED off            my copy, every parameter at its default
    py.sh  code/digest_eye.py SEED NAME [TAG]     my copy with variants/NAME.json (a whole run, nothing cached);
                                                  TAG is added to the file name (a second process of the same eye)
    pys.sh code/digest_eye.py SEED study:NAME     the study's copy as copied (src_study) with the study's NAME.json

-> work/digests/SEED__MODE[__TAG].json  {meta, state, nodes}
"""
from __future__ import annotations

import json
import os
import sys
import time

from common import STUDY, VARIANTS, WORK, digest
from vivarium_eye_vessels.retina import geometry, plexus


def main(seed: int, mode: str, tag: str = "") -> None:
    name = f"{seed}__{mode.replace(':', '_')}" + (f"__{tag}" if tag else "")
    out = WORK / "digests" / f"{name}.json"
    source = plexus.__file__
    if mode == "pin":
        assert "/wt/engine_pin/src/" in source, source
        assert len(plexus.PARAMS) == 124, len(plexus.PARAMS)
        params = {}
    elif mode.startswith("study:"):
        assert "/bounded/build/src_study/" in source, source
        params = json.loads((STUDY / "variants" / f"{mode[6:]}.json").read_text())["plexus"]
    else:
        assert "/bounded/build/src/" in source, source
        params = {} if mode == "off" else json.loads((VARIANTS / f"{mode}.json").read_text())["plexus"]  # final variants only
    t0 = time.process_time()
    state = plexus.run(seed, params)
    t1 = time.process_time()
    nodes = geometry.vessel_nodes(state)
    t2 = time.process_time()
    meta = dict(
        seed=seed,
        mode=mode,
        params=params,
        source=source,
        n_params=len(plexus.PARAMS),
        hashseed=os.environ.get("PYTHONHASHSEED", ""),
        seconds_growth=round(t1 - t0, 2),
        seconds_geometry=round(t2 - t1, 2),
        steps=int(state["step"]),
        sites=int(len(state["pts"])),
        nodes=int(len(nodes)),
        shared_edges_left=int(state["shared_edges_left"]),
        refine_moved={str(k): v for k, v in (state.get("refine_moved") or {}).items()},
    )
    result = dict(meta=meta, state=digest(state), nodes=digest(nodes))
    tmp = out.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=0, default=lambda v: v.tolist()))
    tmp.rename(out)
    print(
        f"{name}: {meta['sites']} sites, {meta['steps']} steps, {meta['nodes']} nodes, growth "
        f"{meta['seconds_growth']} s, geometry {meta['seconds_geometry']} s, {len(result['state'])} + "
        f"{len(result['nodes'])} leaves",
        flush=True,
    )


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")

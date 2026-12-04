"""Pictures of a candidate's network with its own pieces (stems, branches) left out of the drawing: what the kept
rows of the node table and the beds show by themselves. A probe of the drawing, no design: what is left out
carries no blood. Written like a harness result (out/NAME__probe_SPEC.json; pictures only).

    harness/py.sh code/probe_own.py NAME SPEC [--seeds 1,2]      SPEC: no_own | no_own+no_nfl | kept23 | kept23+no_nfl
        no_own   without the pieces of the design's own role (meta["tree_roles"])
        kept23   without every drawn piece under 23.5 um of average lumen (the rows a fundus photograph does not show
                 and the design's pieces): the same probe for every network, the one as specified among them
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(J / "harness"))
import mh_net as N  # noqa: E402
import mh_pictures as MP  # noqa: E402

harness_mask = MP.probe_mask


def mask(net: N.Net, spec: str | None):
    if not spec:
        return None
    out = np.ones(len(net.segments), bool)
    rest = []
    for part in spec.split("+"):
        if part == "no_own":
            names = set(net.meta.get("tree_roles", []))
            out &= ~np.isin(net.role, [k for k, n in enumerate(net.roles) if n in names])
        elif part == "kept23":
            out &= ~(net.tree & (net.average_um < 23.5))
        else:
            rest.append(part)
    if rest:
        out &= harness_mask(net, "+".join(rest))
    return out


MP.probe_mask = mask


def main() -> None:
    name, spec = sys.argv[1], sys.argv[2]
    seeds = tuple(int(s) for s in sys.argv[sys.argv.index("--seeds") + 1].split(",")) if "--seeds" in sys.argv else (1, 2)
    design, seed = name.split("_")
    prefix = J / "networks" / f"{design}_eye{seed}"
    path = J / "out" / f"{name}__probe_{spec}.json"
    if path.exists():
        return
    start = time.time()
    devices = tuple(sys.argv[sys.argv.index("--devices") + 1].split(",")) if "--devices" in sys.argv else MP.DEVICES
    made = MP.render(prefix, devices=devices, forms=("VL",), seeds=seeds, probe=spec, keep=J / "out" / "pictures", say=lambda text: print(text, flush=True))
    net = N.load(prefix)
    m = mask(net, spec)
    result = {"name": f"{name}__probe_{spec}", "prefix": str(prefix), "probe": spec, "pictures": made, "pieces_left_out": int((~m).sum()), "seconds": round(time.time() - start, 1)}
    path.write_text(json.dumps(result, indent=1, default=float) + "\n")
    print("written", path)


if __name__ == "__main__":
    main()

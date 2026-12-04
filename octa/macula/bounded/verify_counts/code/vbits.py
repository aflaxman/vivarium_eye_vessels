"""Why do rows of held channels move under the strict bound, when no held channel changes parent or flow?
Two candidates: (a) the thin channels around them are other channels (what the stage does); (b) the flows of the
held channels are the same sums taken in another order, so some differ in their last bit, and the geometry
decides something on a comparison of flows (two daughters of equal flow are common: the sites of the macula
have one demand).

    vbits.py SEED -> one line of work/bits.jsonl

1. the unchanged eye U and the bounded eye B- are grown (whole runs) and drawn;
2. B- is drawn again after the flow of every held channel has been overwritten with the unchanged eye's
   flow, bit for bit (they are the same sets of sites; nothing else is touched);
3. the unchanged eye is drawn again after EVERY flow has been replaced by the correctly rounded sum of the
   demand that hangs on it (math.fsum), which differs from the engine's sum in the last bit of some channels.
Tables are compared by the rows of sites (type and site)."""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "eng" / "bounded" / "src"))
sys.path.insert(1, str(HERE / "code"))
import numpy as np  # noqa: E402

from vivarium_eye_vessels.retina import ARTERY, VEIN, geometry, plexus  # noqa: E402
from vgrow import VARIANTS  # noqa: E402
from vmeasure import subtree_sum  # noqa: E402

seed = int(sys.argv[1])
variant = sys.argv[2] if len(sys.argv) > 2 else "Bm"
PHOTO = 0.485


def rows_by_site(nodes):
    site, parent, vtype = nodes["site"].to_numpy(), nodes["parent"].to_numpy(), nodes["vtype"].to_numpy()
    keep = np.flatnonzero((site >= 0) & (parent >= 0))
    return {(int(vtype[r]), int(site[r])): int(r) for r in keep}


def against(a, b, held_keys=None) -> dict:
    """Rows of sites of table a against table b: how many are in both, moved, of another lumen."""
    ma, mb = rows_by_site(a), rows_by_site(b)
    xa, xb = a[["x", "y"]].to_numpy(), b[["x", "y"]].to_numpy()
    ra, rb = a["radius"].to_numpy(), b["radius"].to_numpy()
    keys = [k for k in (held_keys if held_keys is not None else ma) if k in ma and k in mb]
    move = np.array([np.hypot(*(xa[ma[k]] - xb[mb[k]])) for k in keys]) * 1000.0
    lumen = np.array([abs(rb[mb[k]] / ra[ma[k]] - 1.0) for k in keys])
    return dict(rows=len(keys), rows_all_a=len(a), rows_all_b=len(b), same_place_to_the_bit=int((move == 0).sum()),
                moved_over_1um=int((move > 1).sum()), moved_over_10um=int((move > 10).sum()),
                moved_over_50um=int((move > 50).sum()), moved_over_100um=int((move > 100).sum()),
                largest_move_um=float(move.max()), lumen_off_1pct=int((lumen > 0.01).sum()), largest_lumen_change=float(lumen.max()))


su = plexus.run(seed, {})
tu = geometry.vessel_nodes(su)
sb = plexus.run(seed, dict(VARIANTS[variant]))
tb = geometry.vessel_nodes(sb)
r = np.hypot(*su["pts"].T)
held_keys, bits = [], 0
sb2 = copy.deepcopy(sb)
for kind in (ARTERY, VEIN):
    u, b, b2 = su["trees"][kind], sb["trees"][kind], sb2["trees"][kind]
    held = u.attached & (u.par >= 0) & (u.flow >= PHOTO)
    assert np.array_equal(u.par[held], b.par[held])
    bits += int((u.flow[held] != b.flow[held]).sum())
    b2.flow[held] = u.flow[held]
    held_keys += [(kind, int(s)) for s in np.flatnonzero(held & (r < 2.4))]
tb2 = geometry.vessel_nodes(sb2)
su2 = copy.deepcopy(su)
changed = 0
for kind in (ARTERY, VEIN):
    t = su2["trees"][kind]
    exact = subtree_sum(t.par, t.attached, su2["mesh"]["weight"])
    changed += int((exact != t.flow).sum())
    t.flow = exact
tu2 = geometry.vessel_nodes(su2)
out = dict(
    seed=seed, variant=variant,
    held_channels_whose_flow_differs_in_bits=bits,
    held_rows_U_against_variant=against(tu, tb, held_keys),
    held_rows_U_against_variant_with_the_held_flows_of_U_to_the_bit=against(tu, tb2, held_keys),
    all_site_rows_variant_against_variant_with_the_held_flows_of_U=against(tb, tb2),
    flows_of_U_that_differ_from_the_exact_sum=changed,
    all_site_rows_U_against_U_with_exact_sums=against(tu, tu2),
)
with open(HERE / "work" / "bits.jsonl", "a") as handle:
    handle.write(json.dumps(out) + "\n")
print(json.dumps(out, indent=1))

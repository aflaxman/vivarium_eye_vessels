"""What a territory is, in numbers, on the trees of an eye as development leaves it (variant U), and how much
of what the studied stage does crosses from one territory into another.

    py.sh code/territories.py SEED [SEED ...]     -> work/territories.json (merged), printed

A channel is held when it carries PHOTO (0.485 mm2) or more. The territory of a held site is the set of thin
sites whose way to the root meets that held site first. Counted per eye, both systems, for the sites within
REACH (2.4 mm) of the fovea, and within 1.5 mm:
  held sites; thin sites (attached, not held); territories that hold a thin site within the reach;
  their size in sites and in mm2 (the demand of the thin sites of the territory: what the held site receives
  from thin channels), as percentiles; the share of the thin sites that lie in a territory of a TIP (a held
  site without a held child) and of a site of a TRUNK (with a held child);
  under another variant (S, or any kept): the share of the thin sites of U within the reach whose first held
  ancestor (held as in U) is another site than in U, and the share of their demand.
"""
from __future__ import annotations

import json
import sys

import numpy as np

from common import WORK

PHOTO, REACH = 0.485, 2.4


def anchors(par: np.ndarray, held: np.ndarray) -> np.ndarray:
    stop = held | (par < 0)
    up = np.where(stop, np.arange(len(par)), par)
    while True:
        further = up[up]
        if np.array_equal(further, up):
            return up
        up = further


def one(seed: int, others: tuple[str, ...] = ("S", "S0", "Bm", "B0", "Bs")) -> dict:
    static = dict(np.load(WORK / "eyes" / f"{seed}__static.npz"))
    u = dict(np.load(WORK / "eyes" / f"{seed}__U.npz"))
    r = np.hypot(*static["pts"].T)
    weight = static["weight"]
    out: dict = {"seed": seed}
    for lo, hi, key in ((0.0, REACH, "within_2.4"), (0.0, 1.5, "within_1.5")):
        d = dict(held=0, thin=0, territories=0, thin_in_tip_territories=0, thin_in_trunk_territories=0, sizes=[], demands=[], thin_demand=0.0, held_tips=0)
        cross = {name: dict(thin=0, other_anchor=0, demand=0.0, demand_other_anchor=0.0) for name in others}
        for s in ("a", "v"):
            par, flow, att = u[f"par_{s}"], u[f"flow_{s}"], u[f"attached_{s}"]
            held = att & (par >= 0) & (flow >= PHOTO)
            thin = att & (par >= 0) & ~held
            anchor = anchors(par, held)
            has_held_child = np.zeros(len(par), bool)
            has_held_child[par[held]] = True
            zone = (r >= lo) & (r < hi)
            sel = thin & zone
            d["held"] += int((held & zone).sum())
            d["held_tips"] += int((held & zone & ~has_held_child).sum())
            d["thin"] += int(sel.sum())
            d["thin_demand"] += float(weight[sel].sum())
            tip = held[anchor] & ~has_held_child[anchor]
            d["thin_with_anchor_beyond_the_reach"] = d.get("thin_with_anchor_beyond_the_reach", 0) + int((sel & (r[anchor] >= REACH)).sum())
            d["thin_that_hang_on_no_held_channel"] = d.get("thin_that_hang_on_no_held_channel", 0) + int((sel & ~held[anchor]).sum())
            d["thin_whose_parent_is_held"] = d.get("thin_whose_parent_is_held", 0) + int((sel & held[par]).sum())
            d["thin_in_tip_territories"] += int((sel & tip).sum())
            d["thin_in_trunk_territories"] += int((sel & ~tip).sum())
            labels, counts = np.unique(anchor[sel], return_counts=True)
            d["territories"] += int(len(labels))
            # the whole territory of every such anchor, wherever its sites lie
            whole = thin & np.isin(anchor, labels)
            size = np.bincount(anchor[whole], minlength=len(par))[labels]
            demand = np.bincount(anchor[whole], weights=weight[whole], minlength=len(par))[labels]
            d["sizes"] += size.tolist()
            d["demands"] += demand.tolist()
            for name in others:
                path = WORK / "eyes" / f"{seed}__{name}.npz"
                if not path.exists():
                    continue
                v = dict(np.load(path))
                anchor_v = anchors(v[f"par_{s}"], held)  # held as in U: its parents are those of U under a hold
                c = cross[name]
                c["thin"] += int(sel.sum())
                c["other_anchor"] += int((sel & (anchor_v != anchor)).sum())
                c["demand"] += float(weight[sel].sum())
                c["demand_other_anchor"] += float(weight[sel & (anchor_v != anchor)].sum())
        sizes, demands = np.array(d.pop("sizes")), np.array(d.pop("demands"))
        d["territory_sites_p50_p90_max"] = [float(np.percentile(sizes, 50)), float(np.percentile(sizes, 90)), float(sizes.max())]
        d["territory_demand_mm2_p50_p90_max"] = [float(np.percentile(demands, 50)), float(np.percentile(demands, 90)), float(demands.max())]
        d["share_of_thin_sites_in_territories_of_one_to_three_sites"] = float(sizes[sizes <= 3].sum() / max(sizes.sum(), 1))
        d["share_of_thin_sites_in_territories_of_ten_sites_and_more"] = float(sizes[sizes >= 10].sum() / max(sizes.sum(), 1))
        d["share_thin_in_tip_territories"] = d["thin_in_tip_territories"] / max(d["thin"], 1)
        d["cross"] = {
            name: dict(c, share_sites=c["other_anchor"] / max(c["thin"], 1), share_demand=c["demand_other_anchor"] / max(c["demand"], 1e-12))
            for name, c in cross.items()
            if c["thin"]
        }
        out[key] = d
    return out


if __name__ == "__main__":
    path = WORK / "territories.json"
    result = json.loads(path.read_text()) if path.exists() else {}
    for seed in map(int, sys.argv[1:]):
        result[str(seed)] = one(seed)
        d = result[str(seed)]["within_2.4"]
        print(
            f"{seed}: within 2.4 mm {d['held']} held ({d['held_tips']} tips), {d['thin']} thin sites in {d['territories']} territories; "
            f"sites per territory p50/p90/max {d['territory_sites_p50_p90_max']}; demand mm2 {[round(v, 3) for v in d['territory_demand_mm2_p50_p90_max']]}; "
            f"thin sites in territories of tips {d['share_thin_in_tip_territories']:.2f}, in territories of <=3 sites "
            f"{d['share_of_thin_sites_in_territories_of_one_to_three_sites']:.2f}, of >=10 sites {d['share_of_thin_sites_in_territories_of_ten_sites_and_more']:.2f}; "
            + "; ".join(f"{n}: other anchor {c['share_sites']:.2f} of sites, {c['share_demand']:.2f} of demand" for n, c in d["cross"].items()),
            flush=True,
        )
    path.write_text(json.dumps(result, indent=1))

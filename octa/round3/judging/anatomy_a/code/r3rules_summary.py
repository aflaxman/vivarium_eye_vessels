"""Round 3, judge A: the rule tests of the prototype "combined" gathered into work/rules3.json and printed.

    python r3rules_summary.py

Reads nets/combined/*.build.json (cost, checksums), the descriptions nets/combined/*.json (what the removal of
vessels on no way did, and the prototype's own check against a smaller box), work/rules/*.json (same_tissue.py)
and the delivered files of round3/combined/networks.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
J = HERE.parent
N = J / "nets" / "combined"
R = J / "work" / "rules"
DELIVERED = J.parents[1] / "combined" / "networks"
SUFFIXES = ("_nodes.parquet", "_segments.parquet", "_layers.npz")
NFL = "nerve fibre layer"


def md5(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.md5()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def way(r: dict) -> dict:
    by = r.get("by_bed (pieces that are not drawn)", {})
    key = "farthest_inside_the_edge_um (a piece without a partner or with another lumen)"
    own = {k: v for k, v in by.items() if k != NFL}
    return dict(
        pieces=r.get("pieces"), without=r.get("without_the_same_piece"), other_lumen=r.get("with_another_lumen"), other_label=r.get("with_another_kind_bed_or_role"),
        nerve_fibre_bed_without=by.get(NFL, {}).get("without", 0), nerve_fibre_bed_other_lumen=by.get(NFL, {}).get("another_lumen", 0),
        grown_beds_without=int(sum(v.get("without", 0) for v in own.values())), grown_beds_other_lumen=int(sum(v.get("another_lumen", 0) for v in own.values())),
        drawn_without=r.get("drawn_vessels", {}).get("without"),
        by_bed={k: [v.get("without", 0), v.get("another_lumen", 0), v.get(key)] for k, v in by.items() if v.get("without", 0) or v.get("another_lumen", 0)},
        farthest_inside_um_grown_beds=max([v.get(key) or 0.0 for v in own.values()] or [0.0]),
        farthest_inside_um_nerve_fibre_bed=by.get(NFL, {}).get(key) or 0.0,
        largest_difference_of_lumen_um=r.get("largest_difference_of_lumen_um"),
        examples=r.get("examples (x, y, bed, role, um inside)"),
    )


def comparison(path: Path) -> dict | None:
    if not path.exists():
        return None
    r = json.loads(path.read_text())
    return dict(region=r["region"], box=r["box"], a_in_b=way(r["a_in_b"]), b_in_a=way(r["b_in_a"]))


def differs(c: dict | None) -> int | None:
    if c is None:
        return None
    return int(sum((c[w]["without"] or 0) + (c[w]["other_lumen"] or 0) + (c[w]["other_label"] or 0) for w in ("a_in_b", "b_in_a")))


def main() -> None:
    out: dict = {}
    # 1. bytes
    builds = {p.name[: -len(".build.json")]: json.loads(p.read_text()) for p in sorted(N.glob("*.build.json"))}
    same_bytes = {}
    for seed in range(6001, 6009):
        b = builds.get(f"{seed}_fovea3")
        if b:
            same_bytes[f"{seed}_3mm"] = dict(pythonhashseed=b["pythonhashseed"], same_as_delivered=all(b["md5"][s] == md5(Path(f"{DELIVERED / f'eye{seed}_3mm_fovea'}{s}")) for s in SUFFIXES))
    for name, deliv in (("6001_fovea3_hash4242", "eye6001_3mm_fovea"), ("6001_fovea6", "eye6001_6mm_fovea")):
        b = builds.get(name)
        if b:
            same_bytes[name] = dict(pythonhashseed=b["pythonhashseed"], same_as_delivered=all(b["md5"][s] == md5(Path(f"{DELIVERED / deliv}{s}")) for s in SUFFIXES))
    out["same_bytes"] = same_bytes
    # 2. same tissue
    same = {}
    for kind in ("same", "shift", "odd"):
        for path in sorted(R.glob(f"{kind}_combined_*_*.json")):
            m = re.match(rf"{kind}_combined_(\d+)_(field|saved)\.json", path.name)
            if m:
                same.setdefault(kind, {}).setdefault(m.group(1), {})[m.group(2)] = comparison(path)
    out["same_tissue"] = same
    out["same_tissue_in_short"] = {kind: {seed: {region: differs(c) for region, c in regions.items()} for seed, regions in eyes.items()} for kind, eyes in same.items()}
    # 3. reach
    reach = {}
    for path in sorted(R.glob("reach_combined_*_halo*.json")):
        m = re.match(r"reach_combined_(\d+)_halo([\d.]+)\.json", path.name)
        seed, halo = m.group(1), m.group(2)
        reach.setdefault(halo, {})[seed] = dict(saved=comparison(path), field=comparison(R / f"reachfield_combined_{seed}_halo{halo}.json"))
    out["reach"] = reach
    # 4. small fields against the 3 mm field
    box = {}
    for path in sorted(R.glob("box_combined_*_small*_saved.json")):
        m = re.match(r"box_combined_(\d+)_small(\d+)_saved\.json", path.name)
        seed, k = m.group(1), m.group(2)
        centre = builds.get(f"{seed}_small{k}", {}).get("centre")
        box.setdefault(seed, {})[k] = dict(centre=centre, saved=comparison(path), field=comparison(R / f"box_combined_{seed}_small{k}_field.json"))
    out["small_fields"] = box
    # 5. cost
    cost: dict = {}
    for name, b in builds.items():
        if b.get("halo_is_default") is False:
            continue
        key = f"{b['side']:g} mm"
        cost.setdefault(key, []).append((b["seconds_make"], b["peak_memory_mb"], name))
    out["cost"] = {k: dict(fields=len(v), seconds_make=[min(x[0] for x in v), float(np.median([x[0] for x in v])), max(x[0] for x in v)], peak_memory_mb=[min(x[1] for x in v), max(x[1] for x in v)], slowest=max(v)[2]) for k, v in cost.items()}
    # 6. what the removal did, and the prototype's own check
    wiring = {}
    for path in sorted(N.glob("*.json")):
        if path.name.endswith(".build.json"):
            continue
        meta = json.loads(path.read_text())
        w = meta.get("growth", {}).get("wiring")
        if not w:
            continue
        check = w.get("what_is_saved_decided_otherwise_with_a_box_smaller_by_mm", {})
        wiring[path.stem] = dict(
            taken_out_mm=w["their_length_mm"], share_of_the_length_not_drawn=w["share_of_the_length_not_drawn"], taken_out_of_what_is_saved_mm=w.get("taken_out_of_what_is_saved_mm"),
            widest_part_that_touches_what_is_saved_mm=w.get("widest_such_part_mm_across"), decided_otherwise={k: v["pieces"] for k, v in check.items()},
            tips=w.get("tips"), tips_bare=w.get("tips_bare"), tips_tied=w.get("tips_tied"), tips_left_bare=w.get("tips_left_bare"), by_bed_mm=w.get("by_bed_mm"),
        )
    out["removal"] = wiring
    (J / "work" / "rules3.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
    # ---- print
    print("same bytes:", {k: (v["pythonhashseed"], v["same_as_delivered"]) for k, v in same_bytes.items()})
    for kind, eyes in out["same_tissue_in_short"].items():
        print(kind, eyes)
    for halo, eyes in reach.items():
        for seed, c in eyes.items():
            s, f = c["saved"], c["field"]
            print(f"halo {halo} eye {seed}: saved a_in_b pieces {s['a_in_b']['pieces']}: grown beds without {s['a_in_b']['grown_beds_without']} / {s['b_in_a']['grown_beds_without']}, lumens {s['a_in_b']['grown_beds_other_lumen']}, farthest inside {s['a_in_b']['farthest_inside_um_grown_beds']:.0f} / {s['b_in_a']['farthest_inside_um_grown_beds']:.0f} um; nerve fibre bed {s['a_in_b']['nerve_fibre_bed_without']} / {s['b_in_a']['nerve_fibre_bed_without']}, farthest {s['a_in_b']['farthest_inside_um_nerve_fibre_bed']:.0f} / {s['b_in_a']['farthest_inside_um_nerve_fibre_bed']:.0f} um; drawn {s['a_in_b']['drawn_without']}; field proper: {differs(f)}  by bed {s['a_in_b']['by_bed']}")
    for seed, fields in box.items():
        print("small fields eye", seed, {k: (differs(v["field"]), differs(v["saved"])) for k, v in fields.items()})
    print("cost:", json.dumps(out["cost"]))
    otherwise = {k: v["decided_otherwise"] for k, v in wiring.items() if any(v["decided_otherwise"].values())}
    print("removal: fields", len(wiring), "| share of the length not drawn taken out:", round(min(v["share_of_the_length_not_drawn"] for v in wiring.values()), 4), "to", round(max(v["share_of_the_length_not_drawn"] for v in wiring.values()), 4),
          "| the prototype's own check finds something in:", otherwise or "no field", "| tips left bare:", sum(v["tips_left_bare"] or 0 for v in wiring.values()),
          "| widest part taken out that touches what is saved (mm):", round(max(v["widest_part_that_touches_what_is_saved_mm"] or 0 for v in wiring.values()), 3))


if __name__ == "__main__":
    main()

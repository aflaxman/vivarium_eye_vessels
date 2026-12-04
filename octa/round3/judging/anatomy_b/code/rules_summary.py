"""The rules a pattern must keep, per design, from what the judge built and compared himself.

    python rules_summary.py [DESIGN ...]      writes work/rules.json and prints a digest

Read: nets/DESIGN/*.build.json (build_one.py: seconds, peak memory, md5 sums), the delivered networks'
files (md5), work/rules/*.json (same_tissue.py), work/m/DESIGN/61xx_fovea3.json (measure_net.py).
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

import manifest

HERE = Path(__file__).resolve().parent
JUDGE = HERE.parent
WORK = JUDGE / "work"
RULES = WORK / "rules"
SUP_RING = "ring_of_the_superficial_slab (beds 0, 1 and drawn vessels)"


def md5(path: Path) -> str | None:
    if not path.exists():
        return None
    h = hashlib.md5()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def way(r: dict | None, key: str) -> dict | None:
    if r is None:
        return None
    w = r[key]
    out = {
        "pieces": w.get("pieces"),
        "without_the_same_piece": w.get("without_the_same_piece"),
        "with_another_lumen": w.get("with_another_lumen"),
        "with_another_label": w.get("with_another_kind_bed_or_role"),
        "by_bed": {k: {kk: vv for kk, vv in v.items() if kk != "pieces"} for k, v in (w.get("by_bed (pieces that are not drawn)") or {}).items()},
        "drawn": (w.get("drawn_vessels") or {}).get("without"),
        "um_inside_the_edge (least, median, 90 %, most)": w.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)"),
        "written_twice": w.get("pieces_written_twice_in_this_network"),
    }
    return out


def summary(design: str) -> dict:
    nets = JUDGE / "nets" / design
    rows = {name: prefix for _, name, prefix, _ in manifest.manifest(design)}
    out: dict = {"design": design}
    # ---------------------------------------------------------------- bytes
    built = load(nets / "6001_fovea3.build.json")
    other = load(nets / "6001_fovea3_hash4242.build.json")
    delivered = rows.get("6001_fovea3")
    files = ("_nodes.parquet", "_segments.parquet", "_layers.npz")
    bytes_: dict = {}
    if built and other:
        bytes_["two_fresh_processes_with_PYTHONHASHSEED_0_and_4242_give_the_same_bytes"] = all(built["md5"][f] == other["md5"][f] and built["md5"][f] is not None for f in files)
    if built and delivered is not None and str(delivered) != str(nets / "6001_fovea3"):
        bytes_["the_judge's_build_equals_the_delivered_network_byte_for_byte (3 mm, eye 6001)"] = all(built["md5"][f] == md5(Path(f"{delivered}{f}")) for f in files)
        wide_built, wide_delivered = load(nets / "6001_fovea6.build.json"), rows.get("6001_fovea6")
        if wide_built and wide_delivered is not None:
            bytes_["the_same_for_the_6_mm_field"] = all(wide_built["md5"][f] == md5(Path(f"{wide_delivered}{f}")) for f in files)
    out["bytes"] = bytes_
    # ---------------------------------------------------------------- same tissue
    same: dict = {}
    for eye in (6001, 6101, 6102):
        for region in ("field", "saved"):
            r = load(RULES / f"same_{design}_{eye}_{region}.json")
            if r is not None:
                same[f"eye {eye}, {'field proper' if region == 'field' else 'what the 3 mm files hold (field and margin)'}"] = {"3 mm in 6 mm": way(r, "a_in_b"), "6 mm in 3 mm": way(r, "b_in_a")}
    out["same_tissue"] = same
    # ---------------------------------------------------------------- fields with another centre
    def brief(r: dict | None) -> dict | None:
        if r is None:
            return None
        res = {}
        for key, name in (("a_in_b", "3 mm field in the other"), ("b_in_a", "the other in the 3 mm field")):
            w = r[key]
            beds = {k: v["without"] for k, v in (w.get("by_bed (pieces that are not drawn)") or {}).items() if v["without"]}
            lum = {k: v["another_lumen"] for k, v in (w.get("by_bed (pieces that are not drawn)") or {}).items() if v["another_lumen"]}
            res[name] = {
                "pieces": w.get("pieces"),
                "without_the_same_piece": w.get("without_the_same_piece"),
                "of_these_not_of_the_nerve_fibre_bed": sum(v for k, v in beds.items() if k != "nerve fibre layer") + ((w.get("drawn_vessels") or {}).get("without") or 0),
                "by_bed": beds,
                "with_another_lumen": w.get("with_another_lumen"),
                "another_lumen_by_bed": lum,
                "farthest_inside_the_edge_um": (w.get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") or [None] * 4)[3],
            }
        return res

    shifted = {}
    for eye in range(6001, 6009):
        r = brief(load(RULES / f"shift_{design}_{eye}_field.json"))
        if r is not None:
            shifted[str(eye)] = r
    if shifted:
        other = [v["3 mm field in the other"]["of_these_not_of_the_nerve_fibre_bed"] + v["the other in the 3 mm field"]["of_these_not_of_the_nerve_fibre_bed"] for v in shifted.values()]
        lumens = [v["3 mm field in the other"]["with_another_lumen"] for v in shifted.values()]
        out["same_tissue_in_a_field_with_another_centre (3 mm at the fovea against 4 mm about (0.5, 0); field proper of the 3 mm field)"] = {
            "eyes_compared": len(shifted),
            "eyes_in_which_a_piece_that_is_not_of_the_nerve_fibre_bed_differs": int(sum(1 for v in other if v > 0)),
            "eyes_in_which_a_lumen_differs": int(sum(1 for v in lumens if v)),
            "by_eye": shifted,
        }
    odd = {region: brief(load(RULES / f"odd_{design}_6001_{region}.json")) for region in ("field", "saved")}
    if any(v is not None for v in odd.values()):
        out["same_tissue_in_a_field_about_(0.137, -0.291) (3 mm, eye 6001, against the 6 mm field at the fovea)"] = {("field proper" if k == "field" else "field and margin"): v for k, v in odd.items() if v is not None}
    # ---------------------------------------------------------------- reach
    reach: dict = {}
    for path in sorted(RULES.glob(f"reach_{design}_*.json")):
        variant = path.stem[len(f"reach_{design}_"):]
        r = load(path)
        if r is None:
            continue
        build = load(nets / f"6001_fovea3_{variant}.build.json") or {}
        # tissue built beyond what the smaller build saves: its halo; 0 where a constant of the code was set to 0;
        # not known to this script for a build with a smaller margin (the report says what the prototype builds)
        halo = variant[4:] if variant.startswith("halo") else ("0.0" if build.get("constants_changed") else None)
        a, b = r["a_in_b"], r["b_in_a"]
        proper = load(RULES / f"reachfield_{design}_{variant}.json")
        far = {}
        for w in (a, b):
            for bed, v in (w.get("by_bed (pieces that are not drawn)") or {}).items():
                x = v.get("farthest_inside_the_edge_um (a piece without a partner or with another lumen)")
                if x is not None:
                    far[bed] = max(far.get(bed, 0.0), x)
        label = f"halo {halo} mm" if variant.startswith("halo") else (f"{', '.join(build['constants_changed'])} set to 0" if build.get("constants_changed") else f"saved with margin {variant[6:]} mm" if variant.startswith("margin") else variant)
        reach[label] = {
            "pieces_compared (what the smaller build saves)": a.get("pieces"),
            "in_the_field_proper: pieces without a partner (smaller build / default build), by bed, farthest inside its edge um": None if proper is None else [
                proper["a_in_b"].get("without_the_same_piece"),
                proper["b_in_a"].get("without_the_same_piece"),
                {k: v["without"] for k, v in (proper["a_in_b"].get("by_bed (pieces that are not drawn)") or {}).items() if v["without"]},
                (proper["a_in_b"].get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") or [None] * 4)[3],
            ],
            "box_compared": r.get("box"),
            "pieces_of_the_smaller_build_without_a_partner": a.get("without_the_same_piece"),
            "pieces_of_the_default_build_without_a_partner": b.get("without_the_same_piece"),
            "with_another_lumen": a.get("with_another_lumen"),
            "farthest_difference_inside_the_saved_edge_um_by_bed": far,
            "reach_at_least_mm (halo + farthest difference), beds other than the nerve fibre bed": (float(halo) + max([v for k, v in far.items() if k != "nerve fibre layer"], default=0.0) / 1000) if far and halo is not None else None,
            "reach_at_least_mm, nerve fibre bed": (float(halo) + far["nerve fibre layer"] / 1000) if "nerve fibre layer" in far and halo is not None else None,
            "farthest_difference_inside_the_saved_edge_um, beds other than the nerve fibre bed": max([v for k, v in far.items() if k != "nerve fibre layer"], default=0.0) if far else 0.0,
        }
    out["reach"] = reach
    # ---------------------------------------------------------------- cost
    cost: dict = {}
    for kind, names in (("3 mm, eyes the designer built", ["6001_fovea3", "6001_fovea3_hash4242"]), ("3 mm, unseen eyes", [f"{s}_fovea3" for s in (6101, 6102, 6103, 6104)]), ("6 mm", ["6001_fovea6", "6101_fovea6", "6102_fovea6"]), ("4 mm at (0.5, 0)", [f"{s}_m4" for s in range(6001, 6009)])):
        recs = [load(nets / f"{n}.build.json") for n in names]
        recs = [r for r in recs if r]
        if recs:
            s = [r["seconds_make"] for r in recs]
            m = [r["peak_memory_mb"] for r in recs]
            cost[kind] = {"fields": len(recs), "seconds": [min(s), max(s)], "peak_memory_mb": [min(m), max(m)], "segments": [min(r["segments"] for r in recs), max(r["segments"] for r in recs)]}
    grown = [r["eye"]["seconds"] for r in (load(p) for p in nets.glob("*.build.json")) if r and r.get("eye") and r["eye"].get("from_cache") is False]
    if grown:
        cost["growing_an_eye_first_time_seconds"] = [min(grown), max(grown)]
    out["cost"] = cost
    # ---------------------------------------------------------------- unseen eyes
    unseen: dict = {}
    for seed in (6101, 6102, 6103, 6104):
        m = load(WORK / "m" / design / f"{seed}_fovea3.json")
        if m is None:
            continue
        g = lambda *keys: _get(m, *keys)  # noqa: E731
        unseen[str(seed)] = {
            "declared_zone_mm2": g("zone", "declared_outline", "area_mm2"),
            "zone_of_the_graph_mm2": g("zone", "zone_all_vessels", "area_mm2"),
            "zone_over_declared": g("zone", "declared_outline", "measured_over_declared_area"),
            "deepest_vessel_inside_the_declared_outline_um": g("zone", "declared_outline", "deepest_vessel_inside_um"),
            "ring_closed_by_junctions (touching / within 30 um / within 60 um)": [g("zone", SUP_RING, "closed_by_junctions (the largest connected part alone encloses the centre)"), g("zone", SUP_RING, "closed_by_junctions_within_30um_of_the_zone"), g("zone", SUP_RING, "closed_by_junctions_within_60um_of_the_zone")],
            "capillary_mm_per_mm2_ring (superficial, intermediate, deep)": [g("basic", "parafoveal_ring_0.5_to_1.4mm", "beds", b, "capillaries_by_calibre_mm_per_mm2") for b in ("superficial", "intermediate", "deep")],
            "blind_ends": g("wiring", "ends_and_islands", "blind_ends_of_vessels_not_drawn_in_the_field_proper"),
            "islands": g("wiring", "ends_and_islands", "islands (parts without a drawn vessel)", "certain (no cut end)"),
            "vessels_on_no_way_from_artery_to_vein": g("wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein"),
            "their_length_mm": g("wiring", "both_sides", "their_length_mm"),
            "same_bed_crossings_at_one_depth": sum((g("wiring", "crossings_without_a_junction", "pairs", f"{b} bed x {b} bed", "at_one_depth") or 0) for b in ("superficial", "intermediate", "deep")),
            "collecting_venules_per_mm2": g("deep", "collecting_venules", "per_mm2_of_the_ring_0.5_to_1.4mm"),
            "share_of_superficial_bed_in_its_largest_part": g("wiring", "ends_and_islands", "share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)", "superficial"),
            "junctions_of_four_share": g("strands", "parafoveal_ring_0.5_to_1.4mm", "junctions_off_the_drawn_vessels", "all", "share_with_four_or_more_vessels"),
        }
    out["unseen_eyes"] = unseen
    return out


def _get(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def main() -> None:
    names = sys.argv[1:] or ["units", "lobules", "sprouts"]
    result = {name: summary(name) for name in names}
    (WORK / "rules.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    for name, r in result.items():
        print("=====", name)
        print(" bytes:", r["bytes"])
        for key, v in r["same_tissue"].items():
            a, b = v["3 mm in 6 mm"], v["6 mm in 3 mm"]
            print(f" same tissue, {key}: {a['without_the_same_piece']} of {a['pieces']} without a partner (other way {b['without_the_same_piece']}); other lumen {a['with_another_lumen']}; by bed {({k: x['without'] for k, x in a['by_bed'].items()})}; inside um {a['um_inside_the_edge (least, median, 90 %, most)']}")
        for name, block in r.items():
            if name.startswith("same_tissue_in_a_field_with_another_centre"):
                print(f" another centre: {block['eyes_in_which_a_piece_that_is_not_of_the_nerve_fibre_bed_differs']} of {block['eyes_compared']} eyes differ beyond the nerve fibre bed; lumens differ in {block['eyes_in_which_a_lumen_differs']}; " + "; ".join(f"{eye}: {v['3 mm field in the other']['by_bed']} / {v['the other in the 3 mm field']['by_bed']}" for eye, v in block["by_eye"].items()))
            if name.startswith("same_tissue_in_a_field_about"):
                for region, v in block.items():
                    print(f" odd centre, {region}: {v['3 mm field in the other']['without_the_same_piece']} of {v['3 mm field in the other']['pieces']} (other way {v['the other in the 3 mm field']['without_the_same_piece']}); by bed {v['3 mm field in the other']['by_bed']} / {v['the other in the 3 mm field']['by_bed']}; lumens {v['3 mm field in the other']['with_another_lumen']}; farthest inside {v['3 mm field in the other']['farthest_inside_the_edge_um']}")
        for key, v in r["reach"].items():
            print(f" reach, {key}: {v['pieces_of_the_smaller_build_without_a_partner']} / {v['pieces_of_the_default_build_without_a_partner']} differ, lumens {v['with_another_lumen']}; farthest by bed {({k: round(x) for k, x in v['farthest_difference_inside_the_saved_edge_um_by_bed'].items()})}; reach at least {v['reach_at_least_mm (halo + farthest difference), beds other than the nerve fibre bed']} mm (nerve fibre bed {v['reach_at_least_mm, nerve fibre bed']})")
        for key, v in r["cost"].items():
            print(" cost,", key, v)
        for key, v in r["unseen_eyes"].items():
            print(" unseen eye", key, json.dumps(v)[:700])


if __name__ == "__main__":
    main()

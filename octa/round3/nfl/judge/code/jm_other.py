"""Are the other beds of a network the ones of a reference network, piece for piece? (second judge of round 3's third stage)

    python jm_other.py PREFIX_NOW PREFIX_REF OUT.json

Both networks are read as rows of their segment tables. A piece is its two ends (x, y, depth), each rounded to 1 nm (the
exchange format writes places rounded to 1 nm), in a fixed order of the ends; two pieces are the same piece when these six
whole numbers agree. This is another matching than judge B's same_tissue.py (a tree in six dimensions with a tolerance): the
two are held against each other by the caller. The region is what both networks save (field and margin of the smaller).

For every group (bed label, role, kind) of either network: pieces and mm (en face) in NOW and in REF; pieces of NOW without
the same piece in REF and the reverse, with their length; among the pieces both have: another lumen (more than 1e-9 mm),
another kind, bed or role, another `unit` or `link` (the two further labels of the table).
The nerve fibre bed (bed label 0, not drawn) and the links (the role named "capillary between the nerve fibre bed and the
superficial bed") are expected to differ and are listed apart; "the other beds" is everything else.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def pieces(prefix: str) -> tuple[pd.DataFrame, dict]:
    nodes = pd.read_parquet(f"{prefix}_nodes.parquet")
    seg = pd.read_parquet(f"{prefix}_segments.parquet")
    meta = json.loads(Path(f"{prefix}.json").read_text())
    index = pd.Index(nodes.index)
    a, b = index.get_indexer(seg["a"].to_numpy()), index.get_indexer(seg["b"].to_numpy())
    xyz = np.rint(nodes[["x", "y", "depth"]].to_numpy(float) * 1e6).astype(np.int64)  # nm
    pa, pb = xyz[a], xyz[b]
    swap = (pa[:, 0] > pb[:, 0]) | ((pa[:, 0] == pb[:, 0]) & ((pa[:, 1] > pb[:, 1]) | ((pa[:, 1] == pb[:, 1]) & (pa[:, 2] > pb[:, 2]))))
    first, second = np.where(swap[:, None], pb, pa), np.where(swap[:, None], pa, pb)
    out = pd.DataFrame(np.hstack([first, second]), columns=["x0", "y0", "z0", "x1", "y1", "z1"])
    xy = nodes[["x", "y"]].to_numpy(float)
    out["mm"] = np.hypot(*(xy[a] - xy[b]).T)
    out["mx"], out["my"] = 0.5 * (xy[a, 0] + xy[b, 0]), 0.5 * (xy[a, 1] + xy[b, 1])
    out["radius"] = seg["radius"].to_numpy(float)
    for column in ("kind", "bed", "role", "unit", "link"):
        out[column] = seg[column].to_numpy(np.int64) if column in seg else -1
    return out, meta


def main() -> None:
    now_prefix, ref_prefix, out_path = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    now, meta_now = pieces(now_prefix)
    ref, meta_ref = pieces(ref_prefix)
    boxes = []
    for meta in (meta_now, meta_ref):
        (cx, cy), half = meta["field"]["centre"], meta["field"]["side"] / 2 + float(meta["field"].get("margin", 0.0))
        boxes.append((cx - half, cy - half, cx + half, cy + half))
    box = (max(boxes[0][0], boxes[1][0]), max(boxes[0][1], boxes[1][1]), min(boxes[0][2], boxes[1][2]), min(boxes[0][3], boxes[1][3]))
    inside = lambda t: t[(t["mx"] >= box[0]) & (t["mx"] <= box[2]) & (t["my"] >= box[1]) & (t["my"] <= box[3])].reset_index(drop=True)
    now, ref = inside(now), inside(ref)
    keys = ["x0", "y0", "z0", "x1", "y1", "z1"]
    roles_now, roles_ref = meta_now.get("roles", []), meta_ref.get("roles", [])
    link_role = roles_now.index("capillary between the nerve fibre bed and the superficial bed") if "capillary between the nerve fibre bed and the superficial bed" in roles_now else -99
    twice_now, twice_ref = int(now.duplicated(subset=keys).sum()), int(ref.duplicated(subset=keys).sum())
    merged = now.drop_duplicates(subset=keys).merge(ref.drop_duplicates(subset=keys), on=keys, how="outer", suffixes=("_now", "_ref"), indicator=True)
    both = merged["_merge"] == "both"
    only_now, only_ref = merged["_merge"] == "left_only", merged["_merge"] == "right_only"
    merged["bed"] = np.where(only_ref, merged["bed_ref"], merged["bed_now"]).astype(np.int64)
    merged["role"] = np.where(only_ref, merged["role_ref"], merged["role_now"]).astype(np.int64)
    merged["kind"] = np.where(only_ref, merged["kind_ref"], merged["kind_now"]).astype(np.int64)
    merged["mm"] = np.where(only_ref, merged["mm_ref"], merged["mm_now"])
    other_lumen = both & ((merged["radius_now"] - merged["radius_ref"]).abs() > 1e-9)
    other_label = both & ((merged["kind_now"] != merged["kind_ref"]) | (merged["bed_now"] != merged["bed_ref"]) | (merged["role_now"] != merged["role_ref"]))
    other_unit = both & (merged["unit_now"] != merged["unit_ref"])
    other_link = both & (merged["link_now"] != merged["link_ref"])
    groups = {}
    for (bed, role, kind), g in merged.groupby(["bed", "role", "kind"]):
        i = g.index
        name = f"bed {bed}, role {role} ({(roles_now if role < len(roles_now) else roles_ref)[role] if role < max(len(roles_now), len(roles_ref)) else '?'}), kind {kind}"
        groups[name] = {
            "bed": int(bed), "role": int(role), "kind": int(kind),
            "pieces in NOW": int((~only_ref[i]).sum()), "mm in NOW": float(merged.loc[i, "mm"][~only_ref[i]].sum()),
            "pieces in REF": int((~only_now[i]).sum()), "mm in REF": float(merged.loc[i, "mm"][~only_now[i]].sum()),
            "in NOW and not in REF: pieces": int(only_now[i].sum()), "in NOW and not in REF: mm": float(merged.loc[i, "mm"][only_now[i]].sum()),
            "in REF and not in NOW: pieces": int(only_ref[i].sum()), "in REF and not in NOW: mm": float(merged.loc[i, "mm"][only_ref[i]].sum()),
            "in both with another lumen": int(other_lumen[i].sum()), "in both with another kind, bed or role": int(other_label[i].sum()),
            "in both with another unit": int(other_unit[i].sum()), "in both with another link label": int(other_link[i].sum()),
        }
    drawn = merged["role"] == 0
    nfl_bed = (merged["bed"] == 0) & ~drawn
    link = merged["role"] == link_role
    rest = ~nfl_bed & ~link
    mxm = np.where(only_ref, merged["mx_ref"], merged["mx_now"]).astype(float)
    mym = np.where(only_ref, merged["my_ref"], merged["my_now"]).astype(float)
    to_edge = np.minimum.reduce([mxm - box[0], box[2] - mxm, mym - box[1], box[3] - mym])
    differs = only_now | only_ref | other_lumen | other_label

    def total(mask):
        far = float(1e3 * to_edge[(mask & differs).to_numpy()].max()) if (mask & differs).any() else None
        return {"farthest inside the edge of what both save, of a piece that differs (um)": far, "pieces in either": int(mask.sum()), "in NOW and not in REF": int((mask & only_now).sum()), "in REF and not in NOW": int((mask & only_ref).sum()),
                "mm in NOW and not in REF": float(merged["mm"][mask & only_now].sum()), "mm in REF and not in NOW": float(merged["mm"][mask & only_ref].sum()),
                "another lumen": int((mask & other_lumen).sum()), "another kind, bed or role": int((mask & other_label).sum()), "another unit": int((mask & other_unit).sum()), "another link label": int((mask & other_link).sum())}
    summary = {"the other beds (everything but the nerve fibre bed and the links)": total(rest)}
    for name, m in (("drawn vessels (role 0)", rest & drawn), ("superficial bed, not drawn (bed label 1)", rest & ~drawn & (merged["bed"] == 1)),
                    ("  of it the terminal ring (role 4)", rest & (merged["bed"] == 1) & (merged["role"] == 4)),
                    ("intermediate bed, not drawn (bed label 2)", rest & ~drawn & (merged["bed"] == 2)), ("deep bed, not drawn (bed label 3)", rest & ~drawn & (merged["bed"] == 3)),
                    ("vessels between beds (bed label 4) without the links", rest & ~drawn & (merged["bed"] == 4)), ("nerve fibre bed (bed label 0, not drawn)", nfl_bed), ("links", link)):
        summary[name] = total(m)
    lost = merged[rest & only_ref]
    where = [[round(float(r.mx_ref), 3), round(float(r.my_ref), 3), int(r.bed), int(r.role)] for r in lost.head(2000).itertuples()]
    out = {"now": now_prefix, "ref": ref_prefix, "box": list(box), "pieces written twice (NOW, REF)": [twice_now, twice_ref], "summary": summary, "groups": groups,
           "pieces of the other beds that REF has and NOW has not (x, y, bed, role; the first 2000)": where}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out, indent=1) + "\n")
    print(Path(now_prefix).name, "against", Path(ref_prefix).name)
    for name, t in summary.items():
        print("  ", name, "|", t["pieces in either"], "| NOW only", t["in NOW and not in REF"], f"({t['mm in NOW and not in REF']:.2f} mm)", "| REF only", t["in REF and not in NOW"], f"({t['mm in REF and not in NOW']:.2f} mm)",
              "| lumen", t["another lumen"], "label", t["another kind, bed or role"], "unit", t["another unit"], "link", t["another link label"], "| farthest inside um", None if t["farthest inside the edge of what both save, of a piece that differs (um)"] is None else round(t["farthest inside the edge of what both save, of a piece that differs (um)"]))


if __name__ == "__main__":
    main()

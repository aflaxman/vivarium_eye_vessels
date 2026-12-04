"""How far does a local change reach? A changed network against the unchanged one of the same field.

    python compare_disease.py DESIGN BASE VARIANT MODE

MODE "faz": by distance from the fovea; "lesion": by distance from the edge of the disc of
run_variant.LESION; "all": the whole field. Segments are matched by the places of their two ends in
the plane (to a nanometre); of the matched ones it is said how many keep their depth, their lumen
and their flow. Only the field proper counts. Writes <design>/logs/VARIANT.reach.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import interchange as ix
from compare_fields import _mix
from run_variant import LESION

HERE = Path(__file__).resolve().parent.parent


def keyed(prefix: Path) -> dict:
    nodes, segs, meta = ix.load(prefix)
    xyz = nodes[["x", "y", "depth"]].to_numpy(dtype=float)
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    q = np.round(xyz[:, :2] * 1e6).astype(np.int64)
    ea, eb = q[a], q[b]
    swap = np.zeros(len(a), bool)
    for column in (1, 0):
        differ = ea[:, column] != eb[:, column]
        swap = np.where(differ, ea[:, column] > eb[:, column], swap)
    first, second = np.where(swap[:, None], eb, ea), np.where(swap[:, None], ea, eb)
    h = np.zeros(len(a), dtype=np.uint64)
    for part in (first, second):
        for column in range(2):
            h = _mix(h ^ _mix(part[:, column].view(np.uint64)))
    order = np.argsort(h, kind="stable")
    hs = h[order]
    occurrence = np.empty(len(a), dtype=np.int64)
    occurrence[order] = np.arange(len(a)) - np.searchsorted(hs, hs, side="left")
    flow = segs["flow"].to_numpy(dtype=float)
    da, db = xyz[a, 2], xyz[b, 2]
    return dict(
        meta=meta, h=h, occurrence=occurrence,
        depth=np.column_stack([np.where(swap, db, da), np.where(swap, da, db)]),
        mid=0.5 * (xyz[a, :2] + xyz[b, :2]), length=np.linalg.norm(xyz[a] - xyz[b], axis=1),
        radius=segs["radius"].to_numpy(dtype=float), flow=np.where(swap, -flow, flow),
        kind=segs["kind"].to_numpy().astype(np.int64), bed=segs["bed"].to_numpy().astype(np.int64), role=segs["role"].to_numpy().astype(np.int64),
    )


def outline_area(meta: dict) -> float | None:
    table = meta.get("avascular_zone_outline_deg_mm")
    if table is None:
        return None
    t = np.asarray(table, dtype=float)
    order = np.argsort(t[:, 0] % 360.0)
    th, r = np.radians(t[order, 0]), t[order, 1]
    x, y = r * np.cos(th), r * np.sin(th)
    return float(0.5 * abs(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1))))


def compare(design: str, base: str, variant: str, mode: str) -> dict:
    A = keyed(HERE / design / "networks" / base)
    B = keyed(HERE / design / "networks" / variant)
    (cx, cy), side = A["meta"]["field"]["centre"], float(A["meta"]["field"]["side"])
    half = side / 2
    order_b = np.lexsort((B["occurrence"], B["h"]))
    hb, ob = B["h"][order_b], B["occurrence"][order_b]
    pos = np.searchsorted(hb, A["h"], side="left") + A["occurrence"]
    ok = pos < len(hb)
    found = np.zeros(len(A["h"]), bool)
    found[ok] = (hb[pos[ok]] == A["h"][ok]) & (ob[pos[ok]] == A["occurrence"][ok])
    partner = np.where(found, order_b[np.minimum(pos, len(hb) - 1)], 0)
    matched_b = np.zeros(len(B["h"]), bool)
    matched_b[partner[found]] = True
    depth_same = found & (np.abs(A["depth"] - B["depth"][partner]).max(axis=1) <= 1e-6)
    depth_shift = np.where(found, np.abs(A["depth"] - B["depth"][partner]).max(axis=1), np.nan)
    lumen_rel = np.abs(A["radius"] - B["radius"][partner]) / A["radius"]
    fa, fb = np.nan_to_num(A["flow"]), np.nan_to_num(B["flow"][partner])
    flow_rel = np.abs(fa - fb) / np.maximum(np.maximum(np.abs(fa), np.abs(fb)), 1e-300)

    def in_field(mid: np.ndarray) -> np.ndarray:
        return (np.abs(mid[:, 0] - cx) <= half) & (np.abs(mid[:, 1] - cy) <= half)

    if mode == "faz":
        da, db_ = np.hypot(A["mid"][:, 0], A["mid"][:, 1]), np.hypot(B["mid"][:, 0], B["mid"][:, 1])
        edges = [0.0, 0.5, 0.8, 1.2, 1.5, 9.0]
        labels = ["0 to 0.5 mm from the fovea", "0.5 to 0.8", "0.8 to 1.2", "1.2 to 1.5", "beyond 1.5 (the corners)"]
    elif mode == "lesion":
        da = np.hypot(A["mid"][:, 0] - LESION[0], A["mid"][:, 1] - LESION[1]) - LESION[2]
        db_ = np.hypot(B["mid"][:, 0] - LESION[0], B["mid"][:, 1] - LESION[1]) - LESION[2]
        edges = [-9.0, 0.0, 0.1, 0.3, 0.6, 9.0]
        labels = ["inside the disc", "0 to 0.1 mm outside it", "0.1 to 0.3", "0.3 to 0.6", "beyond 0.6"]
    else:
        da, db_ = np.zeros(len(A["h"])), np.zeros(len(B["h"]))
        edges, labels = [-1.0, 1.0], ["the whole field"]
    fa_in, fb_in = in_field(A["mid"]), in_field(B["mid"])
    rows = []
    for lo, hi, label in zip(edges[:-1], edges[1:], labels):
        m = fa_in & (da >= lo) & (da < hi)
        mb = fb_in & (db_ >= lo) & (db_ < hi)
        n = int(m.sum())
        if n == 0 and mb.sum() == 0:
            continue
        f = m & found
        cap_a, cap_b = m & (A["kind"] == 3), mb & (B["kind"] == 3)
        rows.append(dict(
            where=label,
            segments_before=n,
            segments_after=int(mb.sum()),
            capillary_length_before_mm=float(A["length"][cap_a].sum()),
            capillary_length_after_mm=float(B["length"][cap_b].sum()),
            capillary_length_after_by_bed_mm={int(k): float(B["length"][cap_b & (B["bed"] == k)].sum()) for k in np.unique(B["bed"][cap_b])},
            capillary_length_before_by_bed_mm={int(k): float(A["length"][cap_a & (A["bed"] == k)].sum()) for k in np.unique(A["bed"][cap_a])},
            not_capillary_length_after_mm=float(B["length"][mb & (B["kind"] != 3)].sum()),
            drawn_length_after_mm=float(B["length"][mb & (B["role"] == 0)].sum()),
            kept_in_place_share=float(f.sum() / max(n, 1)),
            new_segments_after=int((mb & ~matched_b).sum()),
            of_the_kept=dict(
                same_depth_share=float((f & depth_same).sum() / max(f.sum(), 1)),
                largest_depth_shift_um=float(1000 * np.nanmax(depth_shift[f])) if f.any() else None,
                same_lumen_share=float((f & (lumen_rel <= 1e-9)).sum() / max(f.sum(), 1)),
                lumen_within_1_percent_share=float((f & (lumen_rel <= 0.01)).sum() / max(f.sum(), 1)),
                same_kind_and_bed_share=float((f & (A["kind"] == B["kind"][partner]) & (A["bed"] == B["bed"][partner])).sum() / max(f.sum(), 1)),
                flow_within_2_percent_share=float((f & (flow_rel <= 0.02)).sum() / max(f.sum(), 1)),
                flow_within_10_percent_share=float((f & (flow_rel <= 0.10)).sum() / max(f.sum(), 1)),
            ),
        ))
    return dict(design=design, base=base, variant=variant, mode=mode, zone_area_before_mm2=outline_area(A["meta"]), zone_area_after_mm2=outline_area(B["meta"]), rows=rows)


if __name__ == "__main__":
    design, base, variant, mode = sys.argv[1:5]
    result = compare(design, base, variant, mode)
    (HERE / design / "logs" / f"{variant}.reach.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    print(json.dumps(result, indent=1, default=float))

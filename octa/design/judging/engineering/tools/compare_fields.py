"""Two networks of one eye: what share of the segments of the first is in the second, identical
in position, lumen and flow?

    python compare_fields.py DESIGN NAME_A NAME_B [LABEL]

Used for two things: the same call twice (every segment must match) and a small field against
the same tissue in a larger field. A segment is matched by its two ends (x, y, depth), each
rounded to a nanometre; of the matched segments the largest difference of a coordinate, of the
lumen and of the flow says whether they are identical to the last digit or only close.
Regions: the field of A proper, the field shrunk by 0.2 and by 0.5 mm, and the margin of A.
Writes <design>/logs/LABEL.fields.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import interchange as ix

HERE = Path(__file__).resolve().parent.parent
MASK = np.uint64(0xFFFFFFFFFFFFFFFF)


def _mix(x: np.ndarray) -> np.ndarray:
    with np.errstate(over="ignore"):
        x = x + np.uint64(0x9E3779B97F4A7C15)
        x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        return x ^ (x >> np.uint64(31))


def keyed(prefix: Path) -> dict:
    nodes, segs, meta = ix.load(prefix)
    xyz = nodes[["x", "y", "depth"]].to_numpy(dtype=float)
    a, b = segs["a"].to_numpy(), segs["b"].to_numpy()
    q = np.round(xyz * 1e6).astype(np.int64)
    ea, eb = q[a], q[b]
    swap = np.zeros(len(a), bool)
    for column in (2, 1, 0):
        differ = ea[:, column] != eb[:, column]
        swap = np.where(differ, ea[:, column] > eb[:, column], swap)
    first = np.where(swap[:, None], eb, ea)
    second = np.where(swap[:, None], ea, eb)
    h = np.zeros(len(a), dtype=np.uint64)
    for column in range(3):
        h = _mix(h ^ _mix(first[:, column].view(np.uint64)))
    for column in range(3):
        h = _mix(h ^ _mix(second[:, column].view(np.uint64)))
    order = np.argsort(h, kind="stable")
    hs = h[order]
    start = np.searchsorted(hs, hs, side="left")
    occurrence = np.empty(len(a), dtype=np.int64)
    occurrence[order] = np.arange(len(a)) - start
    flow = segs["flow"].to_numpy(dtype=float)
    return dict(
        meta=meta, h=h, occurrence=occurrence, swap=swap,
        pa=np.where(swap[:, None], xyz[b], xyz[a]), pb=np.where(swap[:, None], xyz[a], xyz[b]),
        mid=0.5 * (xyz[a, :2] + xyz[b, :2]),
        length=np.linalg.norm(xyz[a] - xyz[b], axis=1),
        radius=segs["radius"].to_numpy(dtype=float),
        flow=np.where(swap, -flow, flow),
        kind=segs["kind"].to_numpy().astype(np.int64), bed=segs["bed"].to_numpy().astype(np.int64),
    )


def compare(design: str, name_a: str, name_b: str) -> dict:
    A = keyed(HERE / design / "networks" / name_a)
    B = keyed(HERE / design / "networks" / name_b)
    (cx, cy), side = A["meta"]["field"]["centre"], float(A["meta"]["field"]["side"])
    (bx, by), bside = B["meta"]["field"]["centre"], float(B["meta"]["field"]["side"])

    # match by (hash, occurrence)
    key_a = np.rec.fromarrays([A["h"], A["occurrence"]])
    key_b = np.rec.fromarrays([B["h"], B["occurrence"]])
    order_b = np.argsort(key_b, order=("f0", "f1"))
    sorted_b = key_b[order_b]
    pos = np.searchsorted(sorted_b["f0"].astype(np.uint64) , A["h"], side="left") + A["occurrence"]
    pos_ok = pos < len(sorted_b)
    found = np.zeros(len(A["h"]), bool)
    found[pos_ok] = (sorted_b["f0"][pos[pos_ok]] == A["h"][pos_ok]) & (sorted_b["f1"][pos[pos_ok]] == A["occurrence"][pos_ok])
    partner = np.full(len(A["h"]), -1, dtype=np.int64)
    partner[found] = order_b[pos[found]]
    matched_b = np.zeros(len(B["h"]), bool)
    matched_b[partner[found]] = True

    j = np.maximum(partner, 0)
    place = np.maximum(np.abs(A["pa"] - B["pa"][j]).max(axis=1), np.abs(A["pb"] - B["pb"][j]).max(axis=1))
    lumen_abs = np.abs(A["radius"] - B["radius"][j])
    lumen_rel = lumen_abs / np.maximum(A["radius"], 1e-30)
    fa, fb = A["flow"], B["flow"][j]
    both_nan = ~np.isfinite(fa) & ~np.isfinite(fb)
    one_nan = np.isfinite(fa) != np.isfinite(fb)
    flow_abs = np.where(both_nan, 0.0, np.abs(np.nan_to_num(fa) - np.nan_to_num(fb)))
    scale = np.maximum(np.maximum(np.abs(np.nan_to_num(fa)), np.abs(np.nan_to_num(fb))), 1e-300)
    flow_rel = np.where(both_nan, 0.0, np.where(one_nan, np.inf, flow_abs / scale))
    same_label = (A["kind"] == B["kind"][j]) & (A["bed"] == B["bed"][j])

    def region_of(mid: np.ndarray, centre: tuple[float, float], half_lo: float, half_hi: float) -> np.ndarray:
        d = np.maximum(np.abs(mid[:, 0] - centre[0]), np.abs(mid[:, 1] - centre[1]))
        return (d >= half_lo) & (d < half_hi)

    # tissue that lies in the field proper of both
    b_half_field = bside / 2

    def summary(mask_a: np.ndarray, mask_b: np.ndarray) -> dict:
        n = int(mask_a.sum())
        if n == 0:
            return dict(segments=0)
        f = found & mask_a
        total_len = float(A["length"][mask_a].sum())

        def share(m: np.ndarray) -> float:
            return float(m.sum() / n)

        exact_place = f & (place == 0.0)
        exact_lumen = exact_place & (lumen_abs == 0.0) & same_label
        exact_flow = exact_lumen & (flow_abs == 0.0)
        capillary = mask_a & (A["kind"] == 3)
        rel = flow_rel[f & capillary]
        rel = rel[np.isfinite(rel)]
        return dict(
            segments=n,
            segments_of_b_in_the_region=int(mask_b.sum()),
            of_b_without_a_partner=int((mask_b & ~matched_b).sum()),
            matched_by_place_to_a_nanometre_share=share(f),
            matched_length_share=float(A["length"][f].sum() / max(total_len, 1e-12)),
            identical_place_to_the_last_digit_share=share(exact_place),
            identical_place_and_lumen_share=share(exact_lumen),
            identical_place_lumen_and_flow_share=share(exact_flow),
            close=dict(
                place_within_1e_9_mm_share=share(f & (place <= 1e-9)),
                lumen_within_1e_9_relative_share=share(f & (lumen_rel <= 1e-9) & same_label),
                lumen_within_1_percent_share=share(f & (lumen_rel <= 0.01) & same_label),
                flow_within_1e_9_relative_share=share(f & (flow_rel <= 1e-9)),
                flow_within_1e_6_relative_share=share(f & (flow_rel <= 1e-6)),
                flow_within_2_percent_share=share(f & (flow_rel <= 0.02)),
                flow_within_10_percent_share=share(f & (flow_rel <= 0.10)),
                flow_within_30_percent_share=share(f & (flow_rel <= 0.30)),
            ),
            together=dict(
                place_1nm_lumen_1e_9_flow_1e_9_share=share(f & (lumen_rel <= 1e-9) & same_label & (flow_rel <= 1e-9)),
                place_1nm_lumen_1e_9_flow_2_percent_share=share(f & (lumen_rel <= 1e-9) & same_label & (flow_rel <= 0.02)),
                place_1nm_lumen_1_percent_flow_2_percent_share=share(f & (lumen_rel <= 0.01) & same_label & (flow_rel <= 0.02)),
                place_1nm_lumen_1_percent_flow_10_percent_share=share(f & (lumen_rel <= 0.01) & same_label & (flow_rel <= 0.10)),
            ),
            other_kind_or_bed=int((f & ~same_label).sum()),
            largest_place_difference_mm=float(place[f].max()) if f.any() else None,
            largest_lumen_difference_relative=float(lumen_rel[f].max()) if f.any() else None,
            capillary_flow_relative_difference=dict(zip(("median", "p90", "p99"), (float(v) for v in np.percentile(rel, [50, 90, 99])))) if len(rel) else None,
            unmatched_by_kind={int(k): int((mask_a & ~found & (A["kind"] == k)).sum()) for k in np.unique(A["kind"][mask_a & ~found])},
            unmatched_by_bed={int(k): int((mask_a & ~found & (A["bed"] == k)).sum()) for k in np.unique(A["bed"][mask_a & ~found])},
        )

    half = side / 2
    limit_b = min(half, b_half_field)  # only tissue inside the field proper of B counts
    out = dict(design=design, a=name_a, b=name_b, field_a=dict(centre=[cx, cy], side=side), field_b=dict(centre=[bx, by], side=bside))
    in_b_field = region_of(A["mid"], (bx, by), 0.0, b_half_field)
    out["field_proper"] = summary(region_of(A["mid"], (cx, cy), 0.0, half) & in_b_field, region_of(B["mid"], (cx, cy), 0.0, half) & region_of(B["mid"], (bx, by), 0.0, b_half_field))
    for inset in (0.2, 0.5):
        out[f"field_shrunk_by_{inset}"] = summary(region_of(A["mid"], (cx, cy), 0.0, half - inset) & in_b_field, region_of(B["mid"], (cx, cy), 0.0, half - inset))
    out["margin_of_a"] = summary(region_of(A["mid"], (cx, cy), half, 1e9) & in_b_field, np.zeros(len(B["h"]), bool))
    out["everything_in_a"] = summary(np.ones(len(A["h"]), bool), np.ones(len(B["h"]), bool))
    return out


if __name__ == "__main__":
    design, name_a, name_b = sys.argv[1:4]
    label = sys.argv[4] if len(sys.argv) > 4 else f"{name_a}__{name_b}"
    result = compare(design, name_a, name_b)
    (HERE / design / "logs" / f"{label}.fields.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    print(json.dumps(result, indent=1, default=float))

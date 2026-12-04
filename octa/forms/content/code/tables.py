"""The tables of content_answer.md, from the rows (numbers only) -> out/answer_tables.md

    run.sh tables.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as K  # noqa: E402
from analyse import GRID, beside, rows_of  # noqa: E402

A = "D17 fitted"


def mean_se(values: list) -> tuple[float, float]:
    v = np.array([x for x in values if x is not None and np.isfinite(x)], dtype=float)
    return (float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))) if len(v) > 1 else (float("nan"), float("nan"))


def main() -> None:
    reg = rows_of(K.OUT / "regions.jsonl")
    net = rows_of(K.OUT / "networks.jsonl")
    keys = beside(reg)
    out = []

    def render(case: str, inst: str, floor: str = "export", kind: str = "hand_w") -> list[dict]:
        return [r for r in reg if r["role"] == "render" and r["kind"] == kind and r["case"] == case and r["instrument"] == inst and r["floor"] == floor and r["rep"] == 0 and r["key"] in keys]

    real = [r for r in reg if r["role"] == "real" and r["key"] in keys]
    # ---- table 1: the curve of the regions
    cols = [("real pictures", real)] + [(f"hand layout, {i}", render("base", i)) for i in K.INSTRUMENT] + [(f"{name} ({A})", render(case, A)) for case, name in (("less25", "-25 %"), ("less10", "-10 %"), ("add10", "+10 %"), ("add25", "+25 %"), ("add50", "+50 %"), ("add100", "+100 %"))]
    out += ["#### Table 1. The curve: mm/mm2 of centre line at least c W bright; mean of the 24 regions beside the fovea (real: mean and standard error)", "",
            "| c | " + " | ".join(name for name, _ in cols) + " |", "|---|" + "---|" * len(cols)]  # fmt: skip
    line = ["line in the layout"] + ["" if name == "real pictures" else f"{np.mean([r['line_mm'] for r in rows]):.1f}" for name, rows in cols]
    out.append("| " + " | ".join(line) + " |")
    for cut, key in zip(K.CUTS, K.KEYS):
        cells = []
        for name, rows in cols:
            m, se = mean_se([r[key] for r in rows])
            cells.append(f"{m:.1f} ({se:.1f})" if name == "real pictures" else f"{m:.1f}")
        out.append(f"| {cut:.2f} | " + " | ".join(cells) + " |")
    out.append("")
    # ---- table 2: the networks (a: four eyes; b: eyes 6001 and 6002, further thinning and the family without the nerve-fibre bed)
    names = {"as_is": "as built", "no_nfl": "no nerve-fibre bed", "as_is_slab62": "as built, slab to 62 um", "as_is_slab130": "as built, slab to 130 um",
             "as_is@flat": "as built", "thin25@flat": "thinned to 25", "thin20@flat": "thinned to 20"}
    label = lambda v: names.get(v, v.replace("thin", "thinned to ").replace("_no_nfl", ", no nerve-fibre bed"))  # noqa: E731
    groups = (("2a", "four eyes, 16 regions", ("as_is", "no_nfl", "thin30", "thin25", "thin20"), ("6001", "6002", "6003", "6004")),
              ("2b", "eyes 6001 and 6002 only, 8 regions", ("as_is", "thin20", "thin15", "thin10", "no_nfl", "thin30_no_nfl", "thin25_no_nfl", "thin20_no_nfl", "thin15_no_nfl", "thin10_no_nfl"), ("6001", "6002")),
              ("2c", "eyes 6001 and 6002 only, 8 regions: other lower borders of the slab", ("as_is", "as_is_slab62", "as_is_slab130"), ("6001", "6002")),
              ("2d", "four eyes, 16 regions, under the export's floor WITHOUT its growth with the tissue (the column of the hand layouts is under the export's floor as it is)", ("as_is@flat", "thin25@flat", "thin20@flat"), ("6001", "6002", "6003", "6004")))  # fmt: skip
    for tag, what, variants, eyes in groups:
        for inst in K.INSTRUMENT:
            sel = {v: [r for r in net if r["variant"] == v and r["instrument"] == inst and r["eye"] in eyes] for v in variants}
            sel = {v: rows for v, rows in sel.items() if rows}
            if len(sel) < 2:
                continue
            out += [f"#### Table {tag} ({inst}). Regions of the networks, {what}: what they hold and what the picture shows (in brackets: difference to the real regions over its standard error)", "",
                    "| | real pictures (24) | hand layouts rendered (24) | " + " | ".join(label(v) for v in sel) + " |", "|---|---|---|" + "---|" * len(sel)]  # fmt: skip
            hand_rows = render("base", inst)
            for name, key in (("everything in the slab, projected (mm/mm2)", "all"), ("superficial capillaries, projected", "superficial_capillaries"), ("the same in three dimensions", "superficial_capillaries_3d"), ("nerve-fibre capillaries", "nerve_fibre_capillaries"), ("drawn vessels", "drawn_vessels")):
                first = f"{np.mean([r['line_mm'] for r in hand_rows]):.1f}" if key == "all" else ""
                out.append(f"| {name} | | {first} | " + " | ".join(f"{np.mean([r['held'][key] for r in rows]):.1f}" for rows in sel.values()) + " |")
            for name, key, d in [(f"L({c:.2f})", k, 1) for c, k in zip(K.CUTS, K.KEYS) if round(c * 100) % 10 == 0] + [("tracer's length (0.25 W)", "tracer_mm", 1), ("free ends of the tracer's lines per mm", "tracer_ends_per_mm", 1), ("floor level (W)", "floor_level", 3), ("floor grain (W)", "floor_grain", 3)]:
                m_real, se_real = mean_se([r[key] for r in real])
                m_hand, _ = mean_se([r[key] for r in hand_rows])
                cells = []
                for rows in sel.values():
                    m, se = mean_se([r[key] for r in rows])
                    cells.append(f"{m:.{d}f} ({(m - m_real) / np.hypot(se, se_real):+.1f})")
                out.append(f"| {name} | {m_real:.{d}f} | {m_hand:.{d}f} | " + " | ".join(cells) + " |")
            out.append("")
    # ---- table 3: the tracer
    cols = [("real pictures", real)] + [(f"hand layout, {i}", render("base", i)) for i in K.INSTRUMENT] + [(f"{name} ({A})", render(case, A)) for case, name in (("less25", "-25 %"), ("add10", "+10 %"), ("add25", "+25 %"), ("add50", "+50 %"), ("add100", "+100 %"))]
    out += ["#### Table 3. The tracer (cut 0.25 W) on real pictures and on renderings, held against the skeleton of the hand tracing; mean of the 24 regions (real: mean and standard error)", "",
            "| | " + " | ".join(name for name, _ in cols) + " |", "|---|" + "---|" * len(cols)]  # fmt: skip
    for name, key, d in (("length found (mm/mm2)", "tracer_mm", 1), ("recall of the hand's lines at 1 px", "recall_1px", 3), ("recall at 2 px", "recall_2px", 3), ("precision at 1 px", "precision_1px", 3), ("precision at 2 px", "precision_2px", 3),
                         ("hand's lines without a tracer line within 1.5 px (mm/mm2)", "hand_only_mm", 2), ("tracer's lines more than 1.5 px from every hand line (mm/mm2)", "tracer_only_mm", 2),
                         ("pixels over 0.25 W among those more than 2.5 px from every hand line", "share_away_over_0.25", 3), ("floor level (W)", "floor_level", 3), ("floor grain (W)", "floor_grain", 3)):  # fmt: skip
        cells = []
        for cname, rows in cols:
            m, se = mean_se([r[key] for r in rows])
            cells.append(f"{m:.{d}f} ({se:.{d}f})" if cname == "real pictures" else f"{m:.{d}f}")
        out.append(f"| {name} | " + " | ".join(cells) + " |")
    out.append("")
    (K.OUT / "answer_tables.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()

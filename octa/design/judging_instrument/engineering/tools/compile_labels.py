"""Policy labels of both prototypes beside the public labels (markdown on stdout).

    python -I -B compile_labels.py PUBLIC.json POLICY_DIR
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def cell(summary: dict, key: str, digits: int = 3) -> str:
    v = summary.get(key)
    if not v:
        return "-"
    return f"{v['median']:.{digits}g} ({v['q1']:.{digits}g} to {v['q3']:.{digits}g})"


def main() -> None:
    public = json.load(open(sys.argv[1]))
    folder = Path(sys.argv[2])
    protos = {p: json.load(open(folder / f"policy_{p}.json")) for p in ("physics", "export") if (folder / f"policy_{p}.json").exists()}
    rows = [
        ("Giarratano: every visible vessel (91 px regions)", "giarratano_all", "giarratano", ("fraction", "length_mm_per_mm2", "width_px")),
        ("OCTA-500 3 mm: large vessels", "octa500_3m_large", "octa500_large", ("fraction", "length_mm_per_mm2", "width_px")),
        ("ROSE-1 superficial: thick", "rose1_svc_thick", "rose_thick", ("fraction", "length_mm_per_mm2", "width_px")),
        ("ROSE-1 superficial: thin (lines)", "rose1_svc_thin", "rose_thin", ("fraction", "length_mm_per_mm2")),
        ("the same with the wide vessels' centre lines joined", "rose1_svc_thin", "rose_thin_with_wide_centre_lines", ("fraction", "length_mm_per_mm2")),
        ("ROSE-1 superficial: gt = thick or thin", "rose1_svc_gt", "rose_gt", ("fraction",)),
        ("ROSE-1 deep: lines round the zone", "rose1_dvc_gt", "rose_deep", ("fraction", "length_mm_per_mm2")),
    ]
    names = {"fraction": "pixel fraction", "length_mm_per_mm2": "length mm/mm2", "width_px": "stroke width px"}
    print("| label | measure | public label | " + " | ".join(protos) + " |")
    print("|---|---|---|" + "---|" * len(protos))
    for title, public_key, proto_key, measures in rows:
        for m in measures:
            print(f"| {title} | {names[m]} | {cell(public[public_key], m)} | " + " | ".join(cell(protos[p].get(proto_key, {}), m) for p in protos) + " |")
    print()
    print("| | public (ROSE-1) | " + " | ".join(protos) + " |")
    print("|---|---|" + "---|" * len(protos))
    print("| share of the thin label inside the thick label | " + cell(public["rose1_svc_thin_against_thick"], "share_of_thin_inside_thick") + " | " + " | ".join(cell(protos[p]["rose_thin_against_thick"], "share_of_thin_inside_thick") for p in protos) + " |")
    for q in ("radius_px_p5", "radius_px_p50", "radius_px_p95"):
        print(f"| deep label, distance from the picture centre, {q[-3:]} (px) | " + cell(public["rose1_dvc_ring"], q) + " | " + " | ".join(cell(protos[p]["rose_deep_ring"], q) for p in protos) + " |")
    for p in protos:
        b = protos[p]["bytes"]
        print(f"\n{p}: all labels of one 3 mm scene: {b.get('all_labels_first_scene_arrays')} arrays, {b['all_labels_first_scene_raw'] / 1e6:.1f} MB raw, {b['all_labels_first_scene_npz_compressed'] / 1e6:.2f} MB as compressed npz; pictures as PNG {b['pictures_png']}; policy labels as PNG {b['policy_labels_png']}")


if __name__ == "__main__":
    main()

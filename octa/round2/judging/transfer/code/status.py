"""One line per set and test from results.json (for a quick look; reads only).  python -I status.py [test ...]"""
import json
import sys
from pathlib import Path

doc = json.loads((Path(__file__).resolve().parents[1] / "results.json").read_text())
f = lambda v: "/".join(f"{x:.3f}" for x in v) if v else "-"
for test in sys.argv[1:] or ["octa500_3m", "rose1_svc", "giarratano"]:
    t = doc["tests"][test]
    print(f"== {test}: filter {t['filter']['whole']:.3f} (val {t['filter']['validation_part']:.3f}); written {doc['written']}")
    for tag in t["order"]:
        r = t["sets"][tag]
        a = r.get("against", {})
        print(f"  {tag:30s} s{','.join(map(str, r['seeds']))} own {f(r['own'])} thr {'/'.join(map(str, r['thresholds']))} marks {f(r['marks_real'])} ownpic {f(r.get('marks_own_pictures'))} "
              f"graders {f(r.get('graders'))} best {f(r.get('best'))} | vs filter(val) {100 * a['filter_validation_part_own']:+.1f}/{100 * a['filter_validation_part_graders']:+.1f}" if a and a.get('filter_validation_part_graders') is not None else
              f"  {tag:30s} s{','.join(map(str, r['seeds']))} own {f(r['own'])} thr {'/'.join(map(str, r['thresholds']))} marks {f(r['marks_real'])} graders {f(r.get('graders'))} best {f(r.get('best'))}")
d = doc["tests"]["rose1_dvc"]
if "rose1_dvc" in (sys.argv[1:] or ["rose1_dvc"]):
    print(f"== rose1_dvc: filter {d['filter']['whole']:.3f} (val {d['filter']['validation_part']:.3f})")
    for tag in d["order"]:
        r = d["sets"][tag]
        print(f"  {tag:30s} own {r['own']:.3f} thr {r['threshold']} marks {r['marks_real']:.3f} zone {r['marks_in_zone']:.3f} rec {r['cl_recall']:.3f} prec {r['cl_precision']:.3f} "
              + (f"max out {r['largest_output_on_real']:.3f} best {r['best_tried']['cl_f1']:.3f}@{r['best_tried']['threshold']} graders {r['graders']['cl_f1']:.3f}" if r["read_again"] else ""))

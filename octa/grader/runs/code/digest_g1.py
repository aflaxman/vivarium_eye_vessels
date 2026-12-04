"""A short digest of out/results.json for the log: per test the rows of this stage beside the old label and the bar.

    python -I digest_g1.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"


def ps(v) -> str:
    v = [x for x in (v or []) if x is not None]
    return "-" if not v else "/".join(f"{x:.3f}" for x in v)


def d(p, key) -> str:
    x = p.get(key) if p else None
    if not x:
        return "-"
    return f"{100 * x['mean']:+.1f}" + ("" if x.get("n", 1) == 1 else f" [{100 * x['min']:+.1f},{100 * x['max']:+.1f}]")


def main() -> None:
    doc = json.loads((OUT / "results.json").read_text())
    q = doc["queue"]
    print(f"{doc['written']}: {q['with_a_record']} of {q['planned']} records, {q['read_again']} read again; failed {q['failed']}; gave way {q['gave_way']}; "
          f"beside another PyTorch process {q['beside_another_pytorch_process']}; wall {q['wall_min']} min")
    for test, t in doc["tests"].items():
        f = t["filter"]
        print(f"\n== {test}: filter {f['whole']:.3f} / val {f['validation_part']:.3f}; " + "; ".join(f"{b} own {ps(r['own'])} gr {ps(r.get('graders'))}" for b, r in t["bar"].items() if r))
        for tag in t["order"]:
            r = t["sets"].get(tag)
            if not r:
                continue
            print(f"  {tag:30s} s{r['seeds']} thr {r['thresholds']} own {ps(r['own'])} | graders {ps(r.get('graders'))} | val own {ps(r['own_validation_part'])} gr {ps(r.get('graders_validation_part'))} "
                  f"| marks {ps(r['marks_real'])} (graders {r['graders_mark']:.3f}) | own pictures {ps(r.get('marks_own_pictures'))} (label {ps(r.get('label_on_own_pictures'))})"
                  + (f" | best {ps(r.get('best'))} at {ps(r.get('best_threshold'))}" if r.get("best") else ""))
        for new, p in t["new_minus_old"].items():
            if p:
                print(f"  NEW-OLD {new} - {p['b']}: own {d(p, 'own')} | equal {d(p, 'equal_marked_fraction')} | graders {d(p, 'graders')} | val own {d(p, 'own_validation_part')} gr {d(p, 'graders_validation_part')} "
                      f"| spread own {p.get('spread_own')} gr {p.get('spread_graders')} | {p['carried']}")
        for p in t["more_pairs"]:
            print(f"  PAIR {p['what']}: own {d(p, 'own')} | graders {d(p, 'graders')} | val own {d(p, 'own_validation_part')} gr {d(p, 'graders_validation_part')} | {p['carried']}")
        for tag, mk in t["marks"].items():
            o, g = mk["own_mean"], mk["graders_mean"]
            extra = ""
            if test == "rose1_svc":
                extra = (f" | thick missed {o['thick_missed']:.3f} lines missed {o['lines_off_thick_missed']:.3f} | marks thick/lines/else {o['marks_on_thick']:.3f}/{o['marks_at_lines_off_thick']:.3f}/{o['marks_elsewhere']:.3f}"
                         f" | border marked {o['border_marked']:.3f} (label {o['border_label']:.3f}) outside {o['border_outside']:.3f}; inside {o['inside_marked']:.3f} ({o['inside_label']:.3f}) outside {o['inside_outside']:.3f}")
            if test == "rose1_dvc":
                extra = f" | cl-rec {o['cl_recall']:.3f} cl-prec {o['cl_precision']:.3f} in zone {o['marks_in_zone']:.3f} || graders: rec {g['cl_recall']:.3f} prec {g['cl_precision']:.3f} in zone {g['marks_in_zone']:.3f}"
            print(f"  MARKS {tag:28s} own: marked {o['marked']:.3f} missed {o['missed']:.3f} outside {o['outside']:.3f} far-out {o['far_outside']:.3f} far-missed {o['far_missed']:.3f}"
                  f" || graders: missed {g['missed']:.3f} outside {g['outside']:.3f} far-out {g['far_outside']:.3f} far-missed {g['far_missed']:.3f}{extra}")


if __name__ == "__main__":
    main()

"""The result rows of results.json as a flat list (test set, method, Dice, clDice, note), for a summary."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

doc = json.loads((paths.EVAL / "results.json").read_text())


def ms(s: dict | None) -> str:
    return "-" if s is None else f"{s['mean']:.3f} +- {s['sd']:.3f}"


rows = []
for group in ("main", "octa500"):
    for test, block in doc[group].items():
        for r in block["rows"] + block.get("extra_rows", []):
            s = r["scores"]
            how = "" if r["stage"] == "filter" else f"{r['steps']} steps, seeds {', '.join(map(str, r['seeds']))}; "
            note = f"{how}{r['spread']} ({r['n']} test images); cl-F1@3 {ms(s.get('cl_f1'))}; predicted/labelled fraction {s['pred_fraction']['mean']:.3f}/{s['label_fraction']['mean']:.3f}"
            if test == "rose1_dvc":
                note = (f"primary cl-F1@3 {ms(s.get('cl_f1'))}; cl-rec@3 {s['cl_recall']['mean']:.3f}; cl-prec@3 {s['cl_precision']['mean']:.3f}; in zone cl-F1@3 "
                        f"{s['zone_cl_f1']['mean']:.3f}; ROSE-code Dice {s['dice_rose_tol']['mean']:.3f}; predicted/labelled fraction "
                        f"{s['pred_fraction']['mean']:.3f}/{s['label_fraction']['mean']:.3f}; Dice is against 3 px strokes; sd over {r['n']} test images")
            if r.get("extra"):
                note += "; not a planned row: made after the planned row had been seen, not used in the comparisons"
            if group == "octa500":
                note += "; OCTA-500 table (provisional copy)"
            rows.append({"test_set": test, "method": r["method"], "dice": ms(s.get("dice")), "cldice": ms(s.get("cldice")), "note": note})
        by = {(f["k"], f["init"]): f for f in block["few_labels"]}
        gains = {(g["k"], g["init"]): g for g in block["few_label_gains"]}
        for k, init in sorted({(k, i) for k, i in by if i != "scratch"}, key=lambda ki: (ki[1] != "kreitner", ki[1], ki[0])):
            a, b, g = by.get((k, "scratch")), by.get((k, init)), gains.get((k, init))
            if not a or not b:
                continue
            p = block["primary"]
            what = "the earlier simulator" if init == "kreitner" else ("the NULL SET (no anatomy)" if b["role"] == "null" else f"'{init}'")
            note = f"sd over {a['n']} draws; pre-trained minus scratch on the same draws: Dice {g['gain']['dice']['mean']:+.3f} +- {g['gain']['dice']['sd']:.3f}, clDice {g['gain']['cldice']['mean']:+.3f} +- {g['gain']['cldice']['sd']:.3f}"
            if test == "rose1_dvc":
                note += f"; primary cl-F1@3: scratch {ms(a['scores']['cl_f1'])}, pre-trained {ms(b['scores']['cl_f1'])}, difference {g['gain']['cl_f1']['mean']:+.3f} +- {g['gain']['cl_f1']['sd']:.3f}"
            if group == "octa500":
                note += "; OCTA-500 table (provisional copy)"
            rows.append({"test_set": test, "method": f"unet, {k} real image{'s' if k > 1 else ''}: from scratch | after pre-training on {what}",
                         "dice": f"{ms(a['scores']['dice'])} | {ms(b['scores']['dice'])}", "cldice": f"{ms(a['scores']['cldice'])} | {ms(b['scores']['cldice'])}", "note": note})
print(json.dumps(rows, indent=1))

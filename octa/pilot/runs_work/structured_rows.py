"""The rows of the pilot's table as short strings, from pilot/results.json (for the structured answer of this run)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tables as tb

doc = tb.load()
NAMES = {"octa500_3m": "OCTA-500 3 mm (large vessels; Dice; 150 development images, 10 of them validation)",
         "rose1_svc": "ROSE-1 superficial (Dice; 30 development images, 5 validation). ROSE-1 row: presets fitted on statistics of all 39 ROSE-1 pictures incl. the 9 test pictures, prototype label constants on all 39 labels",
         "giarratano": "Giarratano (every visible vessel; Dice; 30 development regions, 9 validation)",
         "rose1_dvc": "ROSE-1 deep (cl-F1@3; 30 development images, 5 validation). ROSE-1 row: presets fitted on statistics of all 39 ROSE-1 pictures incl. the 9 test pictures, prototype label constants on all 39 labels; label is the pilot's ring rule"}
rows = []
for test in ("octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"):
    block = doc["tests"][test]
    bar = block["bar"]
    for r in block["rows"]:
        a = r["by_part"]["all"]
        sc = "Dice" if r["primary"] == "dice" else "cl-F1@3"
        if len(r["seeds"]) > 1:
            score = f"{sc} {a['mean']:.3f} mean of seeds {', '.join(map(str, r['seeds']))} ({' / '.join(f'{v:.3f}' for v in a['per_seed'])}; {a['range_between_seeds'] * 100:.1f} points apart); validation part {r['by_part']['val']['mean']:.3f}"
        else:
            score = f"{sc} {a['mean']:.3f}, one training (seed 0), sd over images {a['sd_over_images']:.3f}; validation part {r['by_part']['val']['mean']:.3f}"
        s = r["scores"]
        frac = f"{s['pred_fraction']['mean']:.3f} marked / {s['label_fraction']['mean']:.3f} labelled; the set's own label marks {r['sim_label_fraction']:.3f}"
        if test == "rose1_dvc":
            frac += f"; in the zone it marks {s['zone_pred_fraction']['mean']:.3f}; cl-rec@1 {s['cl_recall_t1']['mean']:.3f}"

        def cell(key, name):
            d = r["against"][key]
            b = bar[key]["by_part"]
            return (f"{d['all']['mean']:+.3f} +- {d['all']['sd']:.3f} on the same images (better on {d['all']['a_better_on']} of {d['all']['n']}); validation part {d['val']['mean']:+.3f} "
                    f"(better on {d['val']['a_better_on']} of {d['val']['n']}); {name} {b['all']['mean']:.3f}, validation part {b['val']['mean']:.3f}")

        filt = cell("best_filter", bar["best_filter"]["method"].replace("filter: ", "best filter, ") + " (optimistic on the training part),")
        null = cell("null_set", f"null set ({len(bar['null_set']['seeds'])} seed{'s' if len(bar['null_set']['seeds']) > 1 else ''})")
        earl = cell("earlier_simulator", f"earlier simulator ({len(bar['earlier_simulator']['seeds'])} seed{'s' if len(bar['earlier_simulator']['seeds']) > 1 else ''})")
        if "earlier_simulator_stroke_label" in r["against"]:
            d = r["against"]["earlier_simulator_stroke_label"]["all"]
            earl += f"; against its pictures with a stroke label ({bar['earlier_simulator_stroke_label']['by_part']['all']['mean']:.3f}): {d['mean']:+.3f}"
        rows.append({"set": r["set"], "test": NAMES[test], "score": score, "predicted_against_labelled_fraction": frac, "against_filter": filt, "against_null": null, "against_earlier_simulator": earl})
print(json.dumps(rows, indent=1))

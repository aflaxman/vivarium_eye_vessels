"""The tables of pilot/results.md, written from pilot/results.json (never typed).

    python -I tables.py            # prints every table; write_report.py imports the functions
"""
from __future__ import annotations

import json
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
RESULTS = OCTA / "pilot" / "results.json"

TEST_NAMES = {"octa500_3m": "OCTA-500 3 mm (large vessels)", "rose1_svc": "ROSE-1 superficial (thick vessels and centre lines)",
              "giarratano": "Giarratano (every visible vessel)", "rose1_dvc": "ROSE-1 deep (centre lines at the avascular zone)"}
SCORE_NAMES = {"dice": "Dice", "cl_f1": "cl-F1@3"}
SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
ROSE_NOTE = "instrument presets fitted on statistics of all 39 ROSE-1 pictures of the slab, the 9 test pictures among them; the prototypes' label constants on all 39 labels"


def load() -> dict:
    return json.loads(RESULTS.read_text())


def f3(x: float | None) -> str:
    return "-" if x is None else f"{x:.3f}"


def sg(x: float | None) -> str:
    return "-" if x is None else f"{x:+.3f}"


def cell_part(p: dict) -> str:
    """mean on a part; for several seeds the spread between them in brackets."""
    if p is None:
        return "-"
    if p.get("per_seed") and len(p["per_seed"]) > 1:
        return f"{p['mean']:.3f} ({' / '.join(f'{v:.3f}' for v in p['per_seed'])})"
    return f"{p['mean']:.3f}"


def diff_cell(d: dict | None) -> str:
    if d is None:
        return "-"
    return f"{d['mean']:+.3f} +- {d['sd']:.3f} ({d['a_better_on']} of {d['n']})"


def seeds_cell(seeds: list[int] | None) -> str:
    return "-" if not seeds else ", ".join(str(s) for s in seeds)


def score(row_scores: dict, key: str) -> float | None:
    v = row_scores.get(key)
    return None if v is None else v["mean"]


def bar_rows(block: dict) -> list[tuple[str, dict]]:
    names = {"best_filter": "best filter", "null_set": "NULL SET (no anatomy), U-Net", "earlier_simulator": "earlier simulator, U-Net",
             "earlier_simulator_stroke_label": "earlier simulator's pictures with a stroke label, U-Net"}
    out = []
    for k, name in names.items():
        b = block["bar"].get(k)
        if b:
            if k == "best_filter":
                name = f"best filter ({b['method'].split(': ')[1]}; optimistic on the training part)"
            out.append((name, b))
    return out


def main_table(doc: dict, test: str) -> list[str]:
    block = doc["tests"][test]
    n = block["n_images"]
    primary = SCORE_NAMES[block["primary"]]
    deep = test == "rose1_dvc"
    if deep:
        head = (f"| trained on | seeds | {primary}: whole development part ({n['train'] + n['val']}) | training part ({n['train']}) | validation part ({n['val']}) | cl-rec@3 | cl-prec@3 "
                "| cl-F1@3 in zone | cl-rec@1 | ROSE-code Dice | marked in zone | marked / labelled, whole image | the set's own label marks | threshold |")
    else:
        head = (f"| trained on | seeds | {primary}: whole development part ({n['train'] + n['val']}) | training part ({n['train']}) | validation part ({n['val']}) | clDice | cl-F1@3 "
                "| cl-prec@3 | cl-rec@3 | marked / labelled pixels | the set's own label marks | threshold |")
    lines = [head, "|" + "---|" * (head.count("|") - 1)]

    def tail(scores: dict, own: float | None, thr: str) -> str:
        frac = f"{f3(score(scores, 'pred_fraction'))} / {f3(score(scores, 'label_fraction'))}"
        if deep:
            return (f"{f3(score(scores, 'cl_recall'))} | {f3(score(scores, 'cl_precision'))} | {f3(score(scores, 'zone_cl_f1'))} | {f3(score(scores, 'cl_recall_t1'))} "
                    f"| {f3(score(scores, 'dice_rose_tol'))} | {f3(score(scores, 'zone_pred_fraction'))} | {frac} | {f3(own)} | {thr} |")
        return (f"{f3(score(scores, 'cldice'))} | {f3(score(scores, 'cl_f1'))} | {f3(score(scores, 'cl_precision'))} | {f3(score(scores, 'cl_recall'))} | {frac} | {f3(own)} | {thr} |")

    for name, b in bar_rows(block):
        bp = b["by_part"]
        thr = ", ".join(str(t) for t in b.get("thresholds", [])) or "-"
        lines.append(f"| {name} | {seeds_cell(b.get('seeds'))} | {cell_part(bp['all'])} | {cell_part(bp['train'])} | {cell_part(bp['val'])} | " + tail(b["scores"], b.get("sim_label_fraction"), thr))
    if block.get("all_real_labels_validation_part") is not None:
        cols = head.count("|") - 1
        lines.append(f"| all real training labels, U-Net ({block['all_real_labels_steps']} steps) | 0 | - | - | {block['all_real_labels_validation_part']:.3f} |" + " - |" * (cols - 5))
    for r in block["rows"]:
        bp = r["by_part"]
        thr = ", ".join(str(t) for t in r["thresholds"])
        lines.append(f"| **{r['set']}** | {seeds_cell(r['seeds'])} | {cell_part(bp['all'])} | {cell_part(bp['train'])} | {cell_part(bp['val'])} | " + tail(r["scores"], r["sim_label_fraction"], thr))
    return lines


def difference_table(doc: dict, test: str) -> list[str]:
    block = doc["tests"][test]
    stroke = "earlier_simulator_stroke_label" in block["bar"]
    head = ("| set (mean over its seeds) | minus best filter, whole development part (optimistic for the filter) | minus best filter, validation part (clean) | minus NULL SET "
            "| minus earlier simulator |" + (" minus earlier simulator's pictures with a stroke label |" if stroke else ""))
    lines = [head, "|" + "---|" * (head.count("|") - 1)]
    for r in block["rows"]:
        a = r["against"]
        line = (f"| {r['set']} | {diff_cell(a['best_filter']['all'])} | {diff_cell(a['best_filter']['val'])} | {diff_cell(a['null_set']['all'])} | {diff_cell(a['earlier_simulator']['all'])} |")
        if stroke:
            line += f" {diff_cell(a['earlier_simulator_stroke_label']['all'])} |"
        lines.append(line)
    return lines


def pair_table(doc: dict, factors: list[str] | None = None) -> list[str]:
    head = "| factor | a minus b | test | a / b | difference on the same images, seed by seed | mean over the common seeds | validation part | marks: a / b |"
    lines = [head, "|" + "---|" * (head.count("|") - 1)]
    for d in doc["set_against_set"]:
        if factors and not any(d["factor"].startswith(f) for f in factors):
            continue
        per_seed = "; ".join(f"seed {x['seed']}: {x['mean']:+.3f} +- {x['sd']:.3f} ({x['a_better_on']} of {x['n']})" for x in d["per_seed"])
        m = d["mean_over_common_seeds"]
        lines.append(f"| {d['factor']} | {d['a']} minus {d['b']} | {d['test']} | {d['a_mean']:.3f} / {d['b_mean']:.3f} | {per_seed} | {m['mean']:+.3f} | {m['validation_part']['mean']:+.3f} "
                     f"| {d.get('a_pred_fraction', float('nan')):.3f} / {d.get('b_pred_fraction', float('nan')):.3f} |")
    return lines


def seed_table(doc: dict) -> list[str]:
    lines = ["| trained on | test | primary score of each seed | largest minus smallest | SD between seeds |", "|---|---|---|---|---|"]
    names = {"null_set": "NULL SET", "earlier_simulator": "earlier simulator"}
    for s in doc["seed_spread"]:
        lines.append(f"| {names.get(s['set'], s['set'])} | {s['test']} | {' / '.join(f'{v:.3f}' for v in s['per_seed'])} | {s['range']:.3f} | {s['sd']:.3f} |")
    return lines


def diagnosis_table(doc: dict, test: str) -> list[str]:
    """Label policy or picture: the fractions, the score at other operating points, and where marks and misses lie."""
    dia = doc["diagnosis"]
    primary = doc["tests"][test]["primary"]
    deep = test == "rose1_dvc"
    head = ("| trained on | seed | the set's own label marks | the network marks on real images | the graders mark | " + SCORE_NAMES[primary] + " at its threshold | best over the grid of thresholds "
            "(with real labels: a diagnosis) | Dice when it marks as many pixels as the label | Dice that its marked fraction allows at best | of its centre line: no labelled line within 3 px "
            "| of the labelled lines: no mark within 3 px |")
    lines = [head, "|" + "---|" * (head.count("|") - 1)]
    own = {}
    for r in doc["tests"][test]["rows"]:
        own[r["tag"]] = r["sim_label_fraction"]
    for k in ("null_set", "earlier_simulator", "earlier_simulator_stroke_label"):
        b = doc["tests"][test]["bar"].get(k)
        if b:
            own[{"null_set": "nullcurves", "earlier_simulator": "kreitner", "earlier_simulator_stroke_label": "kreitnerstroke"}[k]] = b.get("sim_label_fraction")
    order = ["nullcurves", "kreitner", "kreitnerstroke"] + [r["tag"] for r in doc["tests"][test]["rows"]]
    names = {"nullcurves": "NULL SET", "kreitner": "earlier simulator", "kreitnerstroke": "earlier simulator's pictures, stroke label"}
    for tag in order:
        for name, d in sorted(dia.items()):
            if d["tag"] != tag or d["test"] != test:
                continue
            s = d["summary"]
            lines.append(
                f"| {names.get(tag, '**' + tag.replace('pilot_', '') + '**')} | {d['seed']} | {f3(own.get(tag))} | {s['pred_fraction']['mean']:.3f} | {s['label_fraction']['mean']:.3f} "
                f"| {d['mean_primary_record']:.3f} (at {d['threshold']}) | {d['oracle_mean']:.3f} (at {d['oracle_threshold']}) | {s['break_even_dice']['mean']:.3f} "
                f"| {s['ceiling_dice_of_the_fractions']['mean']:.3f} | {s['marked_not_labelled_line_share']['mean']:.3f} | {s['labelled_missed_line_share']['mean']:.3f} |")
    return lines


def marks_table(doc: dict, test: str) -> list[str]:
    dia = doc["diagnosis"]
    head = ("| trained on | seed | surplus: marked pixels outside the label | of the surplus within 2 px of the label | missing: label pixels not marked | of the missing within 2 px of a mark "
            "| extra lines that hang on a labelled vessel | grey (sd above the image mean) on: lines marked and labelled / marked, not labelled / labelled, missed / background |")
    extra = ""
    if test == "rose1_svc":
        head += " thick label found | thin-only lines found within 1 px | marks: in thick / on thin-only lines / elsewhere |"
    if test == "rose1_dvc":
        head += " zone's share of the image | marks inside the zone | marked fraction inside / outside the zone |"
    lines = [head, "|" + "---|" * (head.count("|") - 1)]
    order = ["nullcurves", "kreitner", "kreitnerstroke"] + [r["tag"] for r in doc["tests"][test]["rows"]]
    names = {"nullcurves": "NULL SET", "kreitner": "earlier simulator", "kreitnerstroke": "earlier simulator's pictures, stroke label"}
    for tag in order:
        for name, d in sorted(dia.items()):
            if d["tag"] != tag or d["test"] != test:
                continue
            s = {k: v["mean"] for k, v in d["summary"].items()}
            g = lambda k: f3(s.get(k))  # noqa: E731
            line = (f"| {names.get(tag, '**' + tag.replace('pilot_', '') + '**')} | {d['seed']} | {g('surplus_share_of_marks')} | {g('surplus_beside_a_label')} | {g('missing_share_of_label')} "
                    f"| {g('missing_beside_a_mark')} | {g('extra_lines_hanging_on_labelled_vessels')} | {s.get('grey_z_marked_and_labelled_line', float('nan')):.2f} / "
                    f"{s.get('grey_z_marked_not_labelled_line', float('nan')):.2f} / {s.get('grey_z_labelled_missed_line', float('nan')):.2f} / {s.get('grey_z_background', float('nan')):.2f} |")
            if test == "rose1_svc":
                line += f" {g('thick_recall')} | {g('thin_only_line_recall_1px')} | {g('marks_in_thick')} / {g('marks_on_thin_only_lines_1px')} / {g('marks_elsewhere')} |"
            if test == "rose1_dvc":
                line += f" {g('zone_share_of_image')} | {g('marks_inside_zone')} | {g('marked_fraction_inside_zone')} / {g('marked_fraction_outside_zone')} |"
            lines.append(line + extra)
    return lines


def reverse_tables(doc: dict) -> tuple[list[str], list[str]]:
    rev = doc["reverse_test"]
    o = ["| pictures | n | Dice | clDice | cl-prec@3 | cl-rec@3 | marked / labelled | of its marks: on the large label / on the set's thick label only / on the rest of its `all` label (capillaries, thin tree vessels) / on nothing labelled "
         "| large label found | of its centre line: no large vessel within 3 px | of that: on the thick label / on the rest of the `all` label / on nothing |", "|" + "---|" * 11]
    t = rev["trainings"].get("octa500_3m")
    if t:
        v = t["validation_part_summary"]
        o.append(f"| REAL OCTA-500, validation part (unseen by the network; its threshold was chosen there) | {v['dice']['n']} | {v['dice']['mean']:.3f} | {v['cldice']['mean']:.3f} "
                 f"| {v['cl_precision']['mean']:.3f} | {v['cl_recall']['mean']:.3f} | {v['pred_fraction']['mean']:.3f} / {v['label_fraction']['mean']:.3f} | - | - | - | - |")
    for name in SVC6:
        a = rev["applications"].get(f"octa500_3m__{name}")
        if a is None:
            continue
        s = {k: v["mean"] for k, v in a["summary"].items()}
        o.append(f"| {a['set']} | {a['n']} | {s['dice']:.3f} +- {a['summary']['dice']['sd']:.3f} | {s['cldice']:.3f} | {s['cl_precision']:.3f} | {s['cl_recall']:.3f} | {s['pred_fraction']:.3f} / {s['label_fraction']:.3f} "
                 f"| {s['pred_in_large']:.2f} / {s['pred_in_thick_not_large']:.2f} / {s['pred_in_all_only']:.2f} / {s['pred_in_nothing']:.2f} | {s['large_found']:.2f} | {s['far_line_share']:.2f} "
                 f"| {s.get('far_line_on_thick', float('nan')):.2f} / {s.get('far_line_on_all_only', float('nan')):.2f} / {s.get('far_line_on_nothing', float('nan')):.2f} |")
    g = ["| pictures | n | Dice, all tiles | tile at the fovea | the eight tiles beside it | clDice | cl-F1@1 | marked / labelled | of its marks on the label | label found: all / wide vessels / capillary part "
         "| surplus marks within 2 px of the label | grey (sd) of capillary label found / missed | whole pictures: Dice, marked / labelled |", "|" + "---|" * 13]
    t = rev["trainings"].get("giarratano")
    if t:
        v = t["validation_part_summary"]
        z, b = t.get("validation_regions_with_the_zone", {}), t.get("validation_regions_beside_it", {})
        zc = f"{z['dice']['mean']:.3f} ({z['n']} regions with the zone)" if z.get("n") else "- (no validation region holds the zone)"
        bc = f"{b['dice']['mean']:.3f} ({b['n']} regions beside it)" if b.get("n") else "-"
        g.append(f"| REAL Giarratano, validation part (unseen by the network; its threshold was chosen there) | {v['dice']['n']} regions | {v['dice']['mean']:.3f} | {zc} | {bc} | {v['cldice']['mean']:.3f} "
                 f"| {v['cl_f1_t1']['mean']:.3f} | {v['pred_fraction']['mean']:.3f} / {v['label_fraction']['mean']:.3f} | - | - | - | - | - |")
    for name in SVC6:
        a = rev["applications"].get(f"giarratano__{name}")
        if a is None:
            continue
        by = a["tiles_by_place"]
        s = {k: v["mean"] for k, v in by["all_nine"].items()}
        w = a["whole_pictures"]
        g.append(f"| {a['set']} | {a['tiles_n']} tiles | {s['dice']:.3f} | {by['centre']['dice']['mean']:.3f} | {by['beside_the_centre']['dice']['mean']:.3f} | {s['cldice']:.3f} | {s['cl_f1_t1']:.3f} "
                 f"| {s['pred_fraction']:.3f} / {s['label_fraction']:.3f} | {s['precision']:.2f} | {s['recall']:.2f} / {s.get('recall_wide', float('nan')):.2f} / {s.get('recall_capillary_part', float('nan')):.2f} "
                 f"| {s.get('extra_within_2px_of_label', float('nan')):.2f} | {s.get('grey_z_capillary_found', float('nan')):.2f} / {s.get('grey_z_capillary_missed', float('nan')):.2f} "
                 f"| {w['dice']['mean']:.3f}, {w['pred_fraction']['mean']:.3f} / {w['label_fraction']['mean']:.3f} |")
    return o, g


if __name__ == "__main__":
    doc = load()
    for test in doc["tests"]:
        print(f"\n### {TEST_NAMES[test]}\n")
        print("\n".join(main_table(doc, test)))
        print()
        print("\n".join(difference_table(doc, test)))
        print()
        print("\n".join(diagnosis_table(doc, test)))
        print()
        print("\n".join(marks_table(doc, test)))
    print()
    print("\n".join(pair_table(doc)))
    print()
    print("\n".join(seed_table(doc)))
    o, g = reverse_tables(doc)
    print()
    print("\n".join(o))
    print()
    print("\n".join(g))

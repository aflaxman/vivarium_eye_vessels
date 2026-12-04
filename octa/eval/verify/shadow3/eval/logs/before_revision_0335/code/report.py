"""Collect the run records into results.json and results.md.

    python -I report.py            write eval/results.json and eval/results.md from eval/runs/

Spread of a number
  one run (filter, all labels, simulated set): mean and standard deviation over the TEST IMAGES
  few labels: mean over the draws of the per-draw mean, and the standard deviation over the DRAWS
  (n = number of draws); the mean over draws of the spread between test images is given beside it.
OCTA-500 has its own table and its own block in results.json ("octa500"), so that it can be dropped.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import paths  # noqa: E402

TEST_TITLES = {
    "giarratano": "Giarratano (every visible vessel; 25 test regions of 91 x 91 px; Optovue superficial slab)",
    "rose1_svc": "ROSE-1 superficial complex (thick pixels plus centre lines; 9 test images)",
    "rose1_dvc": "ROSE-1 deep complex (centre lines around the avascular zone only; 9 test images)",
    "octa500_3m": "OCTA-500 3 mm (large vessels as strokes; 50 official test eyes; provisional copy)",
}
MASK_COLS = ["dice", "cldice", "cl_f1", "cl_precision", "cl_recall", "cl_f1_t1", "pred_fraction", "label_fraction"]
DVC_COLS = ["cl_f1", "cl_recall", "cl_precision", "zone_cl_precision", "zone_cl_f1", "cl_recall_t1", "dice_rose_tol", "dice", "cldice",
            "zone_pred_fraction", "pred_fraction", "label_fraction"]
COL_NAMES = {
    "dice": "Dice", "cldice": "clDice", "cl_f1": "cl-F1@3", "cl_precision": "cl-prec@3", "cl_recall": "cl-rec@3",
    "pred_fraction": "predicted fraction", "label_fraction": "labelled fraction", "zone_cl_precision": "cl-prec@3 in zone",
    "zone_cl_f1": "cl-F1@3 in zone", "dice_rose_tol": "ROSE-code Dice (3 x 3)", "cl_f1_t1": "cl-F1@1",
    "cl_recall_t1": "cl-rec@1", "zone_pred_fraction": "predicted fraction in zone",
}


def load_records(runs: Path | None = None) -> list[dict]:
    runs = runs or paths.RUNS
    out = []
    for p in sorted(runs.glob("*.json")):
        if p.name.startswith(("_", "pilot__")):
            continue
        rec = json.loads(p.read_text())
        if p.name.startswith("extra__"):
            if p.stem not in EXTRA_ROWS:
                continue
            rec["extra_label"] = EXTRA_ROWS[p.stem]
            rec["stage"] = "supervised"
        out.append(rec)
    return out


# Runs that were not planned and were made after a planned row had been seen; listed under their
# table, never used in the summary, the differences or the few-label comparison.
EXTRA_ROWS = {
    "extra__sup__rose1_dvc__unet__steps3000": "unet: all real training labels, 3,000 steps instead of 1,500 (extra run)",
    "extra__sup_pretrained__rose1_dvc__unet": "unet: all real training labels after pre-training on 'kreitner', 1,500 steps (extra run)",
}


def _ms(summary: dict, key: str) -> dict | None:
    if key not in summary:
        return None
    return {"mean": summary[key]["mean"], "sd": summary[key]["sd"], "n": summary[key]["n"]}


def single_row(rec: dict) -> dict:
    stage = rec["stage"]
    if stage == "filter":
        method = {"adaptive_threshold": "adaptive threshold", "vesselness": "multi-scale vesselness"}[rec["method"]]
        label = f"filter: {method}"
        detail = f"parameters {rec['params']}, cut {rec['cut']}, min size {rec['min_size']} px; chosen on {rec['n_search_images']} training images"
        cost = rec["search_time_s"] + rec["eval_time_s"]
    elif stage == "supervised":
        label = rec.get("extra_label") or f"{rec['net']}: all real training labels ({rec['n_train']} images)"
        detail = f"{rec['steps']} steps, threshold {rec['threshold']} from the validation part"
        cost = rec["train_time_s"] + rec["eval_time_s"]
    elif stage == "simulated":
        label = f"{rec['net']}: simulated set '{rec['sim_tag']}' only, no real label"
        detail = (f"{rec['steps']} steps on {rec['n_train']} simulated images, label policy {rec['sim_policy']} "
                  f"(simulated label fraction {rec['sim_label_fraction']:.3f}), threshold {rec['threshold']} from simulated validation images"
                  + ("; " + "; ".join(rec["warnings"]) if rec.get("warnings") else ""))
        cost = rec["train_time_s"] + rec["eval_time_s"]
    else:
        raise ValueError(stage)
    return {
        "method": label, "stage": stage, "net": rec.get("net"), "detail": detail, "spread": "sd over test images",
        "extra": "extra_label" in rec,
        "n": rec["n_test"], "time_s": cost, "run": rec.get("name", f"filter__{rec['test_set']}__{rec.get('method', '')}"),
        "per_image_primary": {r["sid"]: r["dice" if datasets.INFO[rec["test_set"]].label_kind == "mask" else "cl_f1"] for r in rec["per_image"]},
        "per_image_cldice": {r["sid"]: r["cldice"] for r in rec["per_image"]},
        "scores": {k: _ms(rec["summary"], k) for k in rec["summary"]},
    }


def few_rows(recs: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for r in recs:
        groups.setdefault((r["net"], r["k"], r["init"]), []).append(r)
    rows = []
    for (net, k, init), rs in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] != "scratch")):
        rs = sorted(rs, key=lambda r: r["draw"])
        scores = {}
        for key in rs[0]["summary"]:
            means = np.array([r["summary"][key]["mean"] for r in rs])
            scores[key] = {
                "mean": float(means.mean()),
                "sd": float(means.std(ddof=1)) if len(means) > 1 else 0.0,
                "n": len(means),
                "per_draw": [float(v) for v in means],
                "sd_over_test_images": float(np.mean([r["summary"][key]["sd"] for r in rs])),
            }
        rows.append({
            "method": f"{net}: {k} real image{'s' if k > 1 else ''}, " + ("from scratch" if init == "scratch" else f"after pre-training on '{init}'"),
            "stage": "few_labels", "net": net, "k": k, "init": init, "draws": [r["draw"] for r in rs],
            "detail": f"{rs[0]['steps']} steps, windows of {rs[0]['crop']} px, threshold from the k training images",
            "spread": "sd over draws", "n": len(rs), "time_s": float(np.mean([r["train_time_s"] + r["eval_time_s"] for r in rs])),
            "thresholds": [r["threshold"] for r in rs], "scores": scores,
        })
    return rows


def few_gains(recs: list[dict]) -> list[dict]:
    """Pre-trained minus from scratch on the same draw, per k: mean and sd over draws."""
    by: dict[tuple, dict] = {}
    for r in recs:
        by.setdefault((r["net"], r["k"], r["draw"]), {})[r["init"]] = r
    out: dict[tuple, dict] = {}
    for (net, k, draw), pair in by.items():
        others = [i for i in pair if i != "scratch"]
        if "scratch" not in pair or not others:
            continue
        for init in others:
            d = out.setdefault((net, k, init), {})
            for key in ("dice", "cldice", "cl_f1", "cl_recall", "cl_precision"):
                d.setdefault(key, []).append(pair[init]["summary"][key]["mean"] - pair["scratch"]["summary"][key]["mean"])
    rows = []
    for (net, k, init), d in sorted(out.items()):
        rows.append({"net": net, "k": k, "init": init, "n": len(d["dice"]),
                     "gain": {key: {"mean": float(np.mean(v)), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else 0.0,
                                    "per_draw": [float(x) for x in v]} for key, v in d.items()}})
    return rows


def paired(block: dict) -> list[dict]:
    """Differences between methods on the same test images: mean, sd of the differences, images won."""
    rows = block["rows"]

    def pick(stage: str, net: str | None = None, contains: str = "") -> dict | None:
        c = [r for r in rows if r["stage"] == stage and (net is None or r["net"] == net) and contains in r["method"]]
        return max(c, key=lambda r: r["scores"][block["primary"]]["mean"]) if c else None

    out = []
    for net in ("unet", "frnet"):
        pairs = [
            (f"{net}, earlier simulator only", pick("simulated", net, "'kreitner'"), "best filter", pick("filter")),
            (f"{net}, earlier simulator only", pick("simulated", net, "'kreitner'"), f"{net}, all real labels", pick("supervised", net)),
            (f"{net}, all real labels", pick("supervised", net), "best filter", pick("filter")),
        ]
        for name_a, a, name_b, b in pairs:
            if a is None or b is None:
                continue
            row = {"a": name_a, "b": name_b + (f" ({b['method'].split(': ')[1]})" if b["stage"] == "filter" else "")}
            for label, key in (("primary", "per_image_primary"), ("cldice", "per_image_cldice")):
                ids = sorted(set(a[key]) & set(b[key]))
                d = np.array([a[key][i] - b[key][i] for i in ids])
                row[label] = {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "n": len(ids), "a_better_on": int((d > 0).sum()),
                              "standard_error": float(d.std(ddof=1) / np.sqrt(len(ids)))}
            out.append(row)
    return out


def build() -> dict:
    recs = load_records()
    doc: dict = {
        "written": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": "every number: mean, sd and n; sd is over test images for single runs and over draws for few-label rows",
        "main": {}, "octa500": {},
    }
    for test in TEST_TITLES:
        mine = [r for r in recs if r.get("test_set") == test]
        if not mine:
            continue
        info = datasets.INFO[test]
        block = {
            "title": TEST_TITLES[test], "primary": "dice" if info.label_kind == "mask" else "cl_f1",
            "rows": [single_row(r) for r in mine if r["stage"] in ("filter", "supervised", "simulated")],
            "few_labels": few_rows([r for r in mine if r["stage"] == "few_labels"]),
            "few_label_gains": few_gains([r for r in mine if r["stage"] == "few_labels"]),
        }
        order = {"filter": 0, "supervised": 1, "simulated": 2}
        block["extra_rows"] = [r for r in block["rows"] if r["extra"]]
        block["rows"] = [r for r in block["rows"] if not r["extra"]]
        block["rows"].sort(key=lambda r: (order[r["stage"]], r["method"]))
        block["paired_differences"] = paired(block)
        doc[info.table][test] = block
    doc["timing"] = timing(recs)
    not_run = paths.RUNS / "_not_run.json"
    doc["not_run"] = json.loads(not_run.read_text()) if not_run.exists() else []
    return doc


def timing(recs: list[dict]) -> dict:
    by: dict[str, dict] = {}
    for r in recs:
        key = r["stage"] + ("" if "net" not in r else f"/{r['net']}")
        d = by.setdefault(key, {"runs": 0, "train_or_search_s": 0.0, "eval_s": 0.0})
        d["runs"] += 1
        d["train_or_search_s"] += r.get("train_time_s", r.get("search_time_s", 0.0))
        d["eval_s"] += r.get("eval_time_s", 0.0)
    total = sum(d["train_or_search_s"] + d["eval_s"] for d in by.values())
    wall = paths.RUNS / "_wallclock.jsonl"
    wall_s = sum(json.loads(line)["wall_s"] for line in wall.read_text().splitlines()) if wall.exists() else None
    return {"by_stage": by, "total_s": total, "wallclock_of_queue_s": wall_s}


def fmt(ms: dict | None, digits: int = 3) -> str:
    if ms is None:
        return "-"
    return f"{ms['mean']:.{digits}f} +- {ms['sd']:.{digits}f}"


def table(block: dict, test: str) -> list[str]:
    cols = DVC_COLS if test == "rose1_dvc" else MASK_COLS
    lines = [f"### {block['title']}", ""]
    lines.append("| method | " + " | ".join(COL_NAMES[c] for c in cols) + " | n | time, s |")
    lines.append("|---|" + "---|" * (len(cols) + 2))
    for r in block["rows"]:
        lines.append(f"| {r['method']} | " + " | ".join(fmt(r["scores"].get(c)) for c in cols) + f" | {r['n']} images | {r['time_s']:.0f} |")
    for r in block.get("extra_rows", []):
        lines.append(f"| {r['method']} | " + " | ".join(fmt(r["scores"].get(c)) for c in cols) + f" | {r['n']} images | {r['time_s']:.0f} |")
    lines.append("")
    lines.append("Spread: standard deviation over the test images. Details of each row:")
    lines.append("")
    for r in block["rows"] + block.get("extra_rows", []):
        lines.append(f"- {r['method']}: {r['detail']}.")
    if block.get("extra_rows"):
        lines.append("- Rows marked \"extra run\" were not planned: they were made after the planned row above them had been seen, and they "
                     "are not used in the summary, the differences or the few-label comparison.")
    lines.append("")
    if block.get("paired_differences"):
        name = COL_NAMES[block["primary"]]
        lines.append(f"Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; "
                     f"in brackets the number of images on which a is better):")
        lines.append("")
        lines.append(f"| a | b | {name} | clDice |")
        lines.append("|---|---|---|---|")
        for d in block["paired_differences"]:
            cells = [f"{d[k]['mean']:+.3f} +- {d[k]['sd']:.3f} ({d[k]['a_better_on']} of {d[k]['n']})" for k in ("primary", "cldice")]
            lines.append(f"| {d['a']} | {d['b']} | {cells[0]} | {cells[1]} |")
        lines.append("")
    if block["few_labels"]:
        lines.append(f"Few labels ({block['few_labels'][0]['net']}; spread: standard deviation over the draws of the k images; "
                     "in brackets the mean spread over test images):")
        lines.append("")
        lines.append("| method | " + " | ".join(COL_NAMES[c] for c in cols[:-1]) + " | draws | time per run, s |")
        lines.append("|---|" + "---|" * (len(cols) + 1))
        for r in block["few_labels"]:
            cells = []
            for c in cols[:-1]:
                s = r["scores"].get(c)
                cells.append("-" if s is None else f"{s['mean']:.3f} +- {s['sd']:.3f} ({s['sd_over_test_images']:.3f})")
            lines.append(f"| {r['method']} | " + " | ".join(cells) + f" | {r['n']} | {r['time_s']:.0f} |")
        lines.append("")
        if block["few_label_gains"]:
            lines.append("Pre-trained minus from scratch on the same draws (mean +- sd over draws):")
            lines.append("")
            lines.append("| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |")
            lines.append("|---|---|---|---|---|---|---|---|")
            for g in block["few_label_gains"]:
                cells = [f"{g['gain'][c]['mean']:+.3f} +- {g['gain'][c]['sd']:.3f}" for c in ("dice", "cldice", "cl_f1", "cl_recall", "cl_precision")]
                lines.append(f"| {g['k']} | {g['init']} | " + " | ".join(cells) + f" | {g['n']} |")
            lines.append("")
    return lines


def digest(doc: dict, group: str) -> list[str]:
    """One line per test set: the primary score (and clDice) of every kind of method."""
    lines = ["| test set | primary score | best filter | U-Net, all real labels | U-Net, earlier simulator only | full-resolution net, all real labels "
             "| full-resolution net, earlier simulator only |", "|---|---|---|---|---|---|---|"]
    few = ["| test set | k | from scratch | after pre-training on the earlier simulator | difference on the same draws |", "|---|---|---|---|---|"]
    for test, block in doc[group].items():
        p = block["primary"]

        def cell(stage: str, net: str | None, tag: str = "'kreitner'") -> str:
            rows = [r for r in block["rows"] if r["stage"] == stage and (net is None or r["net"] == net)
                    and (stage != "simulated" or tag in r["method"])]
            if not rows:
                return "not run"
            r = max(rows, key=lambda r: r["scores"][p]["mean"])
            name = f" ({r['method'].split(': ')[1]})" if stage == "filter" else ""
            return f"{fmt(r['scores'][p])}; clDice {r['scores']['cldice']['mean']:.3f}{name}"

        lines.append(f"| {test} | {COL_NAMES[p]} | {cell('filter', None)} | {cell('supervised', 'unet')} | {cell('simulated', 'unet')} "
                     f"| {cell('supervised', 'frnet')} | {cell('simulated', 'frnet')} |")
        by = {(r["k"], r["init"]): r for r in block["few_labels"]}
        gains = {(g["k"], g["init"]): g for g in block["few_label_gains"]}
        for k in sorted({k for k, _ in by}):
            sc, pre, g = by.get((k, "scratch")), by.get((k, "kreitner")), gains.get((k, "kreitner"))
            few.append(f"| {test} | {k} | " + (f"{fmt(sc['scores'][p])} ({sc['n']} draws)" if sc else "not run") + " | "
                       + (f"{fmt(pre['scores'][p])} ({pre['n']} draws)" if pre else "not run") + " | "
                       + (f"{g['gain'][p]['mean']:+.3f} +- {g['gain'][p]['sd']:.3f}" if g else "-") + " |")
    return lines + ["", "Few labels (U-Net; mean +- standard deviation over the draws):", ""] + few + [""]


def markdown(doc: dict) -> str:
    lines = [
        "# Baselines for the test of simulated OCTA images",
        "",
        f"Written {doc['written']} by `code/report.py` from the run records in `runs/`. How the numbers were made and how",
        "to read them: `protocol.md`. Every value is a mean +- a standard deviation; over what, each table says.",
        "cl-F1@3, cl-prec@3 and cl-rec@3 are the detection of centre lines with a tolerance of three pixels in both",
        "directions. The predicted fraction is to be read against the labelled fraction of the same row.",
        "",
        "## Summary",
        "",
        "Primary score of each kind of method (mean +- standard deviation over the test images), with clDice.",
        "",
    ]
    lines += digest(doc, "main")
    lines += ["OCTA-500 (kept apart):", ""] + digest(doc, "octa500")
    lines += [
        "## Main tables",
        "",
    ]
    for test, block in doc["main"].items():
        lines += table(block, test)
    lines += ["## OCTA-500 (kept apart: provisional copy of the data)", ""]
    for test, block in doc["octa500"].items():
        lines += table(block, test)
    t = doc["timing"]
    lines += ["## Time", "", "| stage / network | runs | training or parameter search, s | scoring, s |", "|---|---|---|---|"]
    for k, d in sorted(t["by_stage"].items()):
        lines.append(f"| {k} | {d['runs']} | {d['train_or_search_s']:.0f} | {d['eval_s']:.0f} |")
    lines.append("")
    lines.append(f"Sum of training, search and scoring time over these runs: {t['total_s'] / 60:.0f} min"
                 + (f"; wall-clock time of the queue: {t['wallclock_of_queue_s'] / 60:.0f} min." if t["wallclock_of_queue_s"] else "."))
    lines.append("")
    if doc["not_run"]:
        lines += ["## Not run", ""] + [f"- {n}" for n in doc["not_run"]] + [""]
    return "\n".join(lines)


def comparison_lines(doc: dict, tag: str) -> list[str]:
    """Short text table for the terminal: one simulated set next to the stored baselines."""
    out = []
    for group in ("main", "octa500"):
        for test, block in doc[group].items():
            p = block["primary"]
            out.append(f"{test}  (primary: {COL_NAMES[p]})")
            for r in block["rows"]:
                mark = "*" if tag and f"'{tag}'" in r["method"] else " "
                s = r["scores"]
                out.append(f" {mark} {r['method'][:62]:62s} {COL_NAMES[p]} {fmt(s.get(p))}  Dice {fmt(s.get('dice'))}  clDice {fmt(s.get('cldice'))}"
                           f"  fraction {s['pred_fraction']['mean']:.3f} / {s['label_fraction']['mean']:.3f}")
            for g in block["few_label_gains"]:
                if tag and g["init"] != tag:
                    continue
                out.append(f"   k={g['k']:2d} pre-trained on '{g['init']}' minus scratch: {COL_NAMES[p]} {g['gain'][p]['mean']:+.3f} +- {g['gain'][p]['sd']:.3f}"
                           f"  clDice {g['gain']['cldice']['mean']:+.3f} +- {g['gain']['cldice']['sd']:.3f}  ({g['n']} draws)")
            out.append("")
    return out


if __name__ == "__main__":
    doc = build()
    (paths.EVAL / "results.json").write_text(json.dumps(doc, indent=1))
    (paths.EVAL / "results.md").write_text(markdown(doc))
    print("wrote", paths.EVAL / "results.json", "and", paths.EVAL / "results.md")

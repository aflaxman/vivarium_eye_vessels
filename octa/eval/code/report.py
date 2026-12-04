"""Collect the run records into results.json and results.md.

    python -I report.py                    write eval/results.json and eval/results.md from eval/runs/
    python -I report.py --pair A B         the same, and from now on the tables also give, for few labels,
                                           the difference "pre-trained on A minus pre-trained on B" on the
                                           same draws (A and B are tags of simulated sets, or "scratch")
    python -I report.py --forget-pairs     drop the pairs named so far

The pairs are remembered in eval/runs/_few_label_pairs.json, so that every later call of report.py
(and check_protocol.py, which builds the tables again) gives the same tables.

Every call also writes the tables of the development mode again (report_dev.py: results_dev.json and
results_dev.md, from eval/runs_dev/), so that report.py, fill_protocol.py, check_protocol.py is the
whole sequence after any run. The two sets of tables share no record: nothing of runs_dev/ enters
results.md and nothing of the test parts enters results_dev.md but the name of the best filter.

Spread of a number
  one run (a filter, all labels, a simulated set with one seed): mean and standard deviation over
      the TEST IMAGES
  a simulated set with several seeds (records ...__s0, ...__s1, ...): mean over the seeds of the
      per-seed mean, and the standard deviation over the SEEDS; the tables add in square brackets
      the mean spread over test images. Seeds are pooled only at the same number of steps.
  few labels: mean over the draws of the per-draw mean, and the standard deviation over the DRAWS
      (n = number of draws); the mean over draws of the spread between test images is given beside it.
Every row states its number of training steps (a filter has none).
The "best filter" of a test set is the filter whose parameter search reached the higher score on its
TRAINING images; no test image decides which of the two filters is quoted.
A simulated set whose meta.json says "role": "null" holds no anatomy; its rows are named NULL SET.
OCTA-500 has its own table and its own block in results.json ("octa500"), so that it can be dropped.
The development mode has its own tables (report_dev.py); none of its records is read for results.md.
"""
from __future__ import annotations

import argparse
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
GAIN_KEYS = ("dice", "cldice", "cl_f1", "cl_recall", "cl_precision")
PAIRS_FILE = "_few_label_pairs.json"
EARLIER = "kreitner"  # the tag of the earlier simulator's set with its authors' label cuts
NULL_TAG = "nullcurves"  # the tag of the harness's own null set (make_null_set.TAG): the one the fixed columns and the protocol speak of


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


def primary_of(test: str) -> str:
    return "dice" if datasets.INFO[test].label_kind == "mask" else "cl_f1"


def _ms(summary: dict, key: str) -> dict | None:
    if key not in summary:
        return None
    return {"mean": summary[key]["mean"], "sd": summary[key]["sd"], "n": summary[key]["n"]}


def set_words(tag: str, role: str) -> str:
    """How a simulated set is named in a row; a null set can never be read as a simulator."""
    return f"NULL SET '{tag}' (no anatomy)" if role == "null" else f"simulated set '{tag}'"


def roles_of(recs: list[dict]) -> dict[str, str]:
    """tag -> role ("simulator" or "null") of every simulated set that has a record."""
    return {r["sim_tag"]: r.get("sim_role", "simulator") for r in recs if r.get("stage") in ("simulated", "simulated_dev")}


def single_row(rec: dict) -> dict:
    """The row of one filter or of one network trained on all real labels."""
    stage = rec["stage"]
    if stage == "filter":
        method = {"adaptive_threshold": "adaptive threshold", "vesselness": "multi-scale vesselness"}[rec["method"]]
        label = f"filter: {method}"
        search = "joint search of parameters, cut and smallest component" if rec.get("search") == "joint" else "search in two steps"
        detail = (f"parameters {rec['params']}, cut {rec['cut']}, min size {rec['min_size']} px; {search} on {rec['n_search_images']} training images "
                  f"(score there {rec['train_score']:.3f})")
        cost = rec["search_time_s"] + rec["eval_time_s"]
    elif stage == "supervised":
        label = rec.get("extra_label") or f"{rec['net']}: all real training labels ({rec['n_train']} images)"
        detail = f"{rec['steps']} steps, seed {rec['seed']}, threshold {rec['threshold']} from the validation part"
        cost = rec["train_time_s"] + rec["eval_time_s"]
    else:
        raise ValueError(stage)
    primary = primary_of(rec["test_set"])
    return {
        "method": label, "stage": stage, "net": rec.get("net"), "steps": rec.get("steps"), "seeds": None if stage == "filter" else [rec["seed"]],
        "detail": detail, "spread": "sd over test images", "extra": "extra_label" in rec,
        "n": rec["n_test"], "time_s": cost, "run": rec.get("name", f"filter__{rec['test_set']}__{rec.get('method', '')}"),
        "train_score": rec.get("train_score"),
        "per_image_primary": {r["sid"]: r[primary] for r in rec["per_image"]},
        "per_image_cldice": {r["sid"]: r["cldice"] for r in rec["per_image"]},
        "scores": {k: _ms(rec["summary"], k) for k in rec["summary"]},
    }


def simulated_rows(recs: list[dict]) -> list[dict]:
    """One row per simulated set, network and number of steps; its seeds are pooled (see the top of the file)."""
    groups: dict[tuple, list[dict]] = {}
    for r in recs:
        groups.setdefault((r["sim_tag"], r["net"], r["steps"]), []).append(r)
    rows = []
    for (tag, net, steps), rs in sorted(groups.items()):
        rs = sorted(rs, key=lambda r: r["seed"])
        first = rs[0]
        role = first.get("sim_role", "simulator")
        primary = primary_of(first["test_set"])
        seeds = [r["seed"] for r in rs]
        thresholds = (f"threshold {first['threshold']}" if len(rs) == 1 else "thresholds " + ", ".join(str(r["threshold"]) for r in rs))
        detail = (f"{steps} steps on {first['n_train']} simulated images, " + (f"seed {seeds[0]}" if len(rs) == 1 else "seeds " + ", ".join(map(str, seeds)))
                  + f", label policy {first['sim_policy']} (simulated label fraction {first['sim_label_fraction']:.3f}), {thresholds} from simulated validation images"
                  + (f"; per seed {COL_NAMES[primary]} " + ", ".join(f"{r['summary'][primary]['mean']:.3f}" for r in rs) if len(rs) > 1 else "")
                  + ("; " + "; ".join(first["warnings"]) if first.get("warnings") else ""))
        if len(rs) == 1:
            scores = {k: _ms(first["summary"], k) for k in first["summary"]}
        else:
            scores = {}
            for k in first["summary"]:
                means = np.array([r["summary"][k]["mean"] for r in rs])
                scores[k] = {"mean": float(means.mean()), "sd": float(means.std(ddof=1)), "n": len(rs), "per_seed": [float(v) for v in means],
                             "sd_over_test_images": float(np.mean([r["summary"][k]["sd"] for r in rs]))}

        def per_image(key: str) -> dict[str, float]:
            return {row["sid"]: float(np.mean([r["per_image"][i][key] for r in rs])) for i, row in enumerate(first["per_image"])}

        rows.append({
            "method": f"{net}: {set_words(tag, role)} only, no real label", "stage": "simulated", "net": net, "tag": tag, "role": role,
            "steps": steps, "seeds": seeds, "detail": detail, "spread": "sd over test images" if len(rs) == 1 else "sd over seeds", "extra": False,
            "n": first["n_test"], "time_s": float(np.mean([r["train_time_s"] + r["eval_time_s"] for r in rs])),
            "run": first["name"], "runs": [r["name"] for r in rs], "train_score": None,
            "per_image_primary": per_image(primary), "per_image_cldice": per_image("cldice"), "scores": scores,
        })
    return rows


def few_rows(recs: list[dict], roles: dict[str, str]) -> list[dict]:
    groups: dict[tuple, list[dict]] = {}
    for r in recs:
        groups.setdefault((r["net"], r["k"], r["init"]), []).append(r)
    rows = []
    for (net, k, init), rs in sorted(groups.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[0][2] != "scratch", kv[0][2])):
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
        after = "from scratch" if init == "scratch" else f"after pre-training on {'the ' if roles.get(init) == 'null' else ''}{set_words(init, roles.get(init, 'simulator')).replace('simulated set ', '')}"
        rows.append({
            "method": f"{net}: {k} real image{'s' if k > 1 else ''}, {after}",
            "stage": "few_labels", "net": net, "k": k, "init": init, "role": "scratch" if init == "scratch" else roles.get(init, "simulator"),
            "draws": [r["draw"] for r in rs], "steps": rs[0]["steps"],
            "detail": f"{rs[0]['steps']} steps, windows of {rs[0]['crop']} px, threshold from the k training images",
            "spread": "sd over draws", "n": len(rs), "time_s": float(np.mean([r["train_time_s"] + r["eval_time_s"] for r in rs])),
            "thresholds": [r["threshold"] for r in rs], "scores": scores,
        })
    return rows


def _difference_rows(recs: list[dict], pairs: list[tuple[str, str]]) -> list[dict]:
    """a minus b on the same draw, per network and k: mean and sd over the draws that both have."""
    by: dict[tuple, dict] = {}
    for r in recs:
        by.setdefault((r["net"], r["k"], r["draw"]), {})[r["init"]] = r
    rows = []
    for a, b in pairs:
        out: dict[tuple, dict] = {}
        for (net, k, draw), runs in sorted(by.items()):
            if a not in runs or b not in runs:
                continue
            d = out.setdefault((net, k), {"draws": []})
            d["draws"].append(draw)
            for key in GAIN_KEYS:
                d.setdefault(key, []).append(runs[a]["summary"][key]["mean"] - runs[b]["summary"][key]["mean"])
        for (net, k), d in sorted(out.items()):
            rows.append({"net": net, "k": k, "a": a, "b": b, "n": len(d["draws"]), "draws": d["draws"],
                         "difference": {key: {"mean": float(np.mean(d[key])), "sd": float(np.std(d[key], ddof=1)) if len(d[key]) > 1 else 0.0,
                                              "per_draw": [float(x) for x in d[key]]} for key in GAIN_KEYS}})
    return rows


def few_gains(recs: list[dict]) -> list[dict]:
    """Pre-trained minus from scratch on the same draw, per k: mean and sd over draws."""
    inits = sorted({r["init"] for r in recs} - {"scratch"})
    rows = []
    for d in _difference_rows(recs, [(i, "scratch") for i in inits]):
        rows.append({"net": d["net"], "k": d["k"], "init": d["a"], "n": d["n"], "gain": d["difference"]})
    return sorted(rows, key=lambda g: (g["net"], g["k"], g["init"]))


def few_pairs(recs: list[dict], pairs: list[list[str]]) -> list[dict]:
    """For the pairs of tags named to report.py: pre-trained on a minus pre-trained on b, on the same draws."""
    return _difference_rows(recs, [(a, b) for a, b in pairs])


def best_filter(rows: list[dict]) -> dict | None:
    """The filter row whose search scored higher on its TRAINING images."""
    c = [r for r in rows if r["stage"] == "filter"]
    return max(c, key=lambda r: r["train_score"]) if c else None


def pick(rows: list[dict], stage: str, net: str | None = None, tag: str | None = None, role: str | None = None) -> dict | None:
    """The row of a stage (and network, tag or role); of several that fit (one set at two step counts) the first of the table.

    Of several null sets the harness's own (NULL_TAG) is taken where it has a row: the column "NULL SET" of the summaries and
    the sentences of the protocol speak of that set, and a second set that declares "role": "null" must not take its place
    because its tag comes earlier in the alphabet (it did, until the verification of 3 December 2026). Every null set keeps
    its own row, named by its tag, in the tables below the summaries.
    """
    if stage == "filter":
        return best_filter(rows)
    c = [r for r in rows if r["stage"] == stage and (net is None or r["net"] == net) and (tag is None or r.get("tag") == tag)
         and (role is None or r.get("role") == role)]
    if role == "null":
        c.sort(key=lambda r: r.get("tag") != NULL_TAG)  # stable: the harness's own null set first, the others in the order of the table
    return c[0] if c else None


def paired(block: dict) -> list[dict]:
    """Differences between methods on the same test images: mean, sd of the differences, images won."""
    rows = block["rows"]
    out = []

    def add(name_a: str, a: dict | None, name_b: str, b: dict | None) -> None:
        if a is None or b is None:
            return
        row = {"a": name_a, "b": name_b + (f" ({b['method'].split(': ')[1]})" if b["stage"] == "filter" else "")}
        for label, key in (("primary", "per_image_primary"), ("cldice", "per_image_cldice")):
            ids = sorted(set(a[key]) & set(b[key]))
            d = np.array([a[key][i] - b[key][i] for i in ids])
            row[label] = {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "n": len(ids), "a_better_on": int((d > 0).sum()),
                          "standard_error": float(d.std(ddof=1) / np.sqrt(len(ids)))}
        out.append(row)

    for net in ("unet", "frnet"):
        earlier = pick(rows, "simulated", net, tag=EARLIER)
        add(f"{net}, earlier simulator only", earlier, "best filter", pick(rows, "filter"))
        add(f"{net}, earlier simulator only", earlier, f"{net}, all real labels", pick(rows, "supervised", net))
        add(f"{net}, all real labels", pick(rows, "supervised", net), "best filter", pick(rows, "filter"))
    for net in ("unet", "frnet"):
        for null in [r for r in rows if r["stage"] == "simulated" and r["role"] == "null" and r["net"] == net]:
            add(f"{net}, null set '{null['tag']}' only", null, "best filter", pick(rows, "filter"))
            add(f"{net}, earlier simulator only", pick(rows, "simulated", net, tag=EARLIER), f"{net}, null set '{null['tag']}' only", null)
    return out


def read_pairs() -> list[list[str]]:
    p = paths.RUNS / PAIRS_FILE
    return json.loads(p.read_text()) if p.exists() else []


def build(pairs: list[list[str]] | None = None) -> dict:
    recs = load_records()
    pairs = read_pairs() if pairs is None else pairs
    roles = roles_of(recs)
    doc: dict = {
        "written": time.strftime("%Y-%m-%d %H:%M:%S"),
        "note": ("every number: mean, sd and n; sd is over test images for single runs, over seeds for a simulated set with several seeds "
                 "(then sd_over_test_images is given too), and over draws for few-label rows"),
        "few_label_pairs_named": pairs,
        "main": {}, "octa500": {},
    }
    for test in TEST_TITLES:
        mine = [r for r in recs if r.get("test_set") == test]
        if not mine:
            continue
        info = datasets.INFO[test]
        few = [r for r in mine if r["stage"] == "few_labels"]
        block = {
            "title": TEST_TITLES[test], "primary": primary_of(test),
            "rows": [single_row(r) for r in mine if r["stage"] in ("filter", "supervised")] + simulated_rows([r for r in mine if r["stage"] == "simulated"]),
            "few_labels": few_rows(few, roles),
            "few_label_gains": few_gains(few),
            "few_label_pairs": few_pairs(few, pairs),
        }
        order = {"filter": 0, "supervised": 1, "simulated": 2}
        block["extra_rows"] = [r for r in block["rows"] if r["extra"]]
        block["rows"] = [r for r in block["rows"] if not r["extra"]]
        block["rows"].sort(key=lambda r: (order[r["stage"]], r.get("role") != "null", r["method"]))
        best = best_filter(block["rows"])
        block["best_filter"] = best["method"] if best else None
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
    # the queue's own clock; its entries for the development mode belong to results_dev, not to these runs
    entries = [json.loads(line) for line in wall.read_text().splitlines()] if wall.exists() else []
    wall_s = sum(e["wall_s"] for e in entries if not e["name"].startswith(paths.DEV_PREFIX)) if wall.exists() else None
    return {"by_stage": by, "total_s": total, "wallclock_of_queue_s": wall_s}


def fmt(ms: dict | None, digits: int = 3) -> str:
    """mean +- sd; for a number over several seeds the mean spread over test images follows in square brackets."""
    if ms is None:
        return "-"
    text = f"{ms['mean']:.{digits}f} +- {ms['sd']:.{digits}f}"
    if "per_seed" in ms:
        text += f" [{ms['sd_over_test_images']:.{digits}f}]"
    return text


def steps_cell(row: dict) -> str:
    return "-" if row.get("steps") is None else str(row["steps"])


def seeds_cell(row: dict) -> str:
    return "-" if not row.get("seeds") else ", ".join(str(s) for s in row["seeds"])


SPREAD_NOTE = ("Spread: standard deviation over the test images. A row with several seeds gives the mean over its seeds +- the standard deviation "
               "over the seeds, and in square brackets the mean standard deviation over the test images.")


def table(block: dict, test: str) -> list[str]:
    cols = DVC_COLS if test == "rose1_dvc" else MASK_COLS
    lines = [f"### {block['title']}", ""]
    lines.append("| method | steps | seeds | " + " | ".join(COL_NAMES[c] for c in cols) + " | n | time per run, s |")
    lines.append("|---|" + "---|" * (len(cols) + 4))
    for r in block["rows"] + block.get("extra_rows", []):
        lines.append(f"| {r['method']} | {steps_cell(r)} | {seeds_cell(r)} | " + " | ".join(fmt(r["scores"].get(c)) for c in cols)
                     + f" | {r['n']} images | {r['time_s']:.0f} |")
    lines.append("")
    lines.append(SPREAD_NOTE + " Details of each row:")
    lines.append("")
    for r in block["rows"] + block.get("extra_rows", []):
        lines.append(f"- {r['method']}: {r['detail']}.")
    if block.get("best_filter"):
        lines.append(f"- \"Best filter\" below is the {block['best_filter'].split(': ')[1]}: the filter whose search scored higher on its training images.")
    if any(r.get("role") == "null" for r in block["rows"]):
        lines.append("- A NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`): its row is what this test gives for nothing.")
    if block.get("extra_rows"):
        lines.append("- Rows marked \"extra run\" were not planned: they were made after the planned row above them had been seen, and they "
                     "are not used in the summary, the differences or the few-label comparison.")
    lines.append("")
    if block.get("paired_differences"):
        name = COL_NAMES[block["primary"]]
        lines.append("Differences on the same test images (a minus b; mean +- standard deviation of the per-image differences; "
                     "in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):")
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
        lines.append("| method | steps | " + " | ".join(COL_NAMES[c] for c in cols[:-1]) + " | draws | time per run, s |")
        lines.append("|---|" + "---|" * (len(cols) + 2))
        for r in block["few_labels"]:
            cells = []
            for c in cols[:-1]:
                s = r["scores"].get(c)
                cells.append("-" if s is None else f"{s['mean']:.3f} +- {s['sd']:.3f} ({s['sd_over_test_images']:.3f})")
            lines.append(f"| {r['method']} | {r['steps']} | " + " | ".join(cells) + f" | {r['n']} | {r['time_s']:.0f} |")
        lines.append("")
        if block["few_label_gains"]:
            lines.append("Pre-trained minus from scratch on the same draws (mean +- sd over draws):")
            lines.append("")
            lines.append("| k | pre-training | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |")
            lines.append("|---|---|---|---|---|---|---|---|")
            for g in block["few_label_gains"]:
                cells = [f"{g['gain'][c]['mean']:+.3f} +- {g['gain'][c]['sd']:.3f}" for c in GAIN_KEYS]
                lines.append(f"| {g['k']} | {g['init']} | " + " | ".join(cells) + f" | {g['n']} |")
            lines.append("")
        if block.get("few_label_pairs"):
            lines.append("Two sets against each other on the same draws (pre-trained on a minus pre-trained on b; mean +- sd over draws; "
                         "pairs named with `report.py --pair a b`):")
            lines.append("")
            lines.append("| k | a | b | Dice | clDice | cl-F1@3 | cl-rec@3 | cl-prec@3 | draws |")
            lines.append("|---|---|---|---|---|---|---|---|---|")
            for g in block["few_label_pairs"]:
                cells = [f"{g['difference'][c]['mean']:+.3f} +- {g['difference'][c]['sd']:.3f}" for c in GAIN_KEYS]
                lines.append(f"| {g['k']} | {g['a']} | {g['b']} | " + " | ".join(cells) + f" | {g['n']} |")
            lines.append("")
    return lines


def digest(doc: dict, group: str) -> list[str]:
    """One line per test set: the primary score (and clDice) of every kind of method."""
    lines = ["| test set | primary score | best filter | U-Net, NULL SET only (no anatomy) | U-Net, earlier simulator only | U-Net, all real labels "
             "| full-resolution net, earlier simulator only | full-resolution net, all real labels |", "|---|---|---|---|---|---|---|---|"]
    few = ["| test set | k | from scratch | after pre-training on the earlier simulator | difference on the same draws | after pre-training on the NULL SET "
           "| difference on the same draws |", "|---|---|---|---|---|---|---|"]
    for test, block in doc[group].items():
        p = block["primary"]

        def cell(r: dict | None) -> str:
            if r is None:
                return "not run"
            name = f" ({r['method'].split(': ')[1]})" if r["stage"] == "filter" else ""
            how = "" if r["stage"] == "filter" else f"; {r['steps']} steps, seed{'s' if len(r['seeds']) > 1 else ''} {seeds_cell(r)}"
            return f"{fmt(r['scores'][p])}; clDice {r['scores']['cldice']['mean']:.3f}{name}{how}"

        rows = block["rows"]
        lines.append(f"| {test} | {COL_NAMES[p]} | {cell(pick(rows, 'filter'))} | {cell(pick(rows, 'simulated', 'unet', role='null'))} "
                     f"| {cell(pick(rows, 'simulated', 'unet', tag=EARLIER))} | {cell(pick(rows, 'supervised', 'unet'))} "
                     f"| {cell(pick(rows, 'simulated', 'frnet', tag=EARLIER))} | {cell(pick(rows, 'supervised', 'frnet'))} |")
        by = {(r["k"], r["init"]): r for r in block["few_labels"]}
        gains = {(g["k"], g["init"]): g for g in block["few_label_gains"]}
        nulls = sorted({r["init"] for r in block["few_labels"] if r["role"] == "null"}, key=lambda t: (t != NULL_TAG, t))  # the harness's own null set first
        for k in sorted({k for k, _ in by}):
            def one(init: str | None) -> tuple[str, str]:
                r, g = by.get((k, init)), gains.get((k, init))
                return ((f"{fmt(r['scores'][p])} ({r['n']} draws)" if r else "not run"),
                        (f"{g['gain'][p]['mean']:+.3f} +- {g['gain'][p]['sd']:.3f}" if g else "-"))

            sc = by.get((k, "scratch"))
            pre, gain = one(EARLIER)
            null, null_gain = one(nulls[0]) if nulls else ("not run", "-")
            few.append(f"| {test} | {k} | " + (f"{fmt(sc['scores'][p])} ({sc['n']} draws)" if sc else "not run") + f" | {pre} | {gain} | {null} | {null_gain} |")
    return lines + ["", "Few labels (U-Net; mean +- standard deviation over the draws; the differences are to the from-scratch runs of the same draws):", ""] + few + [""]


def markdown(doc: dict) -> str:
    lines = [
        "# Baselines for the test of simulated OCTA images",
        "",
        f"Written {doc['written']} by `code/report.py` from the run records in `runs/`. How the numbers were made and how",
        "to read them: `protocol.md`. Every value is a mean +- a standard deviation; over what, each table says.",
        "cl-F1@3, cl-prec@3 and cl-rec@3 are the detection of centre lines with a tolerance of three pixels in both",
        "directions. The predicted fraction is to be read against the labelled fraction of the same row.",
        "Every row was scored on the TEST part of its set. While a simulator is being developed its sets are scored on",
        "the real training and validation parts instead (`evaluate_simulated.py --dev`); those tables, with the same bar,",
        "are `results_dev.md`.",
        "",
        "## Summary",
        "",
        "Primary score of each kind of method (mean +- standard deviation over the test images), with clDice. The best",
        "filter is the one whose parameter search scored higher on its training images. The NULL SET holds no anatomy:",
        "its column is what a test gives for nothing.",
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
            out.append(f"{test}  (primary: {COL_NAMES[p]}; scored on the test part)")
            for r in block["rows"]:
                mark = "*" if tag and r.get("tag") == tag else " "
                s = r["scores"]
                how = "" if r["stage"] == "filter" else f"  [{r['steps']} steps, seeds {seeds_cell(r)}; {r['spread']}]"
                out.append(f" {mark} {r['method'][:66]:66s} {COL_NAMES[p]} {fmt(s.get(p))}  Dice {fmt(s.get('dice'))}  clDice {fmt(s.get('cldice'))}"
                           f"  fraction {s['pred_fraction']['mean']:.3f} / {s['label_fraction']['mean']:.3f}{how}")
            for g in block["few_label_gains"]:
                if tag and g["init"] != tag:
                    continue
                out.append(f"   k={g['k']:2d} pre-trained on '{g['init']}' minus scratch: {COL_NAMES[p]} {g['gain'][p]['mean']:+.3f} +- {g['gain'][p]['sd']:.3f}"
                           f"  clDice {g['gain']['cldice']['mean']:+.3f} +- {g['gain']['cldice']['sd']:.3f}  ({g['n']} draws)")
            for g in block.get("few_label_pairs", []):
                if tag and tag not in (g["a"], g["b"]):
                    continue
                out.append(f"   k={g['k']:2d} pre-trained on '{g['a']}' minus pre-trained on '{g['b']}', same draws: {COL_NAMES[p]} "
                           f"{g['difference'][p]['mean']:+.3f} +- {g['difference'][p]['sd']:.3f}  ({g['n']} draws)")
            out.append("")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pair", nargs=2, action="append", default=[], metavar=("A", "B"),
                    help="few labels: also give 'pre-trained on A minus pre-trained on B' on the same draws; remembered for later calls")
    ap.add_argument("--forget-pairs", action="store_true", help="drop the pairs named so far")
    args = ap.parse_args()
    pairs = [] if args.forget_pairs else read_pairs()
    known = {r["init"] for r in load_records() if r.get("stage") == "few_labels"}
    for a, b in args.pair:
        for tag in (a, b):
            if tag not in known:
                ap.error(f"--pair: no few-label record starts from {tag!r}; known: {sorted(known)}")
        if a == b:
            ap.error("--pair: two different tags are needed")
        if [a, b] not in pairs:
            pairs.append([a, b])
    if args.pair or args.forget_pairs:
        (paths.RUNS / PAIRS_FILE).write_text(json.dumps(pairs, indent=1))
    doc = build(pairs)
    (paths.EVAL / "results.json").write_text(json.dumps(doc, indent=1))
    (paths.EVAL / "results.md").write_text(markdown(doc))
    print("wrote", paths.EVAL / "results.json", "and", paths.EVAL / "results.md")
    import report_dev  # the tables of the development mode, from their own records

    report_dev.write()
    print("wrote", paths.EVAL / "results_dev.json", "and", paths.EVAL / "results_dev.md")
    for block in list(doc["main"].values()) + list(doc["octa500"].values()):
        for g in block["few_label_pairs"]:
            p = block["primary"]
            print(f"  {block['title'].split(' (')[0]}, k = {g['k']}: '{g['a']}' minus '{g['b']}' on the same {g['n']} draws: {COL_NAMES[p]} "
                  f"{g['difference'][p]['mean']:+.3f} +- {g['difference'][p]['sd']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

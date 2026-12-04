"""The tables of the DEVELOPMENT MODE: results_dev.json and results_dev.md.

    python -I report_dev.py

Made from the records in eval/runs_dev/ (written by `evaluate_simulated.py --dev` and by
`run_all.py --only dev_bar`): methods that never saw a real label, scored on the real TRAINING and
VALIDATION parts of each test set. No test image is in any of these records, and this file neither
reads nor writes results.json, results.md or protocol.md.

What a row is
  simulated set (and NULL SET)   the network trained on the set alone; every image of the development
                                 part is unseen data for it. Seeds are pooled as in report.py.
  filter                         the parameters of its test-part record, which were searched on images
                                 of the training part: on the training part its score is OPTIMISTIC,
                                 on the validation part it is clean.
  all real labels                not a record of this mode: the network of the test tables was trained
                                 on the training part and its threshold was chosen on the validation
                                 part, so the only number it has here is its primary score on the
                                 validation part (a little optimistic through the threshold).
Every table therefore gives the primary score three ways: on the whole development part, on the
training part and on the validation part.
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
import report  # noqa: E402

PARTS = ("train", "val")  # experiments.DEV_PARTS
PART_NAMES = {"all": "whole development part", "train": "training part", "val": "validation part"}
DEV_TITLES = {
    "giarratano": "Giarratano, development part: files 1-30",
    "rose1_svc": "ROSE-1 superficial complex, development part: train folder 01-30",
    "rose1_dvc": "ROSE-1 deep complex, development part: train folder 01-30",
    "octa500_3m": "OCTA-500 3 mm, development part: eyes 10301-10450 (provisional copy)",
}
FILTER_NOTE = "parameters searched on {n} images of the training part: optimistic there, clean on the validation part"
SUP_NOTE = ("the network of the test tables; trained on the training part, threshold chosen on the validation part (a little optimistic there); "
            "it has no score on the training part")


def load_records() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(paths.RUNS_DEV.glob(f"{paths.DEV_PREFIX}*.json"))]


def by_part(rs: list[dict], key: str) -> dict[str, dict]:
    """Mean and spread of one score on the whole development part and on each real part; `rs` are the seeds of one row."""
    out = {}
    for part in ("all",) + PARTS:
        means, sds, n = [], [], 0
        for r in rs:
            ids = None if part == "all" else set(r["dev_parts"][part])
            v = np.array([row[key] for row in r["per_image"] if ids is None or row["sid"] in ids])
            means.append(float(v.mean()))
            sds.append(float(v.std(ddof=1)) if len(v) > 1 else 0.0)
            n = len(v)
        if len(rs) == 1:
            out[part] = {"mean": means[0], "sd": sds[0], "n": n}
        else:
            out[part] = {"mean": float(np.mean(means)), "sd": float(np.std(means, ddof=1)), "n": len(rs), "per_seed": means,
                         "sd_over_test_images": float(np.mean(sds)), "n_images": n}
    return out


def filter_row(rec: dict) -> dict:
    method = {"adaptive_threshold": "adaptive threshold", "vesselness": "multi-scale vesselness"}[rec["method"]]
    primary = rec["primary"]
    return {
        "method": f"filter: {method}", "stage": "filter", "net": None, "steps": None, "seeds": None, "role": None, "tag": None,
        "detail": (f"parameters {rec['params']}, cut {rec['cut']}, min size {rec['min_size']} px, from the record {rec['parameters_from']}; "
                   + FILTER_NOTE.format(n=rec["n_dev_images_used_by_the_search"])),
        "spread": "sd over development images", "n": rec["n_test"], "time_s": rec["eval_time_s"], "run": rec["name"], "train_score": rec["train_score"],
        "per_image_primary": {r["sid"]: r[primary] for r in rec["per_image"]},
        "scores": {k: report._ms(rec["summary"], k) for k in rec["summary"]},
        "primary_by_part": by_part([rec], primary), "cldice_by_part": by_part([rec], "cldice"),
    }


def supervised_rows(test: str) -> list[dict]:
    """The all-label networks of the test tables: their primary score on the validation part (from their records in runs/)."""
    rows = []
    for net in ("unet", "frnet"):
        p = paths.RUNS / f"sup__{test}__{net}__s0.json"
        if not p.exists():
            continue
        rec = json.loads(p.read_text())
        rows.append({
            "method": f"{net}: all real training labels ({rec['n_train']} images), validation part only", "stage": "supervised", "net": net,
            "steps": rec["steps"], "seeds": [rec["seed"]], "role": None, "tag": None, "detail": SUP_NOTE + f"; threshold {rec['threshold']}",
            "spread": "none (one mean over the validation images)", "n": rec["n_select"], "run": rec["name"], "train_score": None, "scores": {},
            "primary_by_part": {"val": {"mean": rec["select_score"], "sd": None, "n": rec["n_select"]}}, "cldice_by_part": {},
        })
    return rows


def paired(rows: list[dict]) -> list[dict]:
    """Each simulated set against the bar on the same development images (a minus b, primary score)."""
    out = []
    best = report.best_filter(rows)
    sims = [r for r in rows if r["stage"] == "simulated"]
    for a in sims:
        others = [(f"NULL SET '{b['tag']}'", b) for b in sims if b["role"] == "null" and b["net"] == a["net"] and b is not a and a["role"] != "null"]
        others += [("earlier simulator", b) for b in sims if b["tag"] == report.EARLIER and b["net"] == a["net"] and b is not a]
        if best is not None:
            others.append((f"best filter ({best['method'].split(': ')[1]}; optimistic on the training part)", best))
        for name, b in others:
            ids = sorted(set(a["per_image_primary"]) & set(b["per_image_primary"]))
            d = np.array([a["per_image_primary"][i] - b["per_image_primary"][i] for i in ids])
            out.append({"a": f"{a['net']}, {report.set_words(a['tag'], a['role'])}", "b": name, "mean": float(d.mean()), "sd": float(d.std(ddof=1)),
                        "n": len(ids), "a_better_on": int((d > 0).sum())})
    return out


def build() -> dict:
    recs = load_records()
    doc: dict = {
        "written": time.strftime("%Y-%m-%d %H:%M:%S"),
        "mode": "development: every row was scored on real training and validation parts; no test image was read",
        "note": ("sd is over development images for a single run and over seeds for a simulated set with several seeds (then sd_over_test_images "
                 "holds the mean spread over the development images)"),
        "main": {}, "octa500": {},
    }
    for test in report.TEST_TITLES:
        mine = [r for r in recs if r.get("test_set") == test]
        if not mine:
            continue
        info = datasets.INFO[test]
        primary = report.primary_of(test)
        groups: dict[tuple, list[dict]] = {}
        for r in mine:
            if r["stage"] == "simulated_dev":
                groups.setdefault((r["sim_tag"], r["net"], r["steps"]), []).append(r)
        rows = [filter_row(r) for r in mine if r["stage"] == "filter_dev"]
        for row in report.simulated_rows([r for r in mine if r["stage"] == "simulated_dev"]):
            rs = sorted(groups[(row["tag"], row["net"], row["steps"])], key=lambda r: r["seed"])
            row["primary_by_part"], row["cldice_by_part"] = by_part(rs, primary), by_part(rs, "cldice")
            row["spread"] = row["spread"].replace("test images", "development images")
            row.pop("per_image_cldice", None)
            rows.append(row)
        rows += supervised_rows(test)
        order = {"filter": 0, "simulated": 1, "supervised": 2}
        rows.sort(key=lambda r: (order[r["stage"]], r.get("role") != "null", r.get("tag") != report.EARLIER, r["method"]))
        best = report.best_filter(rows)
        n = {part: len(datasets.SPLITS[test][part]) for part in PARTS}
        doc[info.table][test] = {
            "title": DEV_TITLES[test] + f" ({n['train']} training + {n['val']} validation images)", "primary": primary, "n_images": n,
            "best_filter": best["method"] if best else None, "rows": rows, "paired_differences": paired(rows),
        }
    return doc


def _part_cell(row: dict, part: str) -> str:
    ms = row["primary_by_part"].get(part)
    if ms is None:
        return "-"
    return f"{ms['mean']:.3f}" if ms.get("sd") is None else report.fmt(ms)


def table(block: dict, test: str) -> list[str]:
    cols = report.DVC_COLS if test == "rose1_dvc" else report.MASK_COLS
    name = report.COL_NAMES[block["primary"]]
    n = block["n_images"]
    lines = [f"### {block['title']}", ""]
    lines.append(f"{name} by part (the primary score of this set):")
    lines.append("")
    lines.append(f"| method | steps | seeds | whole development part ({n['train'] + n['val']}) | training part ({n['train']}) | validation part ({n['val']}) |")
    lines.append("|---|---|---|---|---|---|")
    for r in block["rows"]:
        mark = " (optimistic)" if r["stage"] == "filter" else ""
        lines.append(f"| {r['method']} | {report.steps_cell(r)} | {report.seeds_cell(r)} | {_part_cell(r, 'all')}{mark if _part_cell(r, 'all') != '-' else ''} "
                     f"| {_part_cell(r, 'train')}{mark} | {_part_cell(r, 'val')} |")
    lines.append("")
    lines.append("All scores on the whole development part:")
    lines.append("")
    lines.append("| method | steps | seeds | " + " | ".join(report.COL_NAMES[c] for c in cols) + " | n |")
    lines.append("|---|" + "---|" * (len(cols) + 3))
    for r in block["rows"]:
        if not r["scores"]:
            continue
        lines.append(f"| {r['method']} | {report.steps_cell(r)} | {report.seeds_cell(r)} | " + " | ".join(report.fmt(r["scores"].get(c)) for c in cols)
                     + f" | {r['n']} images |")
    lines.append("")
    lines.append("Details of each row:")
    lines.append("")
    for r in block["rows"]:
        lines.append(f"- {r['method']}: {r['detail']}.")
    lines.append("")
    if block["paired_differences"]:
        lines.append(f"Differences on the same development images (a minus b, {name}; mean +- standard deviation of the per-image differences; "
                     "in brackets the number of images on which a is better; a set with several seeds enters with its mean over the seeds):")
        lines.append("")
        lines.append("| a | b | difference |")
        lines.append("|---|---|---|")
        for d in block["paired_differences"]:
            lines.append(f"| {d['a']} | {d['b']} | {d['mean']:+.3f} +- {d['sd']:.3f} ({d['a_better_on']} of {d['n']}) |")
        lines.append("")
    return lines


def bar_table(doc: dict) -> list[str]:
    """The bar of the development mode, one line per test set: primary score on the whole development part and on the validation part."""
    lines = ["| test set | primary score | best filter (optimistic on the training part) | U-Net, NULL SET only (no anatomy) | U-Net, earlier simulator only "
             "| U-Net, all real labels |", "|---|---|---|---|---|---|"]
    for group in ("main", "octa500"):
        for test, block in doc[group].items():
            rows = block["rows"]

            def cell(r: dict | None) -> str:
                if r is None:
                    return "not made"
                if r["stage"] == "supervised":
                    return f"validation part {_part_cell(r, 'val')}; {r['steps']} steps (no score on the training part)"
                how = f" ({r['method'].split(': ')[1]})" if r["stage"] == "filter" else f"; {r['steps']} steps, seed{'s' if len(r['seeds']) > 1 else ''} {report.seeds_cell(r)}"
                return f"{_part_cell(r, 'all')}; validation part {_part_cell(r, 'val')}{how}"

            lines.append(f"| {test} | {report.COL_NAMES[block['primary']]} | {cell(report.best_filter(rows))} "
                         f"| {cell(report.pick(rows, 'simulated', 'unet', role='null'))} | {cell(report.pick(rows, 'simulated', 'unet', tag=report.EARLIER))} "
                         f"| {cell(report.pick(rows, 'supervised', 'unet'))} |")
    return lines


def overview(doc: dict) -> list[str]:
    """Every simulated set of the development mode on one line: its primary score on the whole development part of each test."""
    blocks = {test: b for group in ("main", "octa500") for test, b in doc[group].items()}
    keys: list[tuple] = []
    for b in blocks.values():
        for r in b["rows"]:
            key = (r["role"] != "null", r["tag"] != report.EARLIER, r["tag"], r["net"], r["steps"])
            if r["stage"] == "simulated" and key not in keys:
                keys.append(key)
    lines = ["| set | network | steps | " + " | ".join(f"{test}, {report.COL_NAMES[b['primary']]}" for test, b in blocks.items()) + " |",
             "|---|---|---|" + "---|" * len(blocks)]

    def cell(r: dict | None) -> str:
        if r is None:
            return "-"
        a = r["primary_by_part"]["all"]
        return f"{a['mean']:.3f}" + (f" +- {a['sd']:.3f} ({len(r['seeds'])} seeds)" if "per_seed" in a else "")

    best = {test: report.best_filter(b["rows"]) for test, b in blocks.items()}
    lines.append("| best filter (optimistic: see below) | - | - | " + " | ".join(cell(best[test]) for test in blocks) + " |")
    for _, _, tag, net, steps in sorted(keys):
        found = {test: next((r for r in b["rows"] if r["stage"] == "simulated" and (r["tag"], r["net"], r["steps"]) == (tag, net, steps)), None) for test, b in blocks.items()}
        role = next(r["role"] for r in found.values() if r is not None)
        lines.append(f"| {report.set_words(tag, role)} | {net} | {steps} | " + " | ".join(cell(found[test]) for test in blocks) + " |")
    return lines


def markdown(doc: dict) -> str:
    lines = [
        "# Development mode: simulated sets on the real training and validation parts",
        "",
        f"Written {doc['written']} by `code/report_dev.py` from the records in `runs_dev/`. These are NOT the test tables",
        "(`results.md`): every row here was scored on the real training and validation parts of its set, and no test image",
        "was read for it. A network trained on simulated images has seen no real label, so these parts are unseen data for",
        "it; they serve while a simulator is being built and its sets are compared. The test parts are kept for the final",
        "comparison of a few chosen sets (`evaluate_simulated.py` without `--dev`). How to read the numbers: `protocol.md`,",
        "sections 6 and 9.4.",
        "",
        "- Every value is a mean +- a standard deviation: over the development images for a row with one seed; for a row with",
        "  several seeds the mean over its seeds +- the standard deviation over the seeds, and in square brackets the mean",
        "  standard deviation over the images.",
        "- Compare sets at the same number of steps (column \"steps\") and with two or three seeds. On the test parts another",
        "  seed moved the earlier simulator's rows by 0.002 to 0.005 Dice and three times the steps by about a point (protocol,",
        "  section 4): a difference under a point between two sets is nothing. The trainings of the null set differ more",
        "  from each other than that (the tables below; protocol, section 9.4).",
        "- The filter's parameters were searched on images of the training part, so its score there is optimistic; its score",
        "  on the validation part is clean. The best filter is the one whose search scored higher on its training images.",
        "- The NULL SET holds no anatomy (random bright curves on noise, `code/make_null_set.py`). What a set scores above it is",
        "  what the set's anatomy and appearance are worth on that test; what it scores below it is worse than nothing.",
        "- The network trained on all real labels has no development score: it was trained on the training part. Its primary",
        "  score on the validation part (where its threshold was chosen) is given for orientation.",
        "",
        "## The bar",
        "",
        "Primary score on the whole development part, then on the validation part.",
        "",
    ]
    lines += bar_table(doc)
    lines += ["", "## Every set on one line", "",
              "Primary score on the whole development part (a set with several seeds: mean over the seeds +- the standard deviation between them).", ""]
    lines += overview(doc) + ["", "## Tables", ""]
    for group in ("main", "octa500"):
        for test, block in doc[group].items():
            lines += table(block, test)
    return "\n".join(lines)


def comparison_lines(doc: dict, tag: str) -> list[str]:
    """Short text table for the terminal: one simulated set beside the bar of the development mode."""
    out = ["DEVELOPMENT MODE: scored on the real training and validation parts; the test parts were not read."]
    missing = []
    for group in ("main", "octa500"):
        for test, block in doc[group].items():
            name = report.COL_NAMES[block["primary"]]
            n = block["n_images"]
            out.append(f"{test}  ({name}: whole development part of {n['train'] + n['val']} images | training part | validation part)")
            for r in block["rows"]:
                mark = "*" if tag and r.get("tag") == tag else " "
                how = "" if r["stage"] == "filter" else f"  [{r['steps']} steps, seeds {report.seeds_cell(r)}]"
                note = "  (optimistic on the training part)" if r["stage"] == "filter" else ""
                out.append(f" {mark} {r['method'][:70]:70s} {_part_cell(r, 'all'):>22s} | {_part_cell(r, 'train'):>22s} | {_part_cell(r, 'val'):>22s}{how}{note}")
            for d in block["paired_differences"]:
                if tag and f"'{tag}'" in d["a"]:
                    out.append(f"   {d['a']} minus {d['b']}, same images: {d['mean']:+.3f} +- {d['sd']:.3f} (better on {d['a_better_on']} of {d['n']})")
            rows = block["rows"]
            if report.best_filter(rows) is None or report.pick(rows, "simulated", "unet", role="null") is None or report.pick(rows, "simulated", "unet", tag=report.EARLIER) is None:
                missing.append(test)
            out.append("")
    if missing:
        out.append(f"The bar of the development mode is not complete for {', '.join(missing)}: run_all.py --only dev_bar makes it (no training where the weights are saved).")
    return out


def write() -> dict:
    doc = build()
    (paths.EVAL / "results_dev.json").write_text(json.dumps(doc, indent=1))
    (paths.EVAL / "results_dev.md").write_text(markdown(doc))
    return doc


if __name__ == "__main__":
    write()
    print("wrote", paths.EVAL / "results_dev.json", "and", paths.EVAL / "results_dev.md")

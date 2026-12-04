"""Write eval/protocol.md from code/protocol_template.md and code/protocol_parts/*.md.

    python -I fill_protocol.py

The sentences are written by hand in the template and the parts; the numbers in them are read from
results.json and the small JSON files beside it, so that the protocol cannot disagree with the
tables. Run report.py first. Can be run again at any time. `render()` returns the text without
writing it; check_protocol.py uses it to test that the file on disk is the present one.

Sentences that say WHICH runs exist (the full-resolution network, the runs that were left out) are
made here from results.json as well, because they change when a run is added.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402
import report  # noqa: E402

TESTS = ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m")
FILTERS = (("adaptive_threshold", "adaptive threshold", "ADAPT"), ("vesselness", "vesselness filter", "VESSEL"))
TWO_STEP = "filter_search_two_step"  # folder under runs_superseded/ with the filter records of the search in two steps
NULL_TAG = "nullcurves"
BAR_TAGS = ("kreitner", "kreitnerstroke", NULL_TAG)  # the simulated sets of the bar; every other tag in runs_dev/ is a set that was evaluated since
NAMES = {"giarratano": "Giarratano", "rose1_svc": "ROSE-1 superficial", "rose1_dvc": "ROSE-1 deep", "octa500_3m": "OCTA-500"}
READING_ORDER = ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc")  # the order of the sentences in the text
KS = (1, 2, 5, 10, 20)


def load_doc() -> dict:
    return json.loads((paths.EVAL / "results.json").read_text())


def block(doc: dict, test: str) -> dict:
    return doc["octa500" if test.startswith("octa500") else "main"][test]


def row(doc: dict, test: str, stage: str, net: str | None = None, contains: str = "") -> dict | None:
    for r in block(doc, test)["rows"]:
        if r["stage"] == stage and (net is None or r["net"] == net) and contains in r["method"]:
            return r
    return None


def net_row(doc: dict, test: str, stage: str, net: str) -> dict | None:
    """The row of one network on all real labels ("supervised") or on the earlier simulator's set ("simulated")."""
    return row(doc, test, stage, net, "'kreitner'" if stage == "simulated" else "")


def best_filter(doc: dict, test: str) -> dict:
    """The filter whose search scored higher on its training images (report.best_filter): no test image chooses it."""
    return report.best_filter(block(doc, test)["rows"])


def null_row(doc: dict, test: str, net: str = "unet") -> dict | None:
    """The row of the null set (the set without anatomy) for one network."""
    return report.pick(block(doc, test)["rows"], "simulated", net, role="null")


def load_dev_doc() -> dict:
    p = paths.EVAL / "results_dev.json"
    return json.loads(p.read_text()) if p.exists() else {"main": {}, "octa500": {}}


def dev_block(dev: dict, test: str) -> dict | None:
    return dev["octa500" if test.startswith("octa500") else "main"].get(test)


def two_step(test: str, method: str) -> dict | None:
    """The filter record of the search in two steps (before 3 December 2026, 03:43), kept under another name."""
    p = paths.EVAL / "runs_superseded" / TWO_STEP / f"filter_twostep__{test}__{method}.json"
    return json.loads(p.read_text()) if p.exists() else None


def paired_row(doc: dict, test: str, a: str, b_starts: str) -> dict | None:
    for d in block(doc, test)["paired_differences"]:
        if d["a"] == a and d["b"].startswith(b_starts):
            return d
    return None


def pm(ms: dict | None, digits: int = 3) -> str:
    return "not run" if ms is None else f"{ms['mean']:.{digits}f}"


def v(doc: dict, test: str, stage: str, key: str, net: str | None = None, contains: str = "", digits: int = 3) -> str:
    r = row(doc, test, stage, net, contains)
    if r is None or r["scores"].get(key) is None:
        return "not run"
    return f"{r['scores'][key]['mean']:.{digits}f}"


def few_row(doc: dict, test: str, k: int, init: str) -> dict | None:
    for r in block(doc, test)["few_labels"]:
        if r["k"] == k and r["init"] == init:
            return r
    return None


def few(doc: dict, test: str, k: int, init: str, key: str | None = None) -> str:
    r = few_row(doc, test, k, init)
    return "not run" if r is None else f"{r['scores'][key or block(doc, test)['primary']]['mean']:.3f}"


def gain_row(doc: dict, test: str, k: int, init: str = "kreitner") -> dict | None:
    for g in block(doc, test)["few_label_gains"]:
        if g["k"] == k and g["init"] == init:
            return g
    return None


def gain(doc: dict, test: str, k: int, key: str | None = None, init: str = "kreitner") -> str:
    g = gain_row(doc, test, k, init)
    key = key or block(doc, test)["primary"]
    return "not run" if g is None else f"{g['gain'][key]['mean']:+.3f} +- {g['gain'][key]['sd']:.3f}"


def extra(name: str) -> dict | None:
    p = paths.RUNS / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def signed(x: float, digits: int = 3) -> str:
    """A difference with its sign; one that rounds to nothing is written without a sign."""
    return f"{0.0:.{digits}f}" if round(x, digits) == 0 else f"{x:+.{digits}f}"


def join(items: list[str]) -> str:
    if len(items) <= 1:
        return "".join(items)
    return ", ".join(items[:-1]) + " and " + items[-1]


def frnet_state(doc: dict) -> dict[str, tuple[bool, bool]]:
    """For each test set: is there a row of the full-resolution network on all labels, and on the simulated set?"""
    return {t: (net_row(doc, t, "supervised", "frnet") is not None, net_row(doc, t, "simulated", "frnet") is not None) for t in TESTS}


def frnet_sentence(doc: dict) -> str:
    """Which runs of the full-resolution network exist, as one sentence."""
    state = frnet_state(doc)
    both = [NAMES[t] for t in READING_ORDER if state[t] == (True, True)]
    sup_only = [NAMES[t] for t in READING_ORDER if state[t] == (True, False)]
    sim_only = [NAMES[t] for t in READING_ORDER if state[t] == (False, True)]
    none = [NAMES[t] for t in READING_ORDER if state[t] == (False, False)]
    if not (sup_only or sim_only or none):
        return "It was run both ways on all four."
    parts = []
    if both:
        parts.append(f"both ways on {join(both)}")
    if sup_only:
        parts.append(f"on all real labels but not on the earlier simulator's set on {join(sup_only)}")
    if sim_only:
        parts.append(f"on the earlier simulator's set but not on all real labels on {join(sim_only)}")
    if none:
        parts.append(f"not at all on {join(none)}")
    return "It was run " + "; ".join(parts) + "."


def networks_sentence(doc: dict) -> str:
    """How far the two networks are apart where both were run, and whether they order the methods alike."""
    diffs, alike, compared = [], [], []
    for t in READING_ORDER:
        p = block(doc, t)["primary"]
        rows = {(s, n): net_row(doc, t, s, n) for s in ("supervised", "simulated") for n in ("unet", "frnet")}
        for s in ("supervised", "simulated"):
            if rows[(s, "unet")] and rows[(s, "frnet")]:
                diffs.append(rows[(s, "frnet")]["scores"][p]["mean"] - rows[(s, "unet")]["scores"][p]["mean"])
        if all(rows.values()):
            f = best_filter(doc, t)["scores"][p]["mean"]
            order = [tuple(sorted(("filter", "simulated", "supervised"),
                                  key=lambda m: f if m == "filter" else rows[(m, n)]["scores"][p]["mean"])) for n in ("unet", "frnet")]
            alike.append(order[0] == order[1])
            compared.append(NAMES[t])
    if not diffs:
        return "The full-resolution network was not run, so the two networks cannot be compared."
    lo, hi = min(diffs), max(diffs)
    text = (f"Where both networks were run ({len(diffs)} pairs of rows) the full-resolution network is {lo:+.3f} to {hi:+.3f} "
            "from the U-Net in the primary score")
    if compared:
        text += (f", and on {join(compared)}, where both have both rows, the two put best filter, earlier simulator and all labels in "
                 + ("the same order" if all(alike) else "an order that differs on " + join([c for c, a in zip(compared, alike) if not a])))
    return text + "."


LAST_QUEUE = [(t, s) for t in ("octa500_3m", "rose1_svc", "rose1_dvc") for s in ("supervised", "simulated")]  # stage 7 of run_all.py


def run_name(test: str, stage: str, net: str = "frnet") -> str:
    return f"sup__{test}__{net}__s0" if stage == "supervised" else f"sim__kreitner__{test}__{net}__s0"


def last_queue_sentence(doc: dict) -> str:
    """Which of the six runs of the last queue (the full-resolution network on three sets) have a record."""
    done = [run_name(t, s) for t, s in LAST_QUEUE if net_row(doc, t, s, "frnet") is not None]
    missing = [run_name(t, s) for t, s in LAST_QUEUE if net_row(doc, t, s, "frnet") is None]
    failed = [n for n in (doc.get("not_run") or []) if "(failed" in n]
    code = lambda names: ", ".join("`" + n + "`" for n in names)  # noqa: E731
    if not missing:
        text = "Of its six runs all were made."
    elif not done:
        text = f"Of its six runs none has a record ({code(missing)})."
    else:
        word = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five"}
        text = (f"Of its six runs {word[len(done)]} {'was' if len(done) == 1 else 'were'} made ({code(done)}) and {word[len(missing)]} "
                f"{'was' if len(missing) == 1 else 'were'} not ({code(missing)}).")
    if failed:
        text += " Failed: " + "; ".join(failed) + "."
    return text


def first_rate_gains() -> dict[int, dict[str, list[float]]]:
    """Giarratano, pre-trained minus scratch on the same draw (Dice on the test regions), per k:

    "first" with the first rate for training further (1e-3; records in runs_superseded/finetune_lr1e-3),
    "final" with the rate of the tables (3e-4), for the draws that the first rate was run on.
    """
    folder = paths.EVAL / "runs_superseded" / "finetune_lr1e-3"
    out: dict[int, dict[str, list[float]]] = {}
    for k in KS:
        d = out.setdefault(k, {"first": [], "final": []})
        for p in sorted(folder.glob(f"few__giarratano__unet__k{k}__d*__kreitner.json")):
            first = json.loads(p.read_text())
            final = json.loads((paths.RUNS / p.name).read_text())
            scratch = json.loads((paths.RUNS / p.name.replace("__kreitner", "__scratch")).read_text())
            if abs(first["lr"] - 1e-3) > 1e-12 or abs(final["lr"] - 3e-4) > 1e-12 or first["train_ids"] != scratch["train_ids"]:
                raise ValueError(f"{p.name}: not the runs this sentence is about")
            base = scratch["summary"]["dice"]["mean"]
            d["first"].append(first["summary"]["dice"]["mean"] - base)
            d["final"].append(final["summary"]["dice"]["mean"] - base)
    return out


def superseded_max_difference() -> float:
    """Largest change of a mean Dice between a row of the first start of the queue (runs_superseded/) and the present row.

    The deep complex is left out: its two all-label runs are the pair of section 4 (0.600 and 0.627 in cl-F1@3).
    """
    worst = 0.0
    for p in sorted((paths.EVAL / "runs_superseded").glob("*.json")):
        now = paths.RUNS / p.name
        if p.name.startswith("filter__"):  # the rows of that evening's second start, which the joint search has replaced since
            now = paths.EVAL / "runs_superseded" / TWO_STEP / p.name.replace("filter__", "filter_twostep__")
        if p.name.startswith("_") or "rose1_dvc" in p.name or not now.exists():
            continue
        a, b = json.loads(p.read_text()), json.loads(now.read_text())
        worst = max(worst, abs(a["summary"]["dice"]["mean"] - b["summary"]["dice"]["mean"]))
    return worst


def filter_before_after() -> str:
    """Markdown table: every filter row under the search in two steps and under the joint search (training score, test score)."""
    lines = ["| set | filter | score on the training images: two steps -> joint | test score: two steps -> joint | test images on which the joint row is better "
             "| parameters now (cut, smallest component) |", "|---|---|---|---|---|---|"]
    for test in READING_ORDER:
        for method, name, _ in FILTERS:
            old, new = two_step(test, method), extra(f"filter__{test}__{method}")
            if old is None or new is None:
                continue
            key = new["primary"]
            was = {r["sid"]: r[key] for r in old["per_image"]}
            better = sum(r[key] > was[r["sid"]] for r in new["per_image"])
            same = (old["params"], old["cut"], old["min_size"]) == (new["params"], new["cut"], new["min_size"])
            params = ", ".join(f"{k} {v}" for k, v in new["params"].items())
            lines.append(f"| {NAMES[test]} ({'Dice' if key == 'dice' else 'cl-F1@3'}) | {name.replace(' filter', '')} | {old['train_score']:.3f} -> {new['train_score']:.3f} "
                         f"| {old['summary'][key]['mean']:.3f} -> {new['summary'][key]['mean']:.3f} | "
                         + ("the same parameters" if same else f"{better} of {len(new['per_image'])}") + f" | {params} ({new['cut']}, {new['min_size']} px) |")
    return "\n".join(lines)


def dev_tables(doc: dict, dev: dict) -> dict[str, str]:
    """The bar of the development mode as a table, and the same methods on development part and test part side by side."""
    bar = ["| set, primary score | best filter: whole development part / validation part | NULL SET, U-Net | earlier simulator, U-Net "
           "| all real labels, U-Net: validation part |", "|---|---|---|---|---|"]
    both = ["| set | method | development part (training and validation) | test part |", "|---|---|---|---|"]
    seeds: list[str] = []
    searched: list[str] = []
    gaps: list[tuple[float, str]] = []
    units = {"giarratano": "regions", "rose1_svc": "images", "rose1_dvc": "images", "octa500_3m": "eyes"}
    for test in READING_ORDER:
        b = dev_block(dev, test)
        if b is None:
            continue
        rows, p = b["rows"], b["primary"]
        name = report.COL_NAMES[p]

        def cell(r: dict | None) -> str:
            if r is None:
                return "not made"
            a, v = r["primary_by_part"].get("all"), r["primary_by_part"]["val"]
            if a is None:
                return f"{v['mean']:.3f}"
            more = f" ({len(r['seeds'])} seeds, +- {a['sd']:.3f} between them)" if r.get("seeds") and len(r["seeds"]) > 1 else ""
            return f"{a['mean']:.3f} / {v['mean']:.3f}{more}"

        filt, null = report.best_filter(rows), report.pick(rows, "simulated", "unet", role="null")
        if filt is not None:
            rec = json.loads((paths.RUNS_DEV / f"{filt['run']}.json").read_text())
            used, n_train = rec["n_dev_images_used_by_the_search"], b["n_images"]["train"]
            searched.append((f"all {n_train} {units[test]}" if used == n_train else f"{used} of the {n_train} {units[test]}") + f" of {NAMES[test]}")
        sim, sup = report.pick(rows, "simulated", "unet", tag=report.EARLIER), report.pick(rows, "supervised", "unet")
        bar.append(f"| {NAMES[test]}, {name} | {cell(filt)}" + (f" ({filt['method'].split(': ')[1]})" if filt else "") + f" | {cell(null)} | {cell(sim)} | {cell(sup)} |")
        tb = block(doc, test)["rows"]
        for label, d, t in (("best filter", filt, report.best_filter(tb)), ("NULL SET, U-Net", null, report.pick(tb, "simulated", "unet", role="null")),
                            ("earlier simulator, U-Net", sim, report.pick(tb, "simulated", "unet", tag=report.EARLIER)),
                            ("earlier simulator, full-resolution network", report.pick(rows, "simulated", "frnet", tag=report.EARLIER),
                             report.pick(tb, "simulated", "frnet", tag=report.EARLIER)),
                            ("earlier simulator with the stroke label, U-Net", report.pick(rows, "simulated", "unet", tag="kreitnerstroke"),
                             report.pick(tb, "simulated", "unet", tag="kreitnerstroke"))):
            if d is None or t is None:
                continue
            a = d["primary_by_part"]["all"]
            seed0 = f"{a['per_seed'][d['seeds'].index(0)]:.3f} (seed 0; {len(d['seeds'])} seeds: {a['mean']:.3f})" if "per_seed" in a and 0 in d["seeds"] else f"{a['mean']:.3f}"
            both.append(f"| {NAMES[test]}, {name} | {label} | {seed0} | {t['scores'][p]['mean']:.3f} |")
            dev_value = a["per_seed"][d["seeds"].index(0)] if "per_seed" in a and 0 in d["seeds"] else a["mean"]
            gaps.append((dev_value - t["scores"][p]["mean"], f"{label} on {NAMES[test]}"))
        for r in rows:
            a = r["primary_by_part"].get("all")
            if r["stage"] == "simulated" and a and "per_seed" in a:
                what = "null set" if r["role"] == "null" else ("earlier simulator" if r["tag"] == report.EARLIER else f"set '{r['tag']}'")
                seeds.append(f"{NAMES[test]}, {what}, seeds {join([str(x) for x in r['seeds']])}: " + " / ".join(f"{x:.3f}" for x in a["per_seed"])
                             + f" (SD {a['sd']:.3f})")
    if seeds:
        sentence = ("The spread between trainings on the development parts (U-Net, 2,000 steps; the primary score of each seed on the whole "
                    "development part, then the standard deviation between the seeds): " + "; ".join(seeds) + ".")
    else:
        sentence = "No row of the development tables has more than one seed yet."
    out: dict[str, str] = {}
    for test in TESTS:  # the two simulated-only rows of the bar on the whole development part, with their seeds
        b = dev_block(dev, test)
        for tag, r in (("NULL", report.pick(b["rows"], "simulated", "unet", role="null") if b else None),
                       ("SIM", report.pick(b["rows"], "simulated", "unet", tag=report.EARLIER) if b else None)):
            a = r["primary_by_part"]["all"] if r else None
            out[f"{test.upper()}_DEV_{tag}_UNET"] = ("not made" if a is None else f"{a['mean']:.3f} +- {a['sd']:.3f} over {len(r['seeds'])} seeds" if "per_seed" in a
                                                     else f"{a['mean']:.3f} with one seed")
    if gaps:
        low, high = min(gaps), max(gaps)
        gap = (f"Development part minus test part lies between {low[0]:+.3f} ({low[1]}) and {high[0]:+.3f} ({high[1]}) over these {len(gaps)} rows; "
               f"for half of the rows the two parts are {sorted(abs(g[0]) for g in gaps)[len(gaps) // 2]:.3f} apart or less. The order of filter, null set and "
               "earlier simulator is the same on both parts wherever two of them are more than a point apart.")
    else:
        gap = "The bar of the development mode has not been computed."
    return {"DEV_BAR_TABLE": "\n".join(bar), "DEV_TEST_TABLE": "\n".join(both), "DEV_SEEDS": sentence, "DEV_TEST_GAP": gap,
            "DEV_FILTER_SEARCHED": join(searched) if searched else "not made", **out}


def revision_values(doc: dict) -> dict[str, str]:
    """The values of the third session: the joint filter search, the null set, the development mode, seeds."""
    values: dict[str, str] = {}
    for test in TESTS:
        t = test.upper()
        best = best_filter(doc, test)
        p = block(doc, test)["primary"]
        values[f"{t}_BEST_NAME"] = best["method"].split(": ")[1].replace("multi-scale vesselness", "vesselness filter")
        for key in ("dice", "cldice", "cl_f1", "cl_f1_t1", "cl_recall", "zone_cl_f1", "dice_rose_tol", "pred_fraction"):
            values[f"{t}_BEST_{key.upper()}"] = pm(best["scores"].get(key))
        null = null_row(doc, test)
        for key in ("dice", "cldice", "cl_f1", "cl_f1_t1", "cl_recall", "cl_precision", "zone_cl_f1", "dice_rose_tol", "pred_fraction", "label_fraction"):
            values[f"{t}_NULL_UNET_{key.upper()}"] = pm(null["scores"].get(key)) if null else "not run"
        # the row of seed 0 of the earlier simulator's U-Net: the network that the few-label runs continue. The sentences on that
        # network (section 7; the last row of the few-label table and the paragraph under it in section 9.3) quote these values,
        # so that they stay true when the row of the tables becomes a mean over several seeds
        rec0 = extra(f"sim__kreitner__{test}__unet__s0")
        values[f"{t}_SIM0_UNET_DICE"] = f"{rec0['summary']['dice']['mean']:.3f}" if rec0 else "not run"
        values[f"{t}_SIM0_UNET_PRIMARY"] = f"{rec0['summary'][p]['mean']:.3f}" if rec0 else "not run"
        for method, _, tag in FILTERS:
            old = two_step(test, method)
            values[f"{t}_{tag}_OLD_PRIMARY"] = f"{old['summary'][p]['mean']:.3f}" if old else "not kept"
        for net in ("unet", "frnet"):
            d = paired_row(doc, test, f"{net}, earlier simulator only", "best filter")
            if d:
                values[f"{t}_{net.upper()}_BELOW_FILTER"] = f"{-d['primary']['mean']:.3f}"
                values[f"{t}_{net.upper()}_WINS"] = f"{d['primary']['a_better_on']} of the {d['primary']['n']}"
                values[f"{t}_{net.upper()}_FILTER_WINS"] = f"{d['primary']['n'] - d['primary']['a_better_on']} of the {d['primary']['n']}"
                values[f"{t}_{net.upper()}_BELOW_FILTER_POINTS"] = f"{-100 * d['primary']['mean']:.1f}"
        d = paired_row(doc, test, "unet, null set", "best filter")
        if d:
            values[f"{t}_NULL_BELOW_FILTER"] = f"{-d['primary']['mean']:.3f}"
            values[f"{t}_NULL_WINS"] = f"{d['primary']['a_better_on']} of the {d['primary']['n']}"
        d = paired_row(doc, test, "unet, earlier simulator only", f"unet, null set '{NULL_TAG}'")  # the harness's own null set, whatever others have rows
        if d:
            values[f"{t}_SIM_ABOVE_NULL"] = f"{d['primary']['mean']:+.3f} +- {d['primary']['sd']:.3f}"
            values[f"{t}_SIM_ABOVE_NULL_POINTS"] = f"{100 * d['primary']['mean']:.1f}"
            values[f"{t}_SIM_BEATS_NULL"] = f"{d['primary']['a_better_on']} of the {d['primary']['n']}"
            values[f"{t}_SIM_ABOVE_NULL_CLDICE"] = f"{d['cldice']['mean']:+.3f}"
        for k in KS:
            values[f"{t}_FEW{k}_NULL"] = few(doc, test, k, NULL_TAG)
            values[f"{t}_NULLGAIN{k}"] = gain(doc, test, k, init=NULL_TAG)
            pair = [g for g in block(doc, test).get("few_label_pairs", []) if (g["k"], g["a"], g["b"]) == (k, "kreitner", NULL_TAG)]
            values[f"{t}_PAIR{k}"] = f"{pair[0]['difference'][p]['mean']:+.3f} +- {pair[0]['difference'][p]['sd']:.3f}" if pair else "not run"
    # the full-resolution network on OCTA-500 against the filter row of the search in two steps (what the earlier text called "level")
    old, frn = two_step("octa500_3m", "adaptive_threshold"), extra("sim__kreitner__octa500_3m__frnet__s0")
    if old and frn:
        was = {r["sid"]: r["dice"] for r in old["per_image"]}
        d = [r["dice"] - was[r["sid"]] for r in frn["per_image"]]
        values["OCTA500_FRNET_BELOW_OLD_FILTER"] = f"{-sum(d) / len(d):.3f}"
    # the quick null set of the check of the harness (its records lie in the check's own copy of the folder)
    quick = paths.EVAL / "check" / "out" / "shadow_root" / "eval" / "runs"
    for test in TESTS:
        q = quick / f"sim__auditfake__{test}__unet__s0.json"
        rec = json.loads(q.read_text()) if q.exists() else None
        for key in ("dice", "cl_f1"):
            values[f"CHECK_NULL_{test.upper()}_{key.upper()}"] = f"{rec['summary'][key]['mean']:.3f}" if rec else "not kept"
        if test == "giarratano":
            values["CHECK_NULL_ALL_FRACTION"] = f"{rec['sim_label_fraction']:.2f}" if rec else "not kept"
    # ... and what its pre-training cost against scratch with few labels on Giarratano (mean over its three draws, per k)
    losses = []
    for k in KS:
        d = []
        for draw in range(3):
            a, b = quick / f"few__giarratano__unet__k{k}__d{draw}__auditfake.json", paths.RUNS / f"few__giarratano__unet__k{k}__d{draw}__scratch.json"
            if a.exists() and b.exists():
                d.append(json.loads(a.read_text())["summary"]["dice"]["mean"] - json.loads(b.read_text())["summary"]["dice"]["mean"])
        if len(d) == 3:
            losses.append(-100 * sum(d) / 3)
    values["CHECK_NULL_FEW_LOSS"] = f"{min(losses):.1f} to {max(losses):.1f}" if len(losses) == len(KS) else "not kept"
    several = [f"{r['method'].split(': ')[1].split(' only')[0]} on {NAMES[test]} ({r['net']}, seeds {join([str(x) for x in r['seeds']])})"
               for test in READING_ORDER for r in block(doc, test)["rows"] if r["stage"] == "simulated" and len(r["seeds"]) > 1]
    values["TEST_SEEDS"] = ("All rows of the test tables have one seed so far (the bar of the development mode has more: section 9.4)." if not several else
                            "In the test tables these rows have several seeds: " + "; ".join(several) + ".")
    values["FILTER_BEFORE_AFTER"] = filter_before_after()
    # filter rows whose smallest component is the largest size the grid offers
    import filters as _filters

    edge = [f"{name.replace(' filter', '')} on {NAMES[test]}" for test in READING_ORDER for method, name, _ in FILTERS
            if (extra(f"filter__{test}__{method}") or {}).get("min_size") == max(_filters.MIN_SIZES)]
    values["FILTER_EDGE"] = ("No row ends at the largest component size of the grid." if not edge else
                             f"The joint search ends at the largest component size that the grid offers ({max(_filters.MIN_SIZES)} px) for the "
                             + join(edge) + ".")
    # what the check of the harness measured for the rows "simulated set only": seeds and training length (its records)
    audit = paths.EVAL / "check" / "out" / "extra_runs"

    def audit_dice(test: str, seed: int, steps: int) -> float | None:
        q = audit / f"audit__sim__kreitner__{test}__unet__s{seed}__steps{steps}.json"
        return json.loads(q.read_text())["summary"]["dice"]["mean"] if q.exists() else None

    sds = []
    for test, tag in (("octa500_3m", "OCTA"), ("giarratano", "GIA")):
        base = extra(f"sim__kreitner__{test}__unet__s0")["summary"]["dice"]["mean"]
        others, long = [audit_dice(test, sd, 2000) for sd in (1, 2)], audit_dice(test, 0, 6000)
        if None in others or long is None:
            values[f"CHECK_SEEDS_{tag}"] = values[f"CHECK_STEPS_{tag}"] = values[f"CHECK_STEPS_{tag}_DIFF"] = "not kept"
            continue
        three = [base] + others
        mean = sum(three) / 3
        sds.append((sum((x - mean) ** 2 for x in three) / 2) ** 0.5)
        values[f"CHECK_SEEDS_{tag}"] = " / ".join(f"{x:.3f}" for x in three)
        values[f"CHECK_STEPS_{tag}"] = f"{long:.3f}"
        values[f"CHECK_STEPS_{tag}_DIFF"] = f"{100 * (long - base):+.1f}"
    values["CHECK_SEED_SD_MIN"], values["CHECK_SEED_SD_MAX"] = (f"{min(sds):.3f}", f"{max(sds):.3f}") if sds else ("not kept", "not kept")
    # memory of the third session's queue
    log = paths.EVAL / "logs" / "queue_memory_third_session.log"
    peaks = [int(m) for m in re.findall(r"rss_kB (\d+)", log.read_text())] if log.exists() else []
    values["THIRD_MEMORY"] = (f"The queue's process stayed below {-(-max(peaks) // 100000) / 10:.1f} GB (`logs/queue_memory_third_session.log`)."
                              if peaks else "The memory of the filter queue was not logged.")
    values.update(dev_tables(doc, load_dev_doc()))
    # the null set as it lies on disk
    meta_path = paths.SIMSETS / "null_curves" / "meta.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        order = ("all", "large", "thick", "thin")
        values["NULL_N"] = str(meta["n_images"])
        values["NULL_CURVES"] = f"{sum(meta['mean_curves_per_image'].values()):.0f}"
        values["NULL_TARGETS"] = ", ".join(f"`{k}` {meta['label_fractions_of_real_training_parts'][k]:.3f}" for k in order)
        values["NULL_FRACTIONS"] = ", ".join(f"{meta['label_fractions'][k]:.3f}" for k in order)

    def minutes(pattern: str, folder: Path = paths.RUNS) -> tuple[str, int]:
        recs = [json.loads(q.read_text()) for q in sorted(folder.glob(pattern))]
        return f"{sum(r.get('train_time_s', r.get('search_time_s', 0.0)) + r['eval_time_s'] for r in recs) / 60:.0f}", len(recs)

    def bar_records() -> list[dict]:
        """The development records of the bar's simulated sets. Sets evaluated since (any other tag) are not the bar: counted
        with it, they made the sentences of section 8 on the third session's queue false after the first new set."""
        recs = [json.loads(q.read_text()) for q in sorted(paths.RUNS_DEV.glob(f"{paths.DEV_PREFIX}sim__*.json"))]
        return [r for r in recs if r["sim_tag"] in BAR_TAGS]

    values["NULL_SIM_MIN"], n_null = minutes(f"sim__{NULL_TAG}__*__unet__s0.json")
    values["NULL_FEW_MIN"], n_null_few = minutes(f"few__giarratano__unet__k*__d*__{NULL_TAG}.json")
    values["NULL_RUNS"] = f"{n_null} and {n_null_few}"
    values["FILTER_SEARCH_MIN"], _ = minutes("filter__*.json")
    bar0 = [r for r in bar_records() if r["seed"] == 0]
    bar_filters = [json.loads(q.read_text()) for q in sorted(paths.RUNS_DEV.glob(f"{paths.DEV_PREFIX}filter__*.json"))]
    values["DEV_BAR_MIN"] = f"{sum(r.get('train_time_s', 0.0) + r['eval_time_s'] for r in bar0 + bar_filters) / 60:.0f}"
    values["DEV_BAR_RECORDS"] = str(len(bar0) + len(bar_filters))
    saved = [r["eval_time_s"] for r in bar_records() if r.get("weights_from_run")]
    values["DEV_SCORE_MIN_S"], values["DEV_SCORE_MAX_S"] = (f"{min(saved):.0f}", f"{max(saved):.0f}") if saved else ("not made", "not made")
    extra_seeds = [r for r in bar_records() if r["seed"] != 0]
    values["DEV_SEED_RUNS"] = str(len(extra_seeds))
    values["DEV_SEED_MIN"] = f"{sum(r['train_time_s'] + r['eval_time_s'] for r in extra_seeds) / 60:.0f}"
    return values


def build_values(doc: dict) -> dict[str, str]:
    shared = json.loads((paths.EVAL / "giarratano_shared_lines.json").read_text())
    det_path = paths.EVAL / "determinism_check.json"
    det = json.loads(det_path.read_text()) if det_path.exists() else None
    timing = subprocess.run([sys.executable, "-I", str(paths.CODE / "timing_table.py")], capture_output=True, text=True, check=True).stdout
    values = {
        "TIMING_TABLE": timing.strip(),
        "SHARED_DICE": f"{shared['all']['dice_pooled']:.3f}", "SHARED_KAPPA": f"{shared['all']['kappa']:.3f}",
        "SHARED_AGREE": f"{100 * shared['all']['pixel_agreement']:.1f}", "SHARED_TEST_DICE": f"{shared['test_side']['dice_pooled']:.3f}",
        "TOTAL_MIN": f"{doc['timing']['total_s'] / 60:.0f}",
        "FRNET_RAN": frnet_sentence(doc),
        "NETWORKS_AGREE": networks_sentence(doc),
        "LAST_QUEUE": last_queue_sentence(doc),
    }
    for test in TESTS:
        t = test.upper()
        for stage, tag in (("supervised", "SUP"), ("simulated", "SIM")):
            for net in ("unet", "frnet"):
                for key in ("dice", "cldice", "cl_f1", "cl_recall", "cl_precision", "zone_cl_f1", "zone_cl_precision", "dice_rose_tol",
                            "pred_fraction", "label_fraction", "cl_f1_t1", "zone_pred_fraction", "cl_recall_t1"):
                    values[f"{t}_{tag}_{net.upper()}_{key.upper()}"] = v(doc, test, stage, key, net, "'kreitner'" if stage == "simulated" else "")
        for method, tag in (("adaptive", "ADAPT"), ("vesselness", "VESSEL")):
            for key in ("dice", "cldice", "cl_f1", "dice_rose_tol", "pred_fraction", "zone_cl_f1", "cl_recall", "cl_f1_t1"):
                values[f"{t}_{tag}_{key.upper()}"] = v(doc, test, "filter", key, None, method)
        for k in KS:
            values[f"{t}_FEW{k}_SCRATCH"] = few(doc, test, k, "scratch")
            values[f"{t}_FEW{k}_PRE"] = few(doc, test, k, "kreitner")
            values[f"{t}_GAIN{k}"] = gain(doc, test, k)
            values[f"{t}_GAIN{k}_CLDICE"] = gain(doc, test, k, "cldice")
    values["STROKE_DICE"] = v(doc, "octa500_3m", "simulated", "dice", "unet", "'kreitnerstroke'")
    values["STROKE_CLDICE"] = v(doc, "octa500_3m", "simulated", "cldice", "unet", "'kreitnerstroke'")
    values["STROKE_PRED"] = v(doc, "octa500_3m", "simulated", "pred_fraction", "unet", "'kreitnerstroke'")
    stroke, sim, sup = (row(doc, "octa500_3m", s, "unet", c) for s, c in (("simulated", "'kreitnerstroke'"), ("simulated", "'kreitner'"), ("supervised", "")))
    if stroke and sim and sup:
        values["STROKE_GAIN_POINTS"] = f"{100 * (stroke['scores']['dice']['mean'] - sim['scores']['dice']['mean']):.1f}"
        values["SUP_GAP_POINTS"] = f"{100 * (sup['scores']['dice']['mean'] - sim['scores']['dice']['mean']):.0f}"
    values["SUPERSEDED_MAX_DIFF"] = f"{superseded_max_difference():.3f}"
    for tag, name in (("DVC3000", "extra__sup__rose1_dvc__unet__steps3000"), ("DVCPRE", "extra__sup_pretrained__rose1_dvc__unet")):
        rec = extra(name)
        for key in ("cl_f1", "cl_recall", "cl_precision", "dice_rose_tol", "zone_cl_f1", "pred_fraction"):
            values[f"EXTRA_{tag}_{key.upper()}"] = f"{rec['summary'][key]['mean']:.3f}" if rec else "not run"
    thick = extra("extra__sup__rose1_svc_thick__unet")
    values["THICK_DICE"] = f"{thick['summary']['dice']['mean']:.3f}" if thick else "not run"
    values["THICK_CLDICE"] = f"{thick['summary']['cldice']['mean']:.3f}" if thick else "not run"
    # pairs of few-label runs (k, draw) of ROSE-1 superficial in which pre-training lowered Dice
    per_draw = [d for k in KS for d in gain_row(doc, "rose1_svc", k)["gain"]["dice"]["per_draw"]]
    values["ROSE1_SVC_NEG_PAIRS"] = f"{sum(d < 0 for d in per_draw)} of the {len(per_draw)}"
    # how far one labelled 3 mm image (ten regions of Giarratano) is from all labels, in Dice points
    short = [100 * (row(doc, t, "supervised", "unet")["scores"]["dice"]["mean"] - few_row(doc, t, k, "scratch")["scores"]["dice"]["mean"])
             for t, k in (("giarratano", 10), ("octa500_3m", 1), ("rose1_svc", 1))]
    values["ONE_IMAGE_SHORT_MIN"], values["ONE_IMAGE_SHORT_MAX"] = f"{min(short):.1f}", f"{max(short):.1f}"
    # the first learning rate for training further, which was given up after these runs had been scored
    rate = first_rate_gains()
    n_first = sum(len(d["first"]) for d in rate.values())
    values["LR1E3_RUNS"] = {7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten"}.get(n_first, str(n_first))
    for k in KS:
        if len(rate[k]["first"]) == 2:  # both draws exist
            values[f"LR1E3_GAIN{k}"] = signed(sum(rate[k]["first"]) / 2)
            values[f"LR3E4_GAIN{k}"] = signed(sum(rate[k]["final"]) / 2)
    # what one evaluation of a simulated set cost here (the earlier simulator's set, U-Net)
    def cost(pattern: str) -> tuple[float, int]:
        recs = [json.loads(p.read_text()) for p in sorted(paths.RUNS.glob(pattern))]
        return sum(r["train_time_s"] + r["eval_time_s"] for r in recs) / 60, len(recs)

    sim_min, n_sim = cost("sim__kreitner__*__unet__s0.json")
    few_min, n_few = cost("few__*__unet__k*__d*__kreitner.json")
    if (n_sim, n_few) != (4, 60):
        raise ValueError(f"the sentence on cost in section 6 speaks of 4 and 60 runs, the records hold {n_sim} and {n_few}")
    values["SIM_UNET_MIN"], values["FEW_PRE_MIN"] = f"{sim_min:.0f}", f"{few_min:.0f}"
    # OCTA-500: the network trained on the earlier simulator's set against the better filter, per network
    for d in block(doc, "octa500_3m")["paired_differences"]:
        if d["a"].endswith("earlier simulator only") and d["b"].startswith("best filter"):
            net = d["a"].split(",")[0].upper()
            values[f"OCTA500_{net}_BELOW_FILTER"] = f"{-d['primary']['mean']:.3f}"
            values[f"OCTA500_{net}_WINS"] = f"{d['primary']['a_better_on']} of the {d['primary']['n']}"
    values.update(revision_values(doc))
    state = frnet_state(doc)
    values["FRNET_SHORT"] = ("The full-resolution network got all its planned runs" if all(all(s) for s in state.values())
                             else "The full-resolution network did not get all its planned runs")
    if det:
        values["DETERMINISM"] = (
            f"One run was repeated with the same seed and thread count ({det['run']}): "
            + ("the scores of all test images were identical." if det["identical_per_image_dice"] else
               f"the scores were not identical (largest difference of a per-image Dice {det['max_abs_difference']:.4f}; mean Dice "
               f"{det['mean_dice_first']:.4f} and {det['mean_dice_repeat']:.4f}).")
        )
    else:
        values["DETERMINISM"] = "The repeat of one run with the same seed was not made."
    return values


def render(doc: dict | None = None) -> tuple[str, list[str], int]:
    """The protocol as text, the placeholders that stayed unfilled, and the number of values offered."""
    doc = doc or load_doc()
    values = build_values(doc)
    text = (paths.CODE / "protocol_template.md").read_text()
    for _ in range(3):  # a part may hold the placeholder of another part
        for q in sorted((paths.CODE / "protocol_parts").glob("*.md")):
            text = text.replace(f"{q.stem}-PLACEHOLDER", q.read_text().rstrip("\n"))
    for key, val in values.items():
        text = text.replace("{" + key + "}", val)
    left = sorted(set(re.findall(r"\{[A-Z0-9_]+\}", text)) | set(re.findall(r"\b[A-Z0-9]+-PLACEHOLDER\b", text)))
    return text, left, len(values)


if __name__ == "__main__":
    text, left, n = render()
    if left:
        print("placeholders left:", left)
    (paths.EVAL / "protocol.md").write_text(text)
    print("protocol.md filled;", n, "values")

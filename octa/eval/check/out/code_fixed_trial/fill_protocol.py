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

TESTS = ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m")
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
    b = block(doc, test)
    return max((r for r in b["rows"] if r["stage"] == "filter"), key=lambda r: r["scores"][b["primary"]]["mean"])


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
        if p.name.startswith("_") or "rose1_dvc" in p.name or not now.exists():
            continue
        a, b = json.loads(p.read_text()), json.loads(now.read_text())
        worst = max(worst, abs(a["summary"]["dice"]["mean"] - b["summary"]["dice"]["mean"]))
    return worst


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

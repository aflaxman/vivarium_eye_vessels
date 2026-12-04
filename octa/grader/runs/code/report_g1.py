"""out/results.json and out/tables.md of stage 2: every training on a relabelled set, read three ways, beside its bar.

    python -I report_g1.py

Nothing is trained, no picture is read and no PyTorch is loaded. Inputs:
  eval/runs_dev/dev__sim__*__unet__s*.json     the harness's records (the row at a network's own threshold)
  out/rescore/                                  the readings of the networks of this stage (rescore_g1.py, by the
                                                transfer experiment's rescore.py)
  octa/round2/judging/transfer/out/rescore/     the transfer experiment's readings of the round 2 networks and of
                                                the bar (read only)
  out/marks/                                    what each network marks against the graders (rescore_g1.py)
  code/jobs.json, logs/queue_jobs.jsonl         which jobs are through

The comparison code is the transfer experiment's report.py, used unchanged (code/transfer_copy/): Net, pair,
set_pair, seeds_of, reading_of_set, filter_rows. Its readings of a network with a mask label:
  own       at the threshold that the harness chose on the set's own 9 validation pictures (the harness's row)
  graders   at the ONE threshold at which the network marks, on average over the development pictures, what the
            graders mark (uses the mean labelled fraction and nothing else of the labels)
  best      at the single threshold with the best mean Dice (uses the real labels: a diagnosis, not a row)
  equal     two networks compared with one moved to the other's marked fraction, both ways (no label used)
  *_val     the same on the VALIDATION part of the real set alone
For ROSE-1 deep (centre lines, cl-F1 at 3 px) the readings are those of rescore.one_deep: own, at the fraction of
the graders' grown lines, the best threshold tried (also beyond the harness's grid), and the validation part.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "transfer_copy"))
import report as treport  # noqa: E402  the transfer experiment's report.py, unchanged
import tlib  # noqa: E402

RUNS = HERE.parent
OUT = RUNS / "out"
MY_RES = OUT / "rescore"
THEIR_RES = tlib.OUT / "rescore"
MARKS = OUT / "marks"
POINT = 0.01

TEST_WORDS = {"giarratano": "Giarratano, every visible vessel (Dice; 30 development regions, validation part 22 to 30)",
              "rose1_svc": "ROSE-1 superficial, thick or thin (Dice; train folder 01 to 30, validation part 26 to 30)",
              "rose1_dvc": "ROSE-1 deep, centre lines (cl-F1 at 3 px; train folder 01 to 30, validation part 26 to 30)",
              "octa500_3m": "OCTA-500 3 mm, large vessels (Dice; eyes 10301 to 10450, validation part 10441 to 10450)"}
KIND_OF = {"giarratano": "all (Giarratano)", "rose1_svc": "thick and thin (ROSE-1 superficial)", "rose1_dvc": "thin, deep (ROSE-1 deep)", "octa500_3m": "large (OCTA-500)"}
BAR = {"nullcurves": "NULL SET (random curves, no anatomy)", "kreitner": "earlier simulator (Kreitner et al. 2024)", "kreitnerstroke": "earlier simulator's pictures with stroke labels"}
# what stands in each test's table, in this order; "old" = the same pictures with the label they had before
TABLE = {
    "giarratano": [("r2_units_all_svc", "old label, units"), ("g1_units_svc", "NEW rule, units"), ("g1s_units_svc", "stricter variant, units"),
                   ("r2_sprouts_all_svc", "old label, sprouts"), ("g1_sprouts_svc", "NEW rule, sprouts")],
    "rose1_svc": [("r2_units_all_svc", "old label, units"), ("g1_units_svc", "NEW rule, units"), ("g1s_units_svc", "stricter variant, units"), ("g1w_units_svc", "wandering lines, units"),
                  ("g1l_units_svc", "looser variant, units"), ("r2_sprouts_all_svc", "old label, sprouts"), ("g1_sprouts_svc", "NEW rule, sprouts")],
    "rose1_dvc": [("r2_units_loss_dvc", "old label on OTHER pictures (form 'loss'), units"), ("g1old_units_dvc", "old label, same pictures, units"), ("g1_units_dvc", "NEW rule, units"),
                  ("g1s_units_dvc", "stricter variant (ring 20 px), units"), ("g1l_units_dvc", "looser variant (ring 30 px), units"),
                  ("r2_sprouts_loss_dvc", "old label on OTHER pictures (form 'loss'), sprouts"), ("g1old_sprouts_dvc", "old label, same pictures, sprouts"),
                  ("g1_sprouts_dvc", "NEW rule, sprouts")],
    "octa500_3m": [("r2_units_all_inner", "pilot's label, same pictures, units"), ("r2_units_loss_inner_large2", "large2 by lumen on OTHER pictures (form 'loss'), units"),
                   ("g1lumen_units_inner", "large2 by lumen, same pictures, units"), ("g1_units_inner", "NEW: large2 read from the picture, units"),
                   ("r2_sprouts_all_inner", "pilot's label, same pictures, sprouts"), ("r2_sprouts_loss_inner_large2", "large2 by lumen on OTHER pictures (form 'loss'), sprouts"),
                   ("g1lumen_sprouts_inner", "large2 by lumen, same pictures, sprouts"), ("g1_sprouts_inner", "NEW: large2 read from the picture, sprouts")],
}
# new set -> the set with the same pictures and the label before
OLD_OF = {
    "giarratano": {"g1_units_svc": "r2_units_all_svc", "g1_sprouts_svc": "r2_sprouts_all_svc", "g1s_units_svc": "r2_units_all_svc"},
    "rose1_svc": {"g1_units_svc": "r2_units_all_svc", "g1_sprouts_svc": "r2_sprouts_all_svc", "g1s_units_svc": "r2_units_all_svc", "g1w_units_svc": "r2_units_all_svc",
                  "g1l_units_svc": "r2_units_all_svc"},
    "rose1_dvc": {"g1_units_dvc": "g1old_units_dvc", "g1_sprouts_dvc": "g1old_sprouts_dvc", "g1s_units_dvc": "g1old_units_dvc", "g1l_units_dvc": "g1old_units_dvc"},
    "octa500_3m": {"g1_units_inner": "r2_units_all_inner", "g1_sprouts_inner": "r2_sprouts_all_inner", "g1lumen_units_inner": "r2_units_all_inner",
                   "g1lumen_sprouts_inner": "r2_sprouts_all_inner"},
}
# further pairs that separate two things (a minus b)
MORE_PAIRS = {
    "octa500_3m": [("g1_units_inner", "g1lumen_units_inner", "picture form minus lumen form of large2, same pictures (units)"),
                   ("g1_sprouts_inner", "g1lumen_sprouts_inner", "picture form minus lumen form of large2, same pictures (sprouts)"),
                   ("g1lumen_units_inner", "r2_units_loss_inner_large2", "form 'all' minus form 'loss' of the pictures, same lumen-cut label (units)"),
                   ("g1lumen_sprouts_inner", "r2_sprouts_loss_inner_large2", "form 'all' minus form 'loss' of the pictures, same lumen-cut label (sprouts)"),
                   ("g1_units_inner", "g1_sprouts_inner", "units minus sprouts, large2 read from the picture"),
                   ("g1lumen_units_inner", "g1lumen_sprouts_inner", "units minus sprouts, large2 by lumen")],
    "rose1_svc": [("g1s_units_svc", "g1_units_svc", "stricter minus fitted (units)"), ("g1w_units_svc", "g1_units_svc", "wandering minus exact lines (units)"),
                  ("g1l_units_svc", "g1_units_svc", "looser minus fitted (units)"), ("g1_units_svc", "g1_sprouts_svc", "units minus sprouts, new label")],
    "giarratano": [("g1s_units_svc", "g1_units_svc", "stricter minus fitted (units)"), ("g1_units_svc", "g1_sprouts_svc", "units minus sprouts, new label")],
    "rose1_dvc": [("g1s_units_dvc", "g1_units_dvc", "stricter minus fitted (units)"), ("g1l_units_dvc", "g1_units_dvc", "looser minus fitted (units)"),
                  ("g1_units_dvc", "g1_sprouts_dvc", "units minus sprouts, new label"),
                  ("g1old_units_dvc", "r2_units_loss_dvc", "form 'all' minus form 'loss' of the pictures, old label (units)"),
                  ("g1old_sprouts_dvc", "r2_sprouts_loss_dvc", "form 'all' minus form 'loss' of the pictures, old label (sprouts)")],
}


def is_mine(tag: str) -> bool:
    return tag.startswith("g1")


def load_nets() -> dict:
    nets = {}
    for p in sorted(tlib.RUNS_DEV.glob("dev__sim__*__unet__s*.json")):
        rec = json.loads(p.read_text())
        tag = rec["sim_tag"]
        if not (is_mine(tag) or tag.startswith("r2_") or tag in BAR):
            continue
        treport.RES = MY_RES if is_mine(tag) else THEIR_RES  # where Net looks for the reading of this network
        nets[(tag, rec["test_set"], rec["seed"])] = treport.Net(rec)
    return nets


def of(nets: dict, tag: str, test: str) -> list:
    return [nets[k] for k in sorted(nets) if k[0] == tag and k[1] == test]


def m(v) -> float | None:
    v = [x for x in (v or []) if x is not None]
    return float(np.mean(v)) if v else None


def spread(v) -> float | None:
    v = [x for x in (v or []) if x is not None]
    return float(max(v) - min(v)) if len(v) >= 2 else None


def mask_row(nets: dict, tag: str, test: str) -> dict | None:
    r = treport.reading_of_set(nets, tag, test)
    if r is None:
        return None
    keep = ("seeds", "thresholds", "own", "own_validation_part", "marks_real", "graders_mark", "set_label_fraction", "warnings", "threshold_at_an_end_of_the_grid",
            "read_again", "seeds_read_again", "marks_own_pictures", "label_on_own_pictures", "dice_on_own_pictures", "graders", "graders_validation_part", "graders_threshold",
            "best", "best_threshold", "cldice_own", "cldice_graders", "cl_recall_own", "cl_precision_own", "cl_recall_graders", "cl_precision_graders", "break_even",
            "label_left_unmarked", "record_made_again_to", "threshold_chosen_again_is_the_record's")
    out = {k: r[k] for k in keep if k in r}
    out["tag"], out["primary"] = tag, "dice"
    return out


def deep_row(nets: dict, tag: str) -> dict | None:
    mine = of(nets, tag, "rose1_dvc")
    if not mine:
        return None
    out: dict = {"tag": tag, "primary": "cl_f1", "seeds": [n.seed for n in mine], "thresholds": [n.thr for n in mine],
                 "threshold_at_an_end_of_the_grid": [n.thr in treport.GRID_ENDS for n in mine],
                 "own": [float(n.own_primary.mean()) for n in mine], "own_validation_part": [float(n.own_primary[n.is_val].mean()) for n in mine],
                 "marks_real": [n.rec["summary"]["pred_fraction"]["mean"] for n in mine], "graders_mark": mine[0].rec["summary"]["label_fraction"]["mean"],
                 "cl_recall_own": [n.rec["summary"]["cl_recall"]["mean"] for n in mine], "cl_precision_own": [n.rec["summary"]["cl_precision"]["mean"] for n in mine],
                 "zone_cl_f1_own": [n.rec["summary"]["zone_cl_f1"]["mean"] for n in mine], "share_of_marks_in_zone": [treport.share_in_zone(n.rec) for n in mine],
                 "set_label_fraction": mine[0].rec.get("sim_label_fraction"), "warnings": mine[0].rec.get("warnings", []),
                 "select_score_on_own_pictures": [n.rec["select_score"] for n in mine], "read_again": all(n.doc is not None for n in mine)}
    done = [n for n in mine if n.doc is not None]
    if done:
        out["seeds_read_again"] = [n.seed for n in done]
        out["graders"] = [n.doc["readings"]["graders"]["cl_f1"] for n in done]
        out["graders_validation_part"] = [n.doc["readings"]["graders"]["cl_f1_validation_part"] for n in done]
        out["graders_threshold"] = [n.doc["readings"]["graders"]["threshold"] for n in done]
        out["best"] = [n.doc["readings"]["best"]["cl_f1"] for n in done]
        out["best_threshold"] = [n.doc["readings"]["best"]["threshold"] for n in done]
        out["best_validation_part"] = [n.doc["readings"]["best"]["cl_f1_validation_part"] for n in done]
        out["best_of_the_grid"] = [n.doc["readings"]["best_of_the_grid"]["cl_f1"] for n in done]
        out["largest_output_on_real"] = [n.doc["outputs"]["largest_on_real"] for n in done]
        out["marks_own_pictures"] = [n.doc["own_validation"]["pred_fraction"] for n in done]
        out["label_on_own_pictures"] = [n.doc["own_validation"]["label_fraction"] for n in done]
        out["record_made_again_to"] = [n.doc["reproduce"]["cl_f1"] for n in done]
        out["threshold_chosen_again_is_the_record's"] = [n.doc["threshold"]["same"] for n in done]
        out["sweep"] = [[{k: r[k] for k in ("threshold", "cl_f1", "cl_precision", "cl_recall", "pred_fraction")} for r in n.doc["sweep"]] for n in done]
    return out


def deep_pair(a: dict | None, b: dict | None) -> dict | None:
    """a minus b on the deep test: every pairing of their seeds, reading by reading."""
    if not a or not b:
        return None
    out: dict = {"a": a["tag"], "b": b["tag"], "seeds_a": a["seeds"], "seeds_b": b["seeds"]}
    for key in ("own", "own_validation_part", "graders", "graders_validation_part", "best", "cl_recall_own", "cl_precision_own", "zone_cl_f1_own"):
        if key not in a or key not in b:
            out[key] = None
            continue
        d = [x - y for x in a[key] for y in b[key]]
        out[key] = {"mean": float(np.mean(d)), "min": float(min(d)), "max": float(max(d)), "n": len(d)}
        out[f"spread_{key}"] = max([s for s in (spread(a[key]), spread(b[key])) if s is not None], default=None)
    return out


def mask_pair(nets: dict, a: str, b: str, test: str) -> dict | None:
    p = treport.set_pair(nets, a, b, test)
    if p is None:
        return None
    out = {"a": a, "b": b, "seeds_a": p["seeds_a"], "seeds_b": p["seeds_b"], "marks_real_a": p["marks_real_a"], "marks_real_b": p["marks_real_b"]}
    names = {"row": "own", "row_val": "own_validation_part", "equal": "equal_marked_fraction", "graders": "graders", "graders_val": "graders_validation_part", "best": "best"}
    for r, name in names.items():
        out[name] = p.get(r)
        out[f"spread_{name}"] = p["largest_spread_between_two_trainings_of_one_set"].get(r)
    return out


def verdict(p: dict | None) -> str:
    """Whether a difference is carried: the rule of the transfer experiment's report, in the same words."""
    if p is None or p.get("own") is None:
        return "not run"
    own, gr = p["own"], p.get("graders")
    same_sign = own["min"] > 0 or own["max"] < 0
    if not same_sign:
        return "no (the sign does not hold in every pairing of trainings)"
    smallest = min(abs(own["min"]), abs(own["max"]))
    sp = p.get("spread_own")
    keeps = gr is not None and (gr["min"] > 0) == (own["min"] > 0) and (gr["min"] > 0 or gr["max"] < 0)
    one_training = len(p["seeds_a"]) < 2 and len(p["seeds_b"]) < 2
    if smallest > POINT and (sp is None or smallest > sp) and keeps:
        return ("yes, " + ("up" if own["min"] > 0 else "down")) + (" (one training on each side: no spread known)" if one_training else "")
    if gr is None:
        return "in sign only (not read at the graders' fraction yet)"
    return "in sign only" + ("" if keeps else " (the sign does not hold at the graders' fraction)")


def marks_rows(test: str, tags: list[str]) -> dict:
    out = {}
    for tag in tags:
        docs = [json.loads(p.read_text()) for p in sorted(MARKS.glob(f"dev__sim__{tag}__{test}__unet__s*.json"))]
        if not docs:
            continue
        row = {"seeds": [d["seed"] for d in docs]}
        for at in ("own", "graders"):
            for part in ("mean", "validation_part"):
                keys = docs[0]["at"][at][part].keys()
                row[f"{at}_{part}"] = {k: m([d["at"][at][part][k] for d in docs]) for k in keys}
            row[f"{at}_threshold"] = [d["at"][at]["threshold"] for d in docs]
        out[tag] = row
    return out


def queue_state() -> dict:
    jobs = json.loads((HERE / "jobs.json").read_text())
    log = RUNS / "logs" / "queue_jobs.jsonl"
    lines = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    trains = [x for x in lines if x.get("kind") == "training"]
    rows = []
    for j in jobs:
        rec = tlib.RUNS_DEV / f"dev__sim__{j['tag']}__{j['test']}__unet__s{j['seed']}.json"
        rows.append({"id": f"{j['tag']}__{j['test']}__s{j['seed']}", "block": j["block"], "record": rec.exists(), "read_again": (MY_RES / rec.name).exists(),
                     "marks": (MARKS / rec.name).exists()})
    return {"planned": len(jobs), "with_a_record": sum(r["record"] for r in rows), "read_again": sum(r["read_again"] for r in rows),
            "missing": [r["id"] for r in rows if not r["record"]], "jobs": rows, "trainings_started": len(trains),
            "failed": [x["id"] for x in trains if x["exit"] != 0 or not x.get("record_written")],
            "gave_way": sum(1 for x in lines if x.get("kind") == "gave_way"),
            "beside_another_pytorch_process": [x["id"] for x in trains if x.get("other_pytorch_processes_seen_beside_it")],
            # one line was written by hand without the system's times (log.md, 23:13): the record's training time stands in for it
            "wall_min": round(sum((x["wall_s"] or x.get("train_time_s_of_the_record", 0.0) + x.get("eval_time_s_of_the_record", 0.0)) for x in trains) / 60.0, 1),
            "cpu_min": round(sum((x["cpu_user_s"] or 0.0) + (x["cpu_sys_s"] or 0.0) for x in trains) / 60.0, 1),
            "lines_written_by_hand": [x["id"] for x in trains if x.get("note")],
            "largest_process_mb": max([x["peak_rss_mb"] for x in lines if x.get("peak_rss_mb") is not None], default=None)}


def build() -> dict:
    nets = load_nets()
    doc: dict = {"written": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                 "mode": "development parts only (real training and validation parts); no test part was read",
                 "queue": queue_state(), "tests": {}}
    for test in ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m"):
        deep = test == "rose1_dvc"
        row_of = (lambda t: deep_row(nets, t)) if deep else (lambda t, test=test: mask_row(nets, t, test))
        flt = treport.filter_rows(test)
        t: dict = {"words": TEST_WORDS[test], "label_kind": KIND_OF[test], "primary": "cl_f1" if deep else "dice",
                   "filter": None if flt is None else {k: flt[k] for k in ("method", "whole", "validation_part", "training_part", "marks_real", "cl_recall", "cl_precision", "extra")},
                   "bar": {b: row_of(b) for b in BAR if of(nets, b, test)}, "sets": {}, "order": [], "words_of_set": {}}
        for tag, words in TABLE[test]:
            t["order"].append(tag)
            t["words_of_set"][tag] = words
            t["sets"][tag] = row_of(tag)
        pair_of = (lambda a, b: deep_pair(t["sets"].get(a) or row_of(a), t["sets"].get(b) or row_of(b))) if deep else (lambda a, b, test=test: mask_pair(nets, a, b, test))
        t["old_of"] = dict(OLD_OF[test])
        t["new_minus_old"] = {}
        for new, old in OLD_OF[test].items():
            p = pair_of(new, old)
            t["new_minus_old"][new] = None if p is None else {**p, "carried": verdict(p)}
        t["more_pairs"] = []
        for a, b, words in MORE_PAIRS[test]:
            p = pair_of(a, b)
            if p is not None:
                t["more_pairs"].append({**p, "what": words, "carried": verdict(p)})
        t["marks"] = marks_rows(test, list(BAR) + [x for x, _ in TABLE[test]])
        doc["tests"][test] = t
    return doc


# ------------------------------------------------------------------------------------------------- the tables

def f3(x) -> str:
    return "-" if x is None else f"{x:.3f}"


def per_seed(v, fmt=f3) -> str:
    v = list(v or [])
    if not v:
        return "-"
    if len(v) == 1:
        return fmt(v[0])
    return " / ".join(fmt(x) for x in v) + f" (mean {fmt(float(np.mean(v)))})"


def pts(d: dict | None, key: str = "mean") -> str:
    return "-" if d is None else f"{100.0 * d[key]:+.1f}"


def rng(d: dict | None) -> str:
    if d is None:
        return "-"
    if d.get("n", 1) == 1:
        return f"{100.0 * d['mean']:+.1f}"
    return f"{100.0 * d['mean']:+.1f} ({100.0 * d['min']:+.1f} to {100.0 * d['max']:+.1f})"


def sp(x) -> str:
    return "one training each" if x is None else f"{100.0 * abs(x):.1f}"


def tables(doc: dict) -> str:
    L: list[str] = []
    q = doc["queue"]
    L.append(f"Written {doc['written']} by `code/report_g1.py` from the harness's records and the readings of the saved networks. "
             f"{q['with_a_record']} of {q['planned']} planned trainings have a record ({q['read_again']} read again from their weights); "
             f"{len(q['failed'])} failed. Development parts only. A point is 0.01 of a score.")
    L.append("")
    for test, t in doc["tests"].items():
        deep = test == "rose1_dvc"
        score = "cl-F1 at 3 px" if deep else "Dice"
        L.append(f"### {t['words']}")
        L.append("")
        flt = t["filter"]
        extra_head = " cl-rec at 3 px / cl-prec at 3 px / cl-F1 in the labelled zone / share of its marks in that zone (the zone is 0.12 of a picture), at its threshold |" if deep else ""
        L.append(f"| trained on | seeds | {score} at its own threshold (threshold) | at the graders' marked fraction | on the validation part alone: own threshold / graders' fraction | "
                 f"marks on the real pictures (graders: {f3(next((r['graders_mark'] for r in list(t['sets'].values()) + list(t['bar'].values()) if r), None))}) | "
                 f"marks on its own 9 validation pictures (its label there) |{extra_head}")
        L.append("|---|---|---|---|---|---|---|" + ("---|" if deep else ""))
        if flt:
            fx = flt.get("extra") or {}
            extra = f" {f3(flt.get('cl_recall'))} / {f3(flt.get('cl_precision'))} / {f3(fx.get('zone_cl_f1'))} / {f3(fx.get('share_of_marks_in_zone'))} |" if deep else ""
            L.append(f"| best filter ({flt['method']}), as it stands | - | {f3(flt['whole'])} (optimistic: searched on training pictures) | marks {f3(flt['marks_real'])} as it stands | {f3(flt['validation_part'])} | {f3(flt['marks_real'])} | - |{extra}")
        rows = [(b, BAR[b], t["bar"].get(b)) for b in BAR] + [(tag, f"`{tag}`: {t['words_of_set'][tag]}", t["sets"][tag]) for tag in t["order"]]
        for tag, words, r in rows:
            if r is None:
                if tag not in BAR:
                    L.append(f"| {words} | not run yet | | | | | |" + (" |" if deep else ""))
                continue
            warn = "; ".join(r.get("warnings") or [])
            thr = " / ".join(f"{x:g}" + (" END OF GRID" if e else "") for x, e in zip(r["thresholds"], r["threshold_at_an_end_of_the_grid"]))
            own_pic = f"{per_seed(r.get('marks_own_pictures'))} ({f3(m(r.get('label_on_own_pictures')))})" if r.get("marks_own_pictures") else "not read again yet"
            extra = (f" {per_seed(r['cl_recall_own'])} / {per_seed(r['cl_precision_own'])} / {per_seed(r['zone_cl_f1_own'])} / {per_seed(r['share_of_marks_in_zone'])} |" if deep else "")
            L.append(f"| {words}{' (' + warn + ')' if warn else ''} | {', '.join(str(s) for s in r['seeds'])} | {per_seed(r['own'])} ({thr}) | "
                     f"{per_seed(r.get('graders')) if r.get('graders') else 'not read again yet'} | {per_seed(r['own_validation_part'])} / {per_seed(r.get('graders_validation_part'))} | "
                     f"{per_seed(r['marks_real'])} | {own_pic} |{extra}")
        L.append("")
        L.append(f"New label minus the label before, on the same pictures (points of {score}; mean over every pairing of trainings, in brackets the smallest and the largest pairing):")
        L.append("")
        if deep:
            L.append("| new set | minus | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | at the best threshold tried | "
                     "cl-rec at 3 px / cl-prec at 3 px / cl-F1 in the labelled zone, at their own thresholds | two trainings of one set apart (own / graders') | carried |")
            L.append("|---|---|---|---|---|---|---|---|---|")
            for new, p in t["new_minus_old"].items():
                if p is None:
                    L.append(f"| `{new}` | `{OLD_OF[test][new]}` | not run yet | | | | | | |")
                    continue
                L.append(f"| `{new}` | `{p['b']}` | {rng(p['own'])} | {rng(p['graders'])} | {rng(p['own_validation_part'])} / {rng(p['graders_validation_part'])} | {rng(p['best'])} | "
                         f"{rng(p.get('cl_recall_own'))} / {rng(p.get('cl_precision_own'))} / {rng(p.get('zone_cl_f1_own'))} | "
                         f"{sp(p.get('spread_own'))} / {sp(p.get('spread_graders'))} | {p['carried']} |")
        else:
            L.append("| new set | minus | at their own thresholds | at equal marked fraction | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |")
            L.append("|---|---|---|---|---|---|---|---|")
            for new, p in t["new_minus_old"].items():
                if p is None:
                    L.append(f"| `{new}` | `{OLD_OF[test][new]}` | not run yet | | | | | |")
                    continue
                L.append(f"| `{new}` | `{p['b']}` | {rng(p['own'])} | {rng(p['equal_marked_fraction'])} | {rng(p['graders'])} | {rng(p['own_validation_part'])} / {rng(p['graders_validation_part'])} | "
                         f"{sp(p.get('spread_own'))} / {sp(p.get('spread_graders'))} | {p['carried']} |")
        L.append("")
        if t["more_pairs"]:
            L.append("Further pairs (a minus b):")
            L.append("")
            L.append("| what | a | b | at their own thresholds | at the graders' fraction | validation part: own / graders' fraction | two trainings of one set apart (own / graders') | carried |")
            L.append("|---|---|---|---|---|---|---|---|")
            for p in t["more_pairs"]:
                L.append(f"| {p['what']} | `{p['a']}` | `{p['b']}` | {rng(p['own'])} | {rng(p['graders'])} | {rng(p['own_validation_part'])} / {rng(p['graders_validation_part'])} | "
                         f"{sp(p.get('spread_own'))} / {sp(p.get('spread_graders'))} | {p['carried']} |")
            L.append("")
        mk = t["marks"]
        if mk:
            L.append("What the networks mark on the real development pictures against what the graders mark (means over the pictures and over the seeds read; "
                     "missed: share of the label left unmarked; outside: share of the marks off the label; far: further than 2 px from the other):")
            L.append("")
            if test == "rose1_svc":
                L.append("| trained on | own threshold: marked / missed / outside / far outside / far missed | thick left unmarked / lines off thick with no mark at them | marks on thick / at a line off thick / elsewhere | "
                         "border frame of 32 px: marked (label) / outside; inside: marked (label) / outside | at the graders' fraction: missed / outside / far outside / far missed |")
                L.append("|---|---|---|---|---|---|")
            elif deep:
                L.append("| trained on | own threshold: marked / missed / outside / far outside / far missed | cl-rec at 3 px / cl-prec at 3 px / share of marks in the labelled zone | "
                         "at the fraction of the graders' grown lines: missed / outside / far outside / far missed | there: cl-rec / cl-prec / share in zone |")
                L.append("|---|---|---|---|---|")
            else:
                L.append("| trained on | own threshold: marked / missed / outside / far outside / far missed | at the graders' fraction: missed / outside / far outside / far missed |")
                L.append("|---|---|---|")
            for tag in list(BAR) + t["order"]:
                if tag not in mk:
                    continue
                o, g = mk[tag]["own_mean"], mk[tag]["graders_mean"]
                words = BAR[tag] if tag in BAR else f"`{tag}`"
                first = f"{f3(o['marked'])} / {f3(o['missed'])} / {f3(o['outside'])} / {f3(o['far_outside'])} / {f3(o['far_missed'])}"
                last = f"{f3(g['missed'])} / {f3(g['outside'])} / {f3(g['far_outside'])} / {f3(g['far_missed'])}"
                if test == "rose1_svc":
                    L.append(f"| {words} | {first} | {f3(o['thick_missed'])} / {f3(o['lines_off_thick_missed'])} | {f3(o['marks_on_thick'])} / {f3(o['marks_at_lines_off_thick'])} / {f3(o['marks_elsewhere'])} | "
                             f"{f3(o['border_marked'])} ({f3(o['border_label'])}) / {f3(o['border_outside'])}; {f3(o['inside_marked'])} ({f3(o['inside_label'])}) / {f3(o['inside_outside'])} | {last} |")
                elif deep:
                    L.append(f"| {words} | {first} | {f3(o['cl_recall'])} / {f3(o['cl_precision'])} / {f3(o['marks_in_zone'])} | {last} | {f3(g['cl_recall'])} / {f3(g['cl_precision'])} / {f3(g['marks_in_zone'])} |")
                else:
                    L.append(f"| {words} | {first} | {last} |")
            L.append("")
    return "\n".join(L) + "\n"


def main() -> int:
    doc = build()
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "results.tmp"
    tmp.write_text(json.dumps(doc, indent=1))
    tmp.replace(OUT / "results.json")
    (OUT / "tables.md").write_text(tables(doc))
    q = doc["queue"]
    print(f"results.json and tables.md written: {q['with_a_record']} of {q['planned']} trainings have a record, {q['read_again']} read again")
    return 0


if __name__ == "__main__":
    sys.exit(main())

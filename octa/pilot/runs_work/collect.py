"""Everything the pilot measured, in one file: pilot/results.json.

    python -I collect.py

Read: the development-mode records of the harness (eval/runs_dev/), through the harness's own table
builder (report_dev.build(): the rows of eval/results_dev.md, without writing them), the records
themselves for what the harness's tables do not hold (per seed, per part, set against set), the
diagnoses (runs_work/diagnose/), the reverse test (runs_work/reverse/) and the job log of the queue.
Nothing is trained and nothing is scored here; no test part is read.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
CODE = OCTA / "eval" / "code"
WORK = OCTA / "pilot" / "runs_work"
OUT = OCTA / "pilot" / "results.json"

sys.path.insert(0, str(CODE))
import numpy as np  # noqa: E402

import datasets  # noqa: E402
import paths  # noqa: E402
import report  # noqa: E402
import report_dev  # noqa: E402

TESTS = ["octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"]
SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
DVC2 = ["units_export_dvc", "units_physics_dvc"]
ALL18 = [f"{c}_{i}_{s}" for c in ("mesh", "units", "growth", "trees") for i in ("physics", "export") for s in ("svc", "dvc")] + ["meshnotwigs_physics_svc", "meshnotwigs_physics_dvc"]
SCORE_KEYS = ["dice", "cldice", "cl_f1", "cl_precision", "cl_recall", "cl_f1_t1", "cl_recall_t1", "pred_fraction", "label_fraction", "zone_cl_precision", "zone_cl_f1",
              "dice_rose_tol", "zone_pred_fraction", "zone_fraction"]


def tag_of(name: str) -> str:
    return f"pilot_{name}"


def rec_path(tag: str, test: str, seed: int) -> Path:
    return paths.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json"


def load(tag: str, test: str, seed: int) -> dict | None:
    p = rec_path(tag, test, seed)
    return json.loads(p.read_text()) if p.exists() else None


def seeds_of(tag: str, test: str) -> list[int]:
    return [s for s in range(0, 8) if rec_path(tag, test, s).exists()]


def per_image(rec: dict, key: str) -> dict[str, float]:
    return {r["sid"]: r[key] for r in rec["per_image"] if key in r}


def stat(v: list[float] | np.ndarray) -> dict:
    v = np.asarray(v, float)
    return {"mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0, "n": int(len(v))}


def difference(a: dict[str, float], b: dict[str, float], ids: list[str] | None = None) -> dict:
    ids = [i for i in (ids or sorted(a)) if i in a and i in b]
    d = np.array([a[i] - b[i] for i in ids])
    return {"mean": float(d.mean()), "sd": float(d.std(ddof=1)) if len(d) > 1 else 0.0, "n": int(len(d)), "a_better_on": int((d > 0).sum()),
            "se": float(d.std(ddof=1) / np.sqrt(len(d))) if len(d) > 1 else 0.0}


def mean_over_seeds(recs: list[dict], key: str) -> dict[str, float]:
    sids = [r["sid"] for r in recs[0]["per_image"]]
    return {sid: float(np.mean([per_image(r, key)[sid] for r in recs])) for sid in sids}


def row_of_set(name: str, test: str, bar: dict) -> dict | None:
    tag = tag_of(name)
    seeds = seeds_of(tag, test)
    if not seeds:
        return None
    recs = [load(tag, test, s) for s in seeds]
    primary = recs[0]["primary"]
    parts = recs[0]["dev_parts"]
    ids = {"all": parts["train"] + parts["val"], "train": parts["train"], "val": parts["val"]}
    row = {
        "set": name, "tag": tag, "test": test, "seeds": seeds, "steps": recs[0]["steps"], "n_sim_train": recs[0]["n_train"], "primary": primary,
        "thresholds": [r["threshold"] for r in recs], "select_scores_on_simulated_validation": [r["select_score"] for r in recs],
        "sim_label_fraction": recs[0]["sim_label_fraction"], "sim_policy": recs[0]["sim_policy"], "warnings": recs[0]["warnings"], "fingerprint": recs[0]["sim_fingerprint"],
        "loss_last": [r["loss_last"] for r in recs], "train_time_s": [r["train_time_s"] for r in recs], "eval_time_s": [r["eval_time_s"] for r in recs],
        "parameters": recs[0]["parameters"], "n_sim_select": recs[0]["n_select"], "batch": recs[0]["batch"], "crop": recs[0]["crop"], "threads": [r["threads"] for r in recs],
        "per_seed": {}, "by_part": {}, "scores": {}, "against": {},
    }
    for part, sids in ids.items():
        per_seed = [float(np.mean([per_image(r, primary)[i] for i in sids])) for r in recs]
        sd_images = float(np.mean([np.std([per_image(r, primary)[i] for i in sids], ddof=1) for r in recs]))
        row["by_part"][part] = {"mean": float(np.mean(per_seed)), "per_seed": per_seed, "sd_between_seeds": float(np.std(per_seed, ddof=1)) if len(per_seed) > 1 else None,
                                "range_between_seeds": float(max(per_seed) - min(per_seed)) if len(per_seed) > 1 else None, "sd_over_images": sd_images, "n_images": len(sids)}
    for key in SCORE_KEYS:
        if key in recs[0]["summary"]:
            per_seed = [r["summary"][key]["mean"] for r in recs]
            row["scores"][key] = {"mean": float(np.mean(per_seed)), "per_seed": per_seed, "sd_over_images": float(np.mean([r["summary"][key]["sd"] for r in recs]))}
    mine = mean_over_seeds(recs, primary)
    mine0 = per_image(recs[0], primary)
    for label, other in bar.items():
        if other is None:
            continue
        row["against"][label] = {part: difference(mine, other["per_image"], sids) for part, sids in ids.items()}
        row["against"][label]["seed0_all"] = difference(mine0, other["per_image_seed0"] if "per_image_seed0" in other else other["per_image"], ids["all"])
        row["against"][label]["what"] = other["what"]
    return row


def bar_of(test: str, doc: dict) -> tuple[dict, list[dict]]:
    """The bar of one test from the harness's own table: best filter, null set, earlier simulator (and its stroke variant), with per-image primary scores."""
    block = doc[datasets.INFO[test].table][test]
    rows = block["rows"]
    primary = block["primary"]
    best = report.best_filter(rows)
    null = report.pick(rows, "simulated", "unet", role="null")
    earlier = report.pick(rows, "simulated", "unet", tag=report.EARLIER)
    stroke = report.pick(rows, "simulated", "unet", tag="kreitnerstroke")
    sup = report.pick(rows, "supervised", "unet")

    def entry(r: dict | None, what: str) -> dict | None:
        if r is None:
            return None
        e = {"what": what, "per_image": r["per_image_primary"], "by_part": r["primary_by_part"], "seeds": r.get("seeds"), "steps": r.get("steps"),
             "scores": {k: v for k, v in r["scores"].items() if v is not None}, "method": r["method"]}
        if r["stage"] == "simulated":
            rec0 = load(r["tag"], test, 0)
            e["per_image_seed0"] = per_image(rec0, primary)
            e["sim_label_fraction"] = rec0["sim_label_fraction"]
            e["thresholds"] = [load(r["tag"], test, s)["threshold"] for s in r["seeds"]]
        return e

    bar = {
        "best_filter": entry(best, best["method"] + " (parameters searched on training images: optimistic on the training part, clean on the validation part)"),
        "null_set": entry(null, "U-Net trained on the NULL SET (no anatomy)"),
        "earlier_simulator": entry(earlier, "U-Net trained on the earlier simulator's set (Kreitner et al. 2024, authors' label cuts)"),
    }
    if stroke is not None:
        bar["earlier_simulator_stroke_label"] = entry(stroke, "U-Net trained on the earlier simulator's images with a stroke label of constant width")
    other_filters = [{"method": r["method"], "by_part": r["primary_by_part"], "scores": r["scores"]} for r in rows if r["stage"] == "filter" and r is not best]
    extra = {"other_filters": other_filters, "all_real_labels_validation_part": sup["primary_by_part"]["val"]["mean"] if sup else None,
             "all_real_labels_steps": sup["steps"] if sup else None, "title": block["title"], "primary": primary, "n_images": block["n_images"]}
    return bar, extra


def strip(bar: dict) -> dict:
    return {k: ({kk: vv for kk, vv in v.items() if kk not in ("per_image", "per_image_seed0")} if v else None) for k, v in bar.items()}


def set_against_set(a: str, b: str, test: str) -> dict | None:
    """a minus b on the same development images: seed by seed where both have the seed, and the mean over the common seeds."""
    sa, sb = seeds_of(tag_of(a), test), seeds_of(tag_of(b), test)
    common = [s for s in sa if s in sb]
    if not common:
        return None
    ra = [load(tag_of(a), test, s) for s in common]
    rb = [load(tag_of(b), test, s) for s in common]
    primary = ra[0]["primary"]
    val = ra[0]["dev_parts"]["val"]
    out = {"a": a, "b": b, "test": test, "primary": primary, "common_seeds": common, "per_seed": [], "a_seeds": sa, "b_seeds": sb}
    for s, x, y in zip(common, ra, rb):
        d = difference(per_image(x, primary), per_image(y, primary))
        d["seed"] = s
        d["validation_part"] = difference(per_image(x, primary), per_image(y, primary), val)
        out["per_seed"].append(d)
    out["mean_over_common_seeds"] = difference(mean_over_seeds(ra, primary), mean_over_seeds(rb, primary))
    out["mean_over_common_seeds"]["validation_part"] = difference(mean_over_seeds(ra, primary), mean_over_seeds(rb, primary), val)
    out["a_mean"] = float(np.mean([x["summary"][primary]["mean"] for x in ra]))
    out["b_mean"] = float(np.mean([y["summary"][primary]["mean"] for y in rb]))
    for key in ("cldice", "cl_f1", "cl_recall", "cl_precision", "pred_fraction", "cl_recall_t1", "zone_pred_fraction"):
        if key in ra[0]["summary"]:
            out[f"a_{key}"] = float(np.mean([x["summary"][key]["mean"] for x in ra]))
            out[f"b_{key}"] = float(np.mean([y["summary"][key]["mean"] for y in rb]))
    if len(common) > 1:
        ds = [d["mean"] for d in out["per_seed"]]
        out["difference_range_between_seeds"] = float(max(ds) - min(ds))
    return out


def diagnoses() -> dict:
    out = {}
    for p in sorted((WORK / "diagnose").glob("dev__sim__*.json")):
        d = json.loads(p.read_text())
        out[d["record"]] = {k: d[k] for k in ("tag", "test", "seed", "threshold", "primary", "n", "reproduce_max_abs_difference", "mean_primary_here", "mean_primary_record",
                                              "oracle_threshold", "oracle_mean", "summary", "summary_validation_part", "sweep")}
    return out


def reverse() -> dict:
    out = {"trainings": {}, "applications": {}}
    for p in sorted((WORK / "reverse").glob("train__*.json")):
        d = json.loads(p.read_text())
        out["trainings"][d["real_set"]] = {k: v for k, v in d.items() if k not in ("validation_part", "training_part_seen_in_training")}
        out["trainings"][d["real_set"]]["validation_part_summary"] = d["validation_part"]["summary"]
        out["trainings"][d["real_set"]]["training_part_summary"] = d["training_part_seen_in_training"]["summary"]
        if d["real_set"] == "giarratano":
            rows = d["validation_part"]["per_image"]
            zone = [r for r in rows if r["largest_free_disc_px"] >= 15.0]
            beside = [r for r in rows if r["largest_free_disc_px"] < 15.0]
            for name, part in (("validation_regions_with_the_zone", zone), ("validation_regions_beside_it", beside)):
                out["trainings"]["giarratano"][name] = {"n": len(part), **{k: stat([r[k] for r in part]) for k in ("dice", "pred_fraction", "label_fraction", "cl_f1_t1") if part}}
    for p in sorted((WORK / "reverse").glob("apply__*.json")):
        d = json.loads(p.read_text())
        real = p.stem.split("__")[1]
        key = f"{real}__{d['set']}"
        if real == "octa500_3m":
            out["applications"][key] = {"net": d["net"], "set": d["set"], "label": d["label"], "threshold": d["threshold"], "n": d["n"], "summary": d["summary"]}
        else:
            out["applications"][key] = {"net": d["net"], "set": d["set"], "label": d["label"], "threshold": d["threshold"], "tiles_n": d["tiles"]["n"],
                                        "tiles_by_place": d["tiles"]["summary_by_place"], "whole_pictures": d["whole_pictures"]["summary"]}
    return out


def compute() -> dict:
    jobs = []
    p = WORK / "logs" / "queue_jobs.jsonl"
    if p.exists():
        jobs = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
    ok = [j for j in jobs if j["exit"] == 0 and j["record_written"]]
    sim = [j for j in ok if j["kind"] == "simulated"]
    rev = [j for j in ok if j["kind"] == "reverse_train"]
    out = {"jobs": jobs, "n_jobs_done": len(ok), "n_jobs_failed_or_cut": len(jobs) - len(ok)}
    q = WORK / "logs" / "queue.log"
    if q.exists():
        starts = [line for line in q.read_text().splitlines() if " start  " in line]
        out["job_starts"] = len(starts)
        out["started_beside_another_job"] = sum(1 for line in starts if "(second job)" in line)
        second = [line for line in starts if "(second job)" in line]
        out["last_start_beside_another_job"] = second[-1][11:16] if second else None
    if ok:
        out.update({
            "first_start": min(j["started"] for j in jobs), "last_end": max(j["ended"] for j in jobs),
            "simulated_trainings": len(sim), "reverse_trainings": len(rev),
            "cpu_s_total": float(sum(j["cpu_user_s"] + j["cpu_sys_s"] for j in jobs)), "wall_s_sum_of_jobs": float(sum(j["wall_s"] for j in jobs)),
            "paused_s_total": float(sum(j["paused_s"] for j in jobs)), "jobs_paused": int(sum(1 for j in jobs if j["pauses"])),
            "peak_rss_mb_max": float(max(j["peak_rss_mb"] for j in jobs)), "wall_s_per_job": stat([j["wall_s"] for j in ok]), "cpu_s_per_job": stat([j["cpu_user_s"] + j["cpu_sys_s"] for j in ok]),
        })
        if sim:
            out["wall_s_per_simulated_training"] = {"min": min(j["wall_s"] for j in sim), "max": max(j["wall_s"] for j in sim), "mean": float(np.mean([j["wall_s"] for j in sim]))}
    return out


def not_run() -> list[dict]:
    out = []
    why = "outside the scope"
    done_sets = set(SVC6 + DVC2)
    for name in ALL18:
        if name in done_sets:
            continue
        note = why
        if name in ("trees_physics_dvc", "trees_export_dvc"):
            note += "; and not fit for training by the check of the sets: its label is empty in all 128 pictures"
        elif name.endswith("_dvc"):
            note += "; the check of the sets calls it trainable only as a test of the pilot's ring rule"
        out.append({"what": f"set {name}: every run (harness check, development mode, reverse test)", "reason": note})
    for name in ("units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"):
        out.append({"what": f"{name} on giarratano (seed 0)", "reason": why})
        out.append({"what": f"{name}: a second seed on octa500_3m and rose1_svc", "reason": why})
    out += [
        {"what": "units_export_svc and trees_export_svc: a second seed on giarratano", "reason": why},
        {"what": "units_export_dvc and units_physics_dvc: a second seed on rose1_dvc", "reason": why},
        {"what": "a third seed for the two best and the two worst sets (step 2)", "reason": why},
        {"what": "the reverse test with ROSE labels", "reason": "the task forbids ROSE for this test"},
        {"what": "the reverse test for the deep sets, and on the earlier simulator's and the null set's pictures (which would give the scale between real and nothing)", "reason": why},
        {"what": "the full-resolution network (frnet) for any set", "reason": why + " (the command names --nets unet)"},
        {"what": "the test mode: no pilot set was scored on a test part", "reason": "rule of the pilot: development mode only"},
        {"what": "few-label runs (--few-labels)", "reason": "rule of the pilot: no few-label run; they belong to the test mode"},
        {"what": "more than 2,000 steps, other learning rates, any tuning of a set or of a label rule", "reason": why},
    ]
    return out


def label_fractions(test: str) -> dict | None:
    """Mean labelled fraction of the real development images by part, from the per-image rows of a record of the bar."""
    for name in (f"dev__sim__nullcurves__{test}__unet__s0", f"dev__filter__{test}__vesselness"):
        p = paths.RUNS_DEV / f"{name}.json"
        if p.exists():
            rec = json.loads(p.read_text())
            lf = per_image(rec, "label_fraction")
            parts = rec["dev_parts"]
            return {"train": float(np.mean([lf[i] for i in parts["train"]])), "val": float(np.mean([lf[i] for i in parts["val"]])),
                    "all": float(np.mean(list(lf.values()))), "from_record": name}
    return None


def sets_as_checked() -> dict:
    """Were the sets, before the first run, the files that the check of the sets left? (checksum lists)"""
    mine = WORK / "logs" / "sets_sha256_before.txt"
    theirs = OCTA / "pilot" / "check" / "out" / "sha256_sets_after_fix.txt"
    if not (mine.exists() and theirs.exists()):
        return {"compared": False}
    a = sorted(line.split() for line in mine.read_text().splitlines() if line.strip())
    b = sorted(line.split() for line in theirs.read_text().splitlines() if line.strip())
    key = lambda rows: sorted((r[1], r[0]) for r in rows)  # noqa: E731
    return {"compared": True, "files": len(a), "files_in_the_check_list": len(b), "identical": key(a) == key(b)}


def checks() -> dict:
    """What was looked at after the runs: the harness's table (check_tables.py), its own consistency check, the state of its folders."""
    out: dict = {"results_dev_state": {}}
    for p in sorted((WORK / "logs").glob("results_dev_state__*.json")):
        d = json.loads(p.read_text())
        out["results_dev_state"][d["label"]] = d
    p = WORK / "logs" / "check_protocol_after_pilot.log"
    if p.exists():
        text = p.read_text()
        import re

        m = re.findall(r"(\d+) checks passed, (\d+) failed", text)
        out["check_protocol"] = {"ran": True, "passed": int(m[-1][0]) if m else None, "failed": int(m[-1][1]) if m else None,
                                 "failed_lines": [line.strip() for line in text.splitlines() if line.strip().startswith(("FAIL", "failed:", "FAILED"))][:20],
                                 "last_lines": text.strip().splitlines()[-3:]}
    p = WORK / "logs" / "protocol_diff_after_pilot.txt"
    if p.exists():
        import re

        m = re.search(r"lines removed: (\d+); lines added: (\d+)", p.read_text())
        if m:
            out["protocol_diff"] = {"lines_removed": int(m.group(1)), "lines_added": int(m.group(2))}
    p = WORK / "logs" / "eval_untouched.json"
    if p.exists():
        out["eval_untouched"] = json.loads(p.read_text())
    return out


def main() -> int:
    doc = report_dev.build()  # the harness's own rows; nothing is written by this call
    tests = {}
    for test in TESTS:
        if test not in doc[datasets.INFO[test].table]:
            continue
        bar, extra = bar_of(test, doc)
        names = DVC2 if test == "rose1_dvc" else SVC6
        rows = [r for r in (row_of_set(n, test, bar) for n in names) if r is not None]
        tests[test] = {**extra, "bar": strip(bar), "rows": rows, "real_label_fraction_by_part": label_fractions(test)}
    pairs = []
    for test in ("octa500_3m", "rose1_svc", "giarratano"):
        for factor, a, b in (
            ("capillaries against trees only, picture-plane instrument", "units_export_svc", "trees_export_svc"),
            ("capillaries against trees only, thin-volume instrument (design units)", "units_physics_svc", "trees_physics_svc"),
            ("capillaries against trees only, thin-volume instrument (design mesh; trees are the trees of this network)", "mesh_physics_svc", "trees_physics_svc"),
            ("thin twigs: mesh against mesh without twigs under 12 um, thin-volume instrument", "mesh_physics_svc", "meshnotwigs_physics_svc"),
            ("capillary design: units against mesh, thin-volume instrument", "units_physics_svc", "mesh_physics_svc"),
            ("instrument: picture plane against thin volume, design units", "units_export_svc", "units_physics_svc"),
            ("instrument: picture plane against thin volume, trees only", "trees_export_svc", "trees_physics_svc"),
        ):
            d = set_against_set(a, b, test)
            if d is not None:
                d["factor"] = factor
                pairs.append(d)
    d = set_against_set("units_export_dvc", "units_physics_dvc", "rose1_dvc")
    if d is not None:
        d["factor"] = "instrument: picture plane against thin volume, design units, deep slab (the pilot's ring rule)"
        pairs.append(d)
    seed_spread = []
    for test, block in tests.items():
        for r in block["rows"]:
            if len(r["seeds"]) > 1:
                a = r["by_part"]["all"]
                seed_spread.append({"set": r["set"], "test": test, "per_seed": a["per_seed"], "range": a["range_between_seeds"], "sd": a["sd_between_seeds"]})
        for k in ("null_set", "earlier_simulator"):
            b = block["bar"].get(k)
            if b and "per_seed" in b["by_part"]["all"]:
                ps = b["by_part"]["all"]["per_seed"]
                seed_spread.append({"set": k, "test": test, "per_seed": ps, "range": float(max(ps) - min(ps)), "sd": b["by_part"]["all"]["sd"]})
    out = {
        "written": time.strftime("%Y-%m-%d %H:%M:%S"),
        "what": "pilot of the pre-training test with the prototype sets: development mode only (real training and validation parts; no test image), U-Net, 2,000 steps",
        "scope": "queue set by the coordinator: stages i to v of pilot/runs_log.md; both instrument prototypes are superseded, so nothing is chosen here",
        "tests": tests, "set_against_set": pairs, "seed_spread": seed_spread, "diagnosis": diagnoses(), "reverse_test": reverse(), "compute": compute(), "not_run": not_run(),
        "sets_as_checked": sets_as_checked(), "checks": checks(),
        "records": {"pilot_dev_records": len(list(paths.RUNS_DEV.glob("dev__sim__pilot_*.json"))), "pilot_weight_files": len(list(paths.WEIGHTS.glob("pilot_*.pt")))},
    }
    OUT.write_text(json.dumps(out, indent=1))
    print("wrote", OUT, f"({OUT.stat().st_size / 1e6:.2f} MB)")
    for test, block in tests.items():
        for r in block["rows"]:
            a = r["by_part"]["all"]
            print(f"  {test:11s} {r['set']:26s} seeds {r['seeds']} {r['primary']} {a['mean']:.3f} (val {r['by_part']['val']['mean']:.3f}) marks {r['scores']['pred_fraction']['mean']:.3f} "
                  f"of {r['scores']['label_fraction']['mean']:.3f}; filter {r['against']['best_filter']['all']['mean']:+.3f} null {r['against']['null_set']['all']['mean']:+.3f} "
                  f"earlier {r['against']['earlier_simulator']['all']['mean']:+.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

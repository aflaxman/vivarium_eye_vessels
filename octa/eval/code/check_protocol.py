"""Does protocol.md say what the run records say?

    python -I check_protocol.py [--data]

1. results.json is what report.py makes from the run records now (all but the time stamp), and
   results.md is its rendering; the same for results_dev.json and results_dev.md of the development
   mode (report_dev.py, records in runs_dev/). Test records and development records are kept apart:
   every record of runs/ was scored on a test part, every record of runs_dev/ on training and
   validation parts and on no test image.
2. protocol.md is what fill_protocol.py makes from results.json now, and no placeholder is left. With
   that, every number of the protocol that is filled in agrees with results.json.
3. The numbers that are typed by hand in the template and the parts: each is recomputed here from the
   run records and the small JSON and log files, written into the sentence that carries it, and the
   sentence is looked up in protocol.md (white space aside). A sentence that is not found means that
   the text and the records disagree, or that the sentence was reworded without this file.
4. With --data, the same for the facts about the data sets (label fractions, the instrument's icon,
   the shared lines of Giarratano, ...). Reads the data, ROSE included; writes nothing; a few seconds.

Not checked here: values quoted from papers (they were compared with research/prior_work_verified.md
by reading), two values quoted from the check of the harness with its own estimator (the stroke width
of the OCTA-500 labels, section 5) and the parameters of the methods where the text only repeats the code.
Exit status 1 if anything differs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datasets  # noqa: E402
import experiments as ex  # noqa: E402
import fill_protocol as fp  # noqa: E402
import models  # noqa: E402
import paths  # noqa: E402
import report  # noqa: E402
import report_dev  # noqa: E402

FAILED: list[str] = []
COUNT = {"ok": 0}
WORDS = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


def squeeze(s: str) -> str:
    return " ".join(s.split())


def check(name: str, ok: bool, detail: str = "") -> None:
    if ok:
        COUNT["ok"] += 1
    else:
        FAILED.append(name)
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail and not ok else ""))


def record(name: str, folder: str = "runs") -> dict:
    return json.loads((paths.EVAL / folder / f"{name}.json").read_text())


def mean(rec: dict, key: str) -> float:
    return rec["summary"][key]["mean"]


def sci(x: float) -> str:
    """0.002 -> 2e-3, as the text writes learning rates."""
    m, e = f"{x:.0e}".split("e")
    return f"{m}e{int(e)}"


class Text:
    def __init__(self, raw: str) -> None:
        self.flat = squeeze(raw)

    def says(self, name: str, sentence: str) -> None:
        check(name, squeeze(sentence) in self.flat, "not in protocol.md: " + squeeze(sentence))


def files_are_current(doc: dict) -> None:
    built = report.build()
    a, b = dict(built), dict(doc)
    a.pop("written"), b.pop("written")
    check("results.json is what the run records give now", json.loads(json.dumps(a)) == b)
    check("results.md is the rendering of results.json", report.markdown(doc) == (paths.EVAL / "results.md").read_text())
    text, left, n = fp.render(doc)
    disk = (paths.EVAL / "protocol.md").read_text()
    check(f"protocol.md is the template filled with results.json ({n} values)", text == disk)
    stray = sorted(set(re.findall(r"\{[A-Z0-9_]+\}", disk)) | set(re.findall(r"\b[A-Z0-9-]+-PLACEHOLDER\b", disk))
                   | set(re.findall(r"\b[A-Z]+(?:-[A-Z]+)+\.(?= [A-Z])", disk)) - {"OCTA-500."})
    check("no placeholder is left in protocol.md", not left and not stray, f"{left} {stray}")
    dev_json, dev_md = paths.EVAL / "results_dev.json", paths.EVAL / "results_dev.md"
    if dev_json.exists():
        built_dev, on_disk = report_dev.build(), json.loads(dev_json.read_text())
        built_dev.pop("written"), on_disk.pop("written")
        check("results_dev.json is what the records of the development mode give now", json.loads(json.dumps(built_dev)) == on_disk)
        check("results_dev.md is the rendering of results_dev.json", report_dev.markdown(json.loads(dev_json.read_text())) == dev_md.read_text())
    else:
        check("the tables of the development mode exist (report_dev.py)", False)


def splits_are_the_written_ones() -> None:
    import tempfile

    disk = json.loads((paths.EVAL / "splits.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        now = json.loads(datasets.write_splits(Path(tmp) / "splits.json").read_text())
    check("splits.json is what datasets.py writes now", now == disk)
    few = [json.loads(p.read_text()) for p in sorted(paths.RUNS.glob("few__*.json"))]
    check(f"the {len(few)} few-label records used the draws written in splits.json, with seed 100 + draw",
          all(r["train_ids"] == disk["few_label_draws"][r["test_set"]][str(r["k"])][r["draw"]] and r["seed"] == 100 + r["draw"] for r in few))
    scored = [json.loads(p.read_text()) for p in sorted(paths.RUNS.glob("*.json")) if not p.name.startswith(("_", "pilot__"))]
    check(f"the {len(scored)} records of the tables and the extra runs were scored on exactly the test part of splits.json",
          all([x["sid"].split("_")[-1] for x in r["per_image"]] == disk["splits"][r["test_set"]]["test"] for r in scored))
    check("runs on all labels used seed 0", all(r["seed"] == ex.SEED for r in scored if r.get("stage") == "supervised"))
    sims = [r for r in scored if r.get("stage") == "simulated"]
    check(f"the {len(sims)} runs on simulated sets in runs/ carry their seed in their name, and all have {ex.STEPS_SIM:,} steps",
          all(r["name"].endswith(f"__s{r['seed']}") and r["steps"] == ex.STEPS_SIM for r in sims))
    # the development mode: its own folder, its own prefix, no test image
    dev = [json.loads(p.read_text()) for p in sorted(paths.RUNS_DEV.glob("*.json"))]
    check("no record of runs/ has the prefix of the development mode, and every record of runs_dev/ has it",
          not list(paths.RUNS.glob(f"{paths.DEV_PREFIX}*")) and all(r["name"].startswith(paths.DEV_PREFIX) for r in dev))
    check(f"the {len(dev)} records of the development mode were scored on exactly the training and validation parts of splits.json, and on no test image",
          bool(dev) and all([x["sid"].split("_")[-1] for x in r["per_image"]] == disk["splits"][r["test_set"]]["train"] + disk["splits"][r["test_set"]]["val"]
                            and not any(x["sid"].startswith("test") for x in r["per_image"]) and r["stage"] in ("simulated_dev", "filter_dev") for r in dev))
    check("no few-label run was made in the development mode", not any("k" in r and "draw" in r for r in dev))


def from_records(doc: dict, t: Text) -> None:
    # section 2 and 3
    icon = datasets.ROSE1_ICON
    icon_px = (icon[0].stop - icon[0].start) * (icon[1].stop - icon[1].start)
    t.says("icon pixels with their margin as a share of the image", f"out of every score ({100 * icon_px / 304**2:.2f} % of the image)")
    dvc = record("sup__rose1_dvc__unet__s0")
    t.says("size of the labelled zone of the deep complex", f"(on average {100 * mean(dvc, 'zone_fraction'):.1f} % of the image;")
    # section 4
    t.says("parameters of the U-Net", f"bilinear up-sampling; {models.count_parameters(models.build('unet')):,} parameters.")
    t.says("parameters of the full-resolution network", f"group normalisation; {models.count_parameters(models.build('frnet')):,} parameters.")
    readme = squeeze((paths.CODE / "README.md").read_text())
    check("parameter counts in code/README.md", f"full resolution, {models.count_parameters(models.build('frnet')):,} parameters; `unet`: "
          f"{models.count_parameters(models.build('unet')):,}" in readme)
    old = record("sup__rose1_dvc__unet__s0", "runs_superseded")
    t.says("the deep-complex U-Net trained twice", f"and scored {mean(old, 'cl_f1'):.3f} and {mean(dvc, 'cl_f1'):.3f} (cl-F1@3)")
    check("... the second of the two with one thread, the first before threads were recorded (two)", dvc["threads"] == 1 and old.get("threads") is None)
    quarter = abs(mean(dvc, "cl_f1") - mean(old, "cl_f1")) / dvc["summary"]["cl_f1"]["sd"]
    check("... 'about a quarter of the spread between the nine test images'", 0.2 <= quarter <= 0.3, f"{quarter:.2f}")
    t.says("thresholds tried", f"the probability threshold ({ex.train.THRESHOLDS[0]} to {ex.train.THRESHOLDS[-1]} in steps of 0.05)")
    t.says("tie rule", f"several thresholds are within {ex.train.THRESHOLD_TIE} of the best the one nearest 0.5 is taken")
    t.says("learning rates", f"learning rate {sci(ex.LR_SCRATCH)} ({sci(ex.LR_FINETUNE)} when starting from pre-trained weights, section 7)")
    t.says("training windows", f"windows of {datasets.INFO['octa500_3m'].crop} x {datasets.INFO['octa500_3m'].crop} px "
           f"({datasets.INFO['giarratano'].crop} x {datasets.INFO['giarratano'].crop} from the 91 px regions of Giarratano; "
           f"{ex.FEW_CROP} x {ex.FEW_CROP} in the few-label runs), batch {ex.train.BATCH};")
    # section 5: the simulated label fractions of the table (the real ones need the data)
    for policy, test in (("`all` (Giarratano)", "giarratano"), ("`large` (OCTA-500)", "octa500_3m"),
                         ("`thick` or `thin` (ROSE-1 superficial)", "rose1_svc"), ("`thin` grown by one pixel (ROSE-1 deep)", "rose1_dvc")):
        t.says(f"simulated label fraction, {test}", f"| {policy} | {record(f'sim__kreitner__{test}__unet__s0')['sim_label_fraction']:.3f} |")
    stroke = record("sim__kreitnerstroke__octa500_3m__unet__s0")
    t.says("label fraction of the stroke label", f"(pixel fraction {stroke['sim_label_fraction']:.3f}; real training labels")
    # section 6 and 9.4: the two modes of the command, the null set
    sp = datasets.SPLITS
    n_dev = {test: len(sp[test]["train"]) + len(sp[test]["val"]) for test in fp.TESTS}
    n_test = {test: len(sp[test]["test"]) for test in fp.TESTS}
    dev_ids = {test: sp[test]["train"] + sp[test]["val"] for test in fp.TESTS}
    t.says("the parts that the development mode scores on",
           f"(Giarratano files {dev_ids['giarratano'][0]}-{dev_ids['giarratano'][-1]}, ROSE-1 train folder {dev_ids['rose1_svc'][0]}-{dev_ids['rose1_svc'][-1]}, "
           f"OCTA-500 eyes {dev_ids['octa500_3m'][0]}-{dev_ids['octa500_3m'][-1]})")
    check("... which are the training and validation parts in one piece, the same for the two slabs of ROSE-1",
          ex.DEV_PARTS == ("train", "val") and dev_ids["rose1_svc"] == dev_ids["rose1_dvc"] and n_dev["rose1_svc"] == n_dev["rose1_dvc"])
    t.says("... their sizes against the test parts in section 6", f"the scoring of {n_dev['giarratano']}, {n_dev['rose1_svc']} or {n_dev['octa500_3m']} real images instead of "
           f"{n_test['giarratano']}, {n_test['rose1_svc']} or {n_test['octa500_3m']}")
    t.says("... and in section 9.4", f"The test parts are small ({n_test['giarratano']} regions, {n_test['rose1_svc']} images, {n_test['octa500_3m']} eyes)")
    t.says("... and in section 9.4, development parts", f"they hold more images ({n_dev['giarratano']} regions, {n_dev['rose1_svc']} images, {n_dev['octa500_3m']} eyes)")
    t.says("... the validation parts in section 9.4", f"part is small ({len(sp['giarratano']['val'])} regions, {len(sp['rose1_svc']['val'])} images, "
           f"{len(sp['octa500_3m']['val'])} eyes)")
    t.says("steps of a run on a simulated set", f"Every set is trained for the same {ex.STEPS_SIM:,} steps")
    t.says("... the same in section 9.4", f"at the {ex.STEPS_SIM:,} steps of every set")
    import make_null_set as mk
    import run_all

    widths = [w for (rng_, _) in mk.CLASSES.values() for w in rng_]
    t.says("the null set: its curves", f"({mk.STEPS[0]} to {mk.STEPS[1]} steps of {mk.STEP:.0f} px with a random turn at every step) of {WORDS[len(mk.CLASSES)]} width classes "
           f"between {min(widths)} and {max(widths)} px")
    t.says("the null set: its strokes", f"`large` the centre lines of the widest class drawn {mk.STROKE_LARGE} px wide")
    check("the null set: one tag in the script, the queue, the tables and the protocol; pictures of 304 px at 9.87 um",
          mk.TAG == fp.NULL_TAG == run_all.NULL_TAG == report.NULL_TAG and mk.SIZE == 304 and mk.PIXEL_UM == 9.87 and mk.NAME == run_all.NULL.name)
    null_recs = [json.loads(p.read_text()) for p in sorted(paths.RUNS.glob(f"sim__{mk.TAG}__*__unet__s{ex.SEED}.json"))]
    check("the null set has a row on each of the four tests, each marked as a null set in its record",
          sorted(r["test_set"] for r in null_recs) == sorted(fp.TESTS) and all(r["sim_role"] == "null" for r in null_recs))
    null_few = [json.loads(p.read_text()) for p in sorted(paths.RUNS.glob(f"few__*__{mk.TAG}.json"))]
    check("... and few-label runs on Giarratano only, all 15", len(null_few) == len(ex.KS) * ex.DRAWS and {r["test_set"] for r in null_few} == {"giarratano"})
    made = re.search(r"real\s+(\d+)m([\d.]+)s", (paths.EVAL / "logs" / "make_null_set.log").read_text())
    t.says("the null set: how long it took to make", f"the null set, made in {WORDS[round(int(made[1]) + float(made[2]) / 60)]} minutes")
    # section 4: the filters
    two_step = {(test, m): fp.two_step(test, m) for test in fp.TESTS for m in ("adaptive_threshold", "vesselness")}
    joint = {key: record(f"filter__{key[0]}__{key[1]}") for key in two_step}
    check("the eight filter rows come from the joint search, and the eight rows of the search in two steps are kept",
          all(r.get("search") == "joint" for r in joint.values()) and all(r is not None and "search" not in r for r in two_step.values()))
    check("the joint search is at least as good on the training images as the search in two steps, in all eight rows",
          all(joint[key]["train_score"] >= two_step[key]["train_score"] for key in joint))
    check("the best filter by training score is also the better one on the test part, on all four sets (no test image had to choose)",
          all(max(("adaptive_threshold", "vesselness"), key=lambda m: joint[(test, m)]["train_score"])
              == max(("adaptive_threshold", "vesselness"), key=lambda m: joint[(test, m)]["summary"][joint[(test, m)]["primary"]]["mean"]) for test in fp.TESTS))
    # section 9.3: both networks below the filter on OCTA-500 by several times the spread between seeds
    seed_sd = float(fp.build_values(doc)["CHECK_SEED_SD_MAX"])
    below = [-fp.paired_row(doc, "octa500_3m", f"{net}, earlier simulator only", "best filter")["primary"]["mean"] for net in ("unet", "frnet")]
    check("OCTA-500: both networks of the earlier simulator are below the filter 'by several times what another seed changes'", all(b > 3 * seed_sd for b in below),
          f"{below} against {seed_sd}")
    # section 7
    s = ex.STEPS_FEW
    t.says("steps of the few-label runs", f"for {s[1]}, {s[2]}, {s[5]}, {s[10]} and {s[20]:,} steps (k = 1, 2, 5, 10, 20) with windows of {ex.FEW_CROP} px")
    t.says("rates of the few-label runs", f"once from scratch (learning rate {sci(ex.LR_SCRATCH)}) and once from the weights trained on the simulated "
           f"set with the label policy of the test ({sci(ex.LR_FINETUNE)})")
    check("every few-label record has the steps, window and rate that section 7 gives",
          all(r["steps"] == s[r["k"]] and r["crop"] == ex.FEW_CROP and abs(r["lr"] - (ex.LR_SCRATCH if r["init"] == "scratch" else ex.LR_FINETUNE)) < 1e-12
              for r in (json.loads(p.read_text()) for p in paths.RUNS.glob("few__*.json"))))
    # the rows that the protocol speaks of: from scratch and after the earlier simulator. A simulated set that
    # was evaluated since adds rows of its own, which must not make this check fail.
    base = {test: [r for r in fp.block(doc, test)["few_labels"] if r["init"] in ("scratch", "kreitner")] for test in fp.TESTS}
    check("three draws for each k and every k up to 20 for every set",
          all(len(r["draws"]) == ex.DRAWS for rows in base.values() for r in rows) and all(len(rows) == 2 * len(ex.KS) for rows in base.values()))
    pilot = json.loads((paths.EVAL / "pilot_finetune.json").read_text())
    for label, test in (("Giarratano (9 validation regions)", "giarratano"), ("OCTA-500 (10 validation eyes)", "octa500_3m")):
        p = pilot[test]
        cells = [p["pre-trained, not trained further"]] + [p[f"k={k}, lr={lr}"] for k in (1, 5) for lr in ("0.001", "0.0003", "0.0001")]
        t.says(f"pilot of the learning rate, {test}", f"| {label} | " + " | ".join(f"{c:.3f}" for c in cells) + " |")
        recs = [record(f"pilot__ft__{test}__k{k}__lr{lr}") for k in (1, 5) for lr in ("0.001", "0.0003", "0.0001")]
        check(f"... scored on the validation part of {test}, not on test images",
              all(r["scored_on"] == "validation part" and r["per_image"][0]["sid"] == datasets.SPLITS[test]["val"][0] for r in recs))
    g = pilot["giarratano"]
    check("with one region every rate is below the untouched network on the validation part",
          all(g[f"k=1, lr={lr}"] < g["pre-trained, not trained further"] for lr in ("0.001", "0.0003", "0.0001")))
    t.says("one region of Giarratano", f"one region of Giarratano is {91 * 91:,} pixels")
    times = s[1] * ex.train.BATCH * ex.FEW_CROP**2 / 91**2
    check("... '500 steps go over it a thousand times'", 900 < times < 1100, f"{times:.0f}")
    few_pilot = {(k, st): record(f"pilot__few__octa500_3m__unet__k{k}__steps{st}") for k, sts in ((1, (140, 280, 560)), (5, (300, 600, 1200))) for st in sts}
    d = {key: mean(r, "dice") for key, r in few_pilot.items()}
    t.says("pilot of the step counts", f"one image, 140 / 280 / 560 steps: Dice {d[(1, 140)]:.3f} / {d[(1, 280)]:.3f} / {d[(1, 560)]:.3f}; five "
           f"images, 300 / 600 / 1,200 steps: {d[(5, 300)]:.3f} / {d[(5, 600)]:.3f} / {d[(5, 1200)]:.3f}.")
    check("... those six pilot runs were scored on the 50 test eyes, with windows of 96 px",
          all(r["n_test"] == 50 and r["per_image"][0]["sid"] == datasets.SPLITS["octa500_3m"]["test"][0] and r["crop"] == 96 for r in few_pilot.values()))
    check("... 'two points per doubling with one image and one with five'",
          all(0.015 <= x <= 0.03 for x in (d[(1, 280)] - d[(1, 140)], d[(1, 560)] - d[(1, 280)]))
          and all(0.005 <= x <= 0.015 for x in (d[(5, 600)] - d[(5, 300)], d[(5, 1200)] - d[(5, 600)])))
    first = fp.first_rate_gains()
    check("the first learning rate: nine runs, two draws for k up to 10, one for k = 20",
          [len(first[k]["first"]) for k in ex.KS] == [2, 2, 2, 2, 1])
    # section 8
    full = record("pilot__sup__octa500_3m__unet")
    sup = record("sup__octa500_3m__unet__s0")
    t.says("the first full run", f"{full['steps']:,} steps) gave Dice {mean(full, 'dice'):.4f} and, at the validation images, "
           + " / ".join(f"{c['select_score']:.3f}" for c in full["curve"]) + f" after {full['curve'][0]['step']} to {full['curve'][-1]['step']:,} steps.")
    t.says("... against the run of the tables", f"was {mean(full, 'dice') - mean(sup, 'dice'):.3f} better: {mean(full, 'dice'):.4f} against {mean(sup, 'dice'):.3f})")
    two = [record(n) for n in ("sup__giarratano__unet__s0", "sup__rose1_svc__unet__s0")]  # the U-Net runs of the tables made with two threads
    per_step = [r["train_time_s"] / r["steps"] for r in two]
    t.says("step time with two threads under load", f"with two threads a step took {min(per_step):.1f} to {max(per_step):.1f} s instead of 0.047 s")
    starts = [line.split()[0] for name in ("run_all_first_start.log", "run_all_history.log")
              for line in (paths.EVAL / "logs" / name).read_text().splitlines() if "runs queued" in line]
    check("the queue was started at 21:28, four more times that evening and at 00:20", [s_[:4] for s_ in starts] == ["21:2", "21:4", "22:0", "22:0", "22:4", "00:2"],
          str(starts))
    selftest = (paths.EVAL / "logs" / "selftest_after_restart.log").read_text()
    n_ok = sum(line.startswith("ok ") for line in selftest.splitlines())
    check("the self-test after the restart: every check passed", "all checks passed" in selftest and "FAIL" not in selftest)
    t.says("... and how many", f"ran the self-test once (all {n_ok} checks passed;")
    bench: dict[tuple[str, int], list[float]] = {}
    for line in (paths.EVAL / "logs" / "bench_threads_after_restart.log").read_text().splitlines():
        m = re.match(r"threads=(\d) .*unet: median (\d+) ms.*frnet: median (\d+) ms", line)
        if m:
            bench.setdefault(("unet", int(m[1])), []).append(int(m[2]) / 1000)
            bench.setdefault(("frnet", int(m[1])), []).append(int(m[3]) / 1000)
    t.says("one thread against two after the restart",
           f"({max(bench[('unet', 1)]):.2f} s against {min(bench[('unet', 2)]):.2f} to {max(bench[('unet', 2)]):.2f} s per U-Net step, "
           f"{min(bench[('frnet', 1)]):.2f} to {max(bench[('frnet', 1)]):.2f} s against {min(bench[('frnet', 2)]):.1f} to {max(bench[('frnet', 2)]):.1f} s "
           "for the full-resolution network)")
    # the queue after the restart (logs/run_all.log, logs/queue_memory.log, runs/_not_run.json)
    queue = [record(fp.run_name(test, stage)) for test, stage in fp.LAST_QUEUE if (paths.RUNS / f"{fp.run_name(test, stage)}.json").exists()]
    left = [fp.run_name(test, stage) for test, stage in fp.LAST_QUEUE if not (paths.RUNS / f"{fp.run_name(test, stage)}.json").exists()]
    check("the runs that the last queue left out are the ones named in runs/_not_run.json", doc.get("not_run") == left, f"{doc.get('not_run')} {left}")
    check("the runs of the last queue used one thread", bool(queue) and all(r["threads"] == 1 for r in queue))
    per_step = [r["train_time_s"] / r["steps"] for r in queue]
    t.says("step time during the last queue", f"a step took {min(per_step):.2f} to {max(per_step):.2f} s")
    log = (paths.EVAL / "logs" / "run_all.log").read_text()
    done = re.search(r"done in ([\d.]+) min; not run: (\d+)", log)
    t.says("how long the last queue ran", f"and the {WORDS[len(queue)]} runs filled {float(done[1]):.0f} minutes")
    check("... and how many runs it left out", int(done[2]) == len(left) and "FAILED" not in log)
    memory = [(int(m[1]), float(m[2])) for m in re.finditer(r"rss_kB (\d+) load ([\d.]+)", (paths.EVAL / "logs" / "queue_memory.log").read_text())]
    loads = [load for rss, load in memory if rss > 0]
    t.says("load while the last queue ran", f"(load {min(loads):.0f} to {max(loads):.0f} while the queue ran)")
    peak = max(rss for rss, _ in memory) / 1e6
    t.says("memory of the last queue", f"The process stayed below {np.ceil(peak * 10) / 10:.1f} GB.")
    check("... which is below the 2 GB allowed", peak < 2.0, f"{peak:.2f} GB")
    # the third session's queue: the sentence counts the records of the bar (its three sets), not the sets evaluated since
    dev_recs = [json.loads(p.read_text()) for p in sorted(paths.RUNS_DEV.glob("*.json"))]
    bar = [r for r in dev_recs if r["stage"] == "filter_dev" or (r["sim_tag"] in fp.BAR_TAGS and r["seed"] == ex.SEED)]
    bar_seeds = [r for r in dev_recs if r["stage"] == "simulated_dev" and r["sim_tag"] in fp.BAR_TAGS and r["seed"] != ex.SEED]
    t.says("the bar of the development mode in section 8: the records of its own sets only",
           f"the bar of the development mode ({len(bar)} records, {sum(r.get('train_time_s', 0.0) + r['eval_time_s'] for r in bar) / 60:.0f} minutes of scoring, no training)")
    check("... none of them was trained for the bar (saved networks and stored filter parameters)", all(r.get("train_time_s", 0.0) == 0.0 for r in bar))
    t.says("... and the further trainings of the bar's U-Nets", f"and {len(bar_seeds)} further trainings of the bar's U-Nets with seeds 1 and 2")
    check("... which have seeds 1 and 2", {r["seed"] for r in bar_seeds} <= {1, 2})
    # section 9.1
    shared = json.loads((paths.EVAL / "giarratano_shared_lines.json").read_text())
    t.says("shared lines of Giarratano", f"so {shared['all']['lines']} lines of 91 pixels were labelled twice by the same rater")
    t.says("... their pixels", f"% of the {shared['all']['pixels']:,} pixels; on the {shared['test_side']['lines']} lines of the test side")
    # section 9.3, no real label
    gp = fp.block(doc, "giarratano")["paired_differences"][0]
    rp = fp.block(doc, "rose1_svc")["paired_differences"][0]
    check("the rows of differences are 'U-Net, earlier simulator only' minus 'best filter'",
          all(p["a"] == "unet, earlier simulator only" and p["b"].startswith("best filter") for p in (gp, rp)))
    check("'the differences are not noise between test images': the filter is better on most images of each set with mask labels",
          all(fp.paired_row(doc, test, "unet, earlier simulator only", "best filter")["primary"]["a_better_on"]
              < 0.25 * fp.paired_row(doc, test, "unet, earlier simulator only", "best filter")["primary"]["n"] for test in ("giarratano", "rose1_svc", "octa500_3m")))
    for test in ("giarratano", "rose1_svc", "octa500_3m"):
        sim, best = fp.net_row(doc, test, "simulated", "unet"), fp.best_filter(doc, test)
        check(f"the earlier simulator does not beat the better filter in Dice on {test}", sim["scores"]["dice"]["mean"] < best["scores"]["dice"]["mean"])
    o = fp.block(doc, "octa500_3m")
    filters = [r for r in o["rows"] if r["stage"] == "filter"]
    sim, sup_row = fp.net_row(doc, "octa500_3m", "simulated", "unet"), fp.net_row(doc, "octa500_3m", "supervised", "unet")
    stroke_row = fp.row(doc, "octa500_3m", "simulated", "unet", "'kreitnerstroke'")
    check("... but is ahead of both in clDice on OCTA-500", all(sim["scores"]["cldice"]["mean"] > f["scores"]["cldice"]["mean"] for f in filters))
    check("with the stroke label it is above both filters in Dice", all(stroke_row["scores"]["dice"]["mean"] > f["scores"]["dice"]["mean"] for f in filters))
    rs = fp.block(doc, "rose1_svc")
    check("... and ahead of filters and of all labels in cl-F1@3 on ROSE-1 superficial",
          all(fp.net_row(doc, "rose1_svc", "simulated", "unet")["scores"]["cl_f1"]["mean"] > r["scores"]["cl_f1"]["mean"]
              for r in rs["rows"] if r["stage"] in ("filter", "supervised") and r["net"] in (None, "unet")))
    # section 9.3, the null set (the numbers of these sentences are filled in; here the words are tested)
    def null(test: str, key: str) -> float:
        return fp.null_row(doc, test)["scores"][key]["mean"]

    def earlier(test: str, key: str) -> float:
        return fp.net_row(doc, test, "simulated", "unet")["scores"][key]["mean"]

    def against_null(test: str) -> dict:
        return fp.paired_row(doc, test, "unet, earlier simulator only", f"unet, null set '{fp.NULL_TAG}'")["primary"]

    check("Giarratano: null set and earlier simulator are 'level' in Dice (within a point), the null set ahead in clDice and cl-F1@1, both below the filter",
          abs(null("giarratano", "dice") - earlier("giarratano", "dice")) < 0.01 and null("giarratano", "cldice") > earlier("giarratano", "cldice")
          and null("giarratano", "cl_f1_t1") > earlier("giarratano", "cl_f1_t1")
          and max(null("giarratano", "dice"), earlier("giarratano", "dice")) < fp.best_filter(doc, "giarratano")["scores"]["dice"]["mean"])
    check("... 'half a point of Dice'", 0.0025 <= abs(against_null("giarratano")["mean"]) <= 0.0075, f"{against_null('giarratano')['mean']:+.4f}")
    gia_best = fp.best_filter(doc, "giarratano")["scores"]
    check("section 9.1: on Giarratano the null set 'reaches the filter in clDice and passes it in cl-F1@1'",
          abs(null("giarratano", "cldice") - gia_best["cldice"]["mean"]) < 0.005 and null("giarratano", "cl_f1_t1") > gia_best["cl_f1_t1"]["mean"])
    check("OCTA-500: the null set's network 'finds half of the labelled vessels'", 0.45 <= null("octa500_3m", "cl_recall") <= 0.55, f"{null('octa500_3m', 'cl_recall'):.3f}")
    check("OCTA-500 and ROSE-1 superficial: the earlier simulator is above the null set by more than ten points",
          all(against_null(test)["mean"] > 0.10 for test in ("octa500_3m", "rose1_svc")))
    check("ROSE-1 superficial: the null set's network 'leaves most real capillaries out' (it marks less than half of the labelled fraction)",
          null("rose1_svc", "pred_fraction") < 0.5 * null("rose1_svc", "label_fraction"))
    values = fp.build_values(doc)
    check("ROSE-1 superficial: the quick null set of the check is the higher floor in Dice, and the earlier simulator does not clear it in cl-F1@3",
          float(values["CHECK_NULL_ROSE1_SVC_DICE"]) > null("rose1_svc", "dice") and float(values["CHECK_NULL_ROSE1_SVC_CL_F1"]) > earlier("rose1_svc", "cl_f1"))
    check("ROSE-1 deep: the null set is above the earlier simulator in cl-F1@3", null("rose1_dvc", "cl_f1") > earlier("rose1_dvc", "cl_f1"))
    check("the null set of the tables is higher than the quick null set on Giarratano and OCTA-500 and lower on ROSE-1 superficial",
          all(null(test, "dice") > float(values[f"CHECK_NULL_{test.upper()}_DICE"]) for test in ("giarratano", "octa500_3m"))
          and null("rose1_svc", "dice") < float(values["CHECK_NULL_ROSE1_SVC_DICE"]))
    quick = json.loads((paths.EVAL / "check" / "out" / "shadow_root" / "eval" / "runs" / "sim__auditfake__giarratano__unet__s0.json").read_text())
    t.says("the quick null set of the check: its size", f"({quick['n_train']} training pictures of 128 px with 17 curves each")
    # section 9.3, the null set with few labels (Giarratano)
    ng = {k: fp.gain_row(doc, "giarratano", k, fp.NULL_TAG)["gain"]["dice"] for k in ex.KS}
    check("null set, few labels: 'about a point with one, two and five regions and nothing from ten on'",
          all(0.005 <= ng[k]["mean"] <= 0.015 for k in (1, 2, 5)) and all(abs(ng[k]["mean"]) < 0.005 for k in (10, 20)), str({k: round(v["mean"], 4) for k, v in ng.items()}))
    pairs = {g["k"]: g["difference"]["dice"] for g in fp.block(doc, "giarratano")["few_label_pairs"] if (g["a"], g["b"]) == ("kreitner", fp.NULL_TAG)}
    # section 9.3 quotes this pair; `report.py --forget-pairs` drops it (this check then crashed with a KeyError instead of saying so)
    named = all(k in pairs for k in ex.KS)
    check(f"the pair 'kreitner' minus '{fp.NULL_TAG}' on the same draws is in the tables (if not: report.py --pair kreitner {fp.NULL_TAG})", named)
    if named:
        check("... the earlier simulator minus the null set: positive in every draw at k = 1 and 2, in two of three at k = 5, nothing from ten on",
              all(x > 0 for k in (1, 2) for x in pairs[k]["per_draw"]) and sum(x > 0 for x in pairs[5]["per_draw"]) == 2 and len(pairs[5]["per_draw"]) == 3
              and all(abs(pairs[k]["mean"]) < 0.005 for k in (10, 20)))
        check("... 'uncertain by nearly its own amount': the spread over draws is more than half the difference at k = 1, 2 and 5",
              all(pairs[k]["sd"] > 0.5 * pairs[k]["mean"] for k in (1, 2, 5)))
    check("... the null set's network is worse after one labelled region than before any, by more than the earlier simulator's",
          fp.few_row(doc, "giarratano", 1, fp.NULL_TAG)["scores"]["dice"]["mean"] < null("giarratano", "dice") - 0.02
          and null("giarratano", "dice") - fp.few_row(doc, "giarratano", 1, fp.NULL_TAG)["scores"]["dice"]["mean"]
          > earlier("giarratano", "dice") - fp.few_row(doc, "giarratano", 1, "kreitner")["scores"]["dice"]["mean"])
    check("... the quick null set of the check lost to scratch at every k, this one at none of k = 1, 2, 5",
          not values["CHECK_NULL_FEW_LOSS"].startswith("-") and all(ng[k]["mean"] > 0 for k in (1, 2, 5)), values["CHECK_NULL_FEW_LOSS"])
    # section 9.4: the bar on the development parts against the same methods on the test parts
    dev = fp.load_dev_doc()
    same_order, n_pairs = True, 0
    for test in fp.TESTS:
        b, tb = fp.dev_block(dev, test), fp.block(doc, test)
        prim = tb["primary"]
        on_dev = {"filter": report.best_filter(b["rows"]), "null": report.pick(b["rows"], "simulated", "unet", role="null"),
                  "earlier": report.pick(b["rows"], "simulated", "unet", tag=report.EARLIER)}
        on_test = {"filter": fp.best_filter(doc, test), "null": fp.null_row(doc, test), "earlier": fp.net_row(doc, test, "simulated", "unet")}
        check(f"the bar of the development mode is complete for {test}: best filter, null set, earlier simulator", all(v is not None for v in on_dev.values()))
        check(f"... and its best filter is the filter of the test tables ({test})", on_dev["filter"]["method"] == on_test["filter"]["method"])
        d = {k: (v["primary_by_part"]["all"]["per_seed"][v["seeds"].index(0)] if "per_seed" in v["primary_by_part"]["all"] else v["primary_by_part"]["all"]["mean"])
             for k, v in on_dev.items()}
        te = {k: v["scores"][prim]["mean"] for k, v in on_test.items()}
        for x, y in (("filter", "null"), ("filter", "earlier"), ("null", "earlier")):
            if abs(d[x] - d[y]) > 0.01 or abs(te[x] - te[y]) > 0.01:
                n_pairs += 1
                same_order &= (d[x] > d[y]) == (te[x] > te[y])
    check(f"filter, null set and earlier simulator stand in the same order on development and test parts wherever two are more than a point apart ({n_pairs} pairs)",
          same_order and n_pairs >= 8)
    gia = fp.dev_block(dev, "giarratano")["rows"]
    gia_null, gia_sim = (report.pick(gia, "simulated", "unet", role="null"), report.pick(gia, "simulated", "unet", tag=report.EARLIER))
    check("Giarratano: 'the development part says the same': null set and earlier simulator within a point there, both with more than one seed, both below the filter",
          abs(gia_null["primary_by_part"]["all"]["mean"] - gia_sim["primary_by_part"]["all"]["mean"]) < 0.01 and min(len(gia_null["seeds"]), len(gia_sim["seeds"])) > 1
          and max(gia_null["primary_by_part"]["val"]["mean"], gia_sim["primary_by_part"]["val"]["mean"]) < report.best_filter(gia)["primary_by_part"]["val"]["mean"])
    spreads = []
    for test in fp.TESTS:
        rows_ = fp.dev_block(dev, test)["rows"]
        a_, b_ = (report.pick(rows_, "simulated", "unet", role="null")["primary_by_part"]["all"], report.pick(rows_, "simulated", "unet", tag=report.EARLIER)["primary_by_part"]["all"])
        if "per_seed" in a_ and "per_seed" in b_:
            spreads.append((a_["sd"], b_["sd"]))
    check(f"development parts: the null set's seeds differ more than the earlier simulator's wherever both have several ({len(spreads)} sets), by 'a point or so' at most",
          len(spreads) >= 2 and all(n_ > e_ for n_, e_ in spreads) and 0.003 < max(n_ for n_, _ in spreads) < 0.02, str(spreads))
    sup_val = {test: report.pick(fp.dev_block(dev, test)["rows"], "supervised", "unet")["primary_by_part"]["val"]["mean"] for test in fp.TESTS}
    check("the all-label column of the development bar is the score that chose the threshold on the validation part",
          all(abs(sup_val[test] - record(f"sup__{test}__unet__s0")["select_score"]) < 1e-12 for test in fp.TESTS))
    # section 9.3, few labels
    def dice(test: str, stage: str) -> float:
        return fp.net_row(doc, test, stage, "unet")["scores"]["dice"]["mean"]

    def scratch(test: str, k: int) -> float:
        return fp.few_row(doc, test, k, "scratch")["scores"]["dice"]["mean"]

    check("Giarratano: nothing from 10 regions on", all(fp.gain_row(doc, "giarratano", k)["gain"]["dice"]["mean"] < 0.005 for k in (10, 20)))
    check("Giarratano: from scratch between two and five regions reach the label-free network",
          scratch("giarratano", 2) < dice("giarratano", "simulated") < scratch("giarratano", 5))
    sds = [fp.few_row(doc, "giarratano", k, "kreitner")["scores"]["dice"]["sd"] for k in (1, 2, 5)]
    t.says("spread between draws on Giarratano", f"by more than the spread between draws ({min(sds):.2f} to {max(sds):.2f} there)")
    for test, n_train, name in (("octa500_3m", 140, "OCTA-500"), ("rose1_svc", 25, "ROSE-1 superficial")):
        above = round(100 * (scratch(test, 1) - dice(test, "simulated")))
        below = round(100 * (dice(test, "supervised") - scratch(test, 1)))
        t.says(f"{name}: one labelled image against no label and all labels",
               f"One labelled image from scratch gives {scratch(test, 1):.3f}: {WORDS[above]} points above the earlier simulator without labels and "
               f"{WORDS[below]} below all {n_train} labelled images.")
        check(f"... {n_train} training images", fp.net_row(doc, test, "supervised", "unet")["method"].endswith(f"({n_train} images)"))
    og = [fp.gain_row(doc, "octa500_3m", k)["gain"]["dice"]["mean"] for k in ex.KS]
    check("OCTA-500: 'about one point up to k = 5 and nothing at k = 20'", all(0.005 <= x <= 0.015 for x in og[:3]) and abs(og[4]) < 0.005, str(og))
    rg = {k: fp.gain_row(doc, "rose1_svc", k)["gain"] for k in ex.KS}
    check("ROSE-1 superficial: Dice lower in every draw from k = 5 on, not at k = 1 and 2",
          all(x < 0 for k in (5, 10, 20) for x in rg[k]["dice"]["per_draw"]) and any(x > 0 for k in (1, 2) for x in rg[k]["dice"]["per_draw"]))
    cl = [rg[k]["cldice"]["mean"] for k in ex.KS]
    f1 = [rg[k]["cl_f1"]["mean"] for k in ex.KS]
    t.says("ROSE-1 superficial: the centre-line scores", f"clDice differs by {min(cl):+.3f} to {max(cl):+.3f} and cl-F1@3 by {min(f1):+.3f} to {max(f1):+.3f} over the five k")
    # the deep complex
    runs = {init: [record(f"few__rose1_dvc__unet__k{k}__d{d_}__{init}") for d_ in range(ex.DRAWS) for k in ex.KS] for init in ("scratch", "kreitner")}
    low = [r for r in runs["scratch"] if mean(r, "cl_f1") < 0.45]
    high = [r for r in runs["scratch"] if mean(r, "cl_f1") >= 0.45]
    lf = [mean(r, "pred_fraction") for r in low]
    steps = sorted({r["steps"] for r in runs["scratch"]})
    t.says("deep complex: the from-scratch runs that did not converge",
           f"for {steps[0]} to {steps[-1]:,} steps, {len(low)} of the {len(runs['scratch'])} runs had not converged: they mark {100 * min(lf):.0f} to "
           f"{100 * max(lf):.0f} % of the image where the label, grown to strokes, marks {100 * mean(low[0], 'label_fraction'):.0f} %, and score "
           f"{min(mean(r, 'cl_f1') for r in low):.2f} to {max(mean(r, 'cl_f1') for r in low):.2f}; the other {WORDS[len(high)]} score "
           f"{min(mean(r, 'cl_f1') for r in high):.2f} to {max(mean(r, 'cl_f1') for r in high):.2f}.")
    t.says("... the same count in section 11", f"{WORDS[len(low)].capitalize()} of the {len(runs['scratch'])} few-label runs from scratch on this set did not converge either")
    sd = [fp.few_row(doc, "rose1_dvc", k, "kreitner")["scores"]["cl_f1"]["sd"] for k in ex.KS]
    rose = [mean(r, "dice_rose_tol") for r in runs["kreitner"]]
    t.says("deep complex: the pre-trained runs", f"spread between draws {min(sd):.2f} to {max(sd):.2f}; ROSE-code Dice {min(rose):.2f} to {max(rose):.2f})")
    check("... 'every run converges': none marks more than twice the labelled fraction",
          all(mean(r, "pred_fraction") < 2 * mean(r, "label_fraction") for r in runs["kreitner"]))
    extras = [record("extra__sup__rose1_dvc__unet__steps3000"), record("extra__sup_pretrained__rose1_dvc__unet")]
    check("the two extra runs: 3,000 steps from scratch, 1,500 from the pre-trained weights, thresholds at 0.95",
          [e["steps"] for e in extras] == [3000, 1500] and all(e["threshold"] == 0.95 for e in extras) and abs(extras[1]["lr"] - ex.LR_FINETUNE) < 1e-12)
    # section 11
    g1 = [record(f"few__giarratano__unet__k1__d{d_}__{init}") for d_ in range(ex.DRAWS) for init in ("scratch", "kreitner")]
    foveal = {str(scan[0]) for scan in datasets.GIARRATANO_SCANS}
    check("problem 6: the threshold is 0.05 exactly for the one-region draws whose region is the first (foveal) one of its scan",
          all((r["threshold"] == 0.05) == (r["train_ids"][0] in foveal) for r in g1) and any(r["threshold"] == 0.05 for r in g1))
    sim_dvc = record("sim__kreitner__rose1_dvc__unet__s0")
    check("problem 3: the network of the earlier simulator marks more of the zone and scores higher in zone than the planned reference",
          mean(sim_dvc, "zone_cl_f1") > mean(dvc, "zone_cl_f1") and mean(sim_dvc, "pred_fraction") > 0.4)
    weights = sorted(p.name for p in paths.WEIGHTS.glob("*.pt"))

    def simulated_only(w: str) -> bool:
        """The weight file belongs to a run that trained on simulated images alone (its record says so), in either mode."""
        for p, stage in ((paths.RUNS / f"sim__{w[:-3]}.json", "simulated"), (paths.RUNS_DEV / f"{paths.DEV_PREFIX}sim__{w[:-3]}.json", "simulated_dev")):
            if p.exists() and json.loads(p.read_text()).get("stage") == stage:
                return True
        return False

    # was: every file name starts with the earlier simulator's tags, which failed as soon as another simulated set had been evaluated
    check("problem 10: the saved weights all come from runs on simulated images alone", bool(weights) and all(simulated_only(w) for w in weights), str(weights))


def from_data(t: Text) -> None:
    from PIL import Image
    from scipy import ndimage as ndi

    import metrics

    train = {name: datasets.load(name, "train") for name in ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc")}
    frac = {name: float(np.mean([s.target.mean() for s in ss])) for name, ss in train.items()}
    sims = {name: json.loads((paths.RUNS / f"sim__kreitner__{name}__unet__s0.json").read_text())["sim_label_fraction"] for name in train}
    for policy, name in (("`all` (Giarratano)", "giarratano"), ("`large` (OCTA-500)", "octa500_3m"),
                         ("`thick` or `thin` (ROSE-1 superficial)", "rose1_svc"), ("`thin` grown by one pixel (ROSE-1 deep)", "rose1_dvc")):
        t.says(f"label fraction of the real training labels, {name}", f"| {policy} | {sims[name]:.3f} | {frac[name]:.3f} |")
    t.says("... and beside the stroke label", f"real training labels {frac['octa500_3m']:.3f}). It is this harness's label")
    thin = float(np.mean([s.centre.mean() for s in train["rose1_svc"]]))
    skel = float(np.mean([metrics.skeleton(s.target).mean() for s in train["giarratano"]]))
    t.says("centre-line pixels per pixel", f"It holds {thin:.3f} centre-line pixels per pixel where the Giarratano label, same instrument and slab, holds {skel:.3f}")
    check("... 'four tenths of the vessel length'", 0.35 <= thin / skel <= 0.45, f"{thin / skel:.2f}")
    # ROSE-1 files
    def stack(slab: str, kind: str, ext: str = "tif") -> np.ndarray:
        return np.stack([np.asarray(Image.open(paths.ROSE1 / slab / part / kind / f"{i:02d}.{ext}").convert("L"))
                         for part, n in (("train", 30), ("test", 9)) for i in range(1, n + 1)])

    img = stack("SVC", "img").astype(float)
    const = img.std(axis=0) < 1.0
    ys, xs = np.nonzero(const)
    t.says("the icon of the instrument", f"the same {int(const.sum())} pixels in all 39 images of a slab (rows {ys.min()}-{ys.max()}, columns {xs.min()}-{xs.max()})")
    icon = np.zeros(const.shape, bool)
    icon[datasets.ROSE1_ICON] = True
    check("... lies inside the pixels that the loader takes out", bool((const <= icon).all()))
    gt, thick, thin_gt, deep = (stack(s, k) > 0 for s, k in (("SVC", "gt"), ("SVC", "thick_gt"), ("SVC", "thin_gt"), ("DVC", "gt")))
    check("gt is thick_gt or thin_gt in all 39 superficial images", bool((gt == (thick | thin_gt)).all()))
    t.says("centre lines inside the thick label", f"({100 * (thick & thin_gt).sum() / thin_gt.sum():.0f} % of its pixels lie inside `thick_gt`)")
    n_px = deep.sum(axis=(1, 2))
    yy, xx = np.mgrid[0:304, 0:304]
    radii = [np.hypot(yy[a] - 151.5, xx[a] - 151.5) for a in deep]
    q = np.mean([np.quantile(r, [0.05, 0.95]) for r in radii], axis=0)  # the mean of the per-image percentiles
    pooled = np.concatenate(radii)
    lo, hi = np.quantile(pooled, [0.05, 0.95])
    inside = float(((pooled >= round(q[0])) & (pooled <= round(q[1]))).mean())
    t.says("the deep-complex label", f"It marks {n_px.min()} to {n_px.max():,} pixels per image (mean {n_px.mean():.0f}; {100 * deep.mean():.1f} % of the image), "
           f"all in a ring around the image centre: of the marked pixels of the {len(deep)} images together, 90 % lie between {lo:.0f} and {hi:.0f} pixels from "
           f"the centre and {100 * inside:.0f} % between {q[0]:.0f} and {q[1]:.0f} pixels ({q[0]:.0f} and {q[1]:.0f} are the means of the per-image 5th and 95th percentiles;")
    # the zone of the deep complex on the test images
    whole, ring = [], []
    for s in datasets.load("rose1_dvc", "test"):
        cen = s.centre & s.valid
        zone = metrics.labelled_zone(cen, 3.0)
        near = ndi.distance_transform_edt(~cen) <= 3.0
        lab, n = ndi.label(zone & ~near)
        centre = lab == (int(np.argmax(ndi.sum(zone & ~near, lab, range(1, n + 1)))) + 1)
        whole.append((near & zone).sum() / zone.sum())
        ring.append((near & zone & ~centre).sum() / (zone & ~centre).sum())
    t.says("pixels of the zone within three pixels of a labelled line", f"about four fifths of its pixels ({np.mean(ring):.2f} on the nine test images) lie within three pixels of a labelled line")
    t.says("... of the whole zone", f"zone without its line-free centre, {np.mean(whole):.2f} of the whole zone)")
    # Giarratano
    im = {i: np.asarray(Image.open(paths.GIARRATANO / "original_images" / f"{i}.tif")).astype(int) for i in range(1, 56)}
    pairs = [(a, b) for a in im for b in im if a != b and (np.array_equal(im[a][-1, :], im[b][0, :]) or np.array_equal(im[a][:, -1], im[b][:, 0]))]
    group = {i: i for i in im}
    for a, b in pairs:
        ga, gb = group[a], group[b]
        group = {i: (gb if g == ga else g) for i, g in group.items()}
    sizes = np.bincount(list(group.values()))
    multi = sizes[sizes > 1]
    t.says("the scans of Giarratano", f"in {len(pairs)} pairs (`code/inspect_giarratano_groups.py`). That joins {int(multi.sum())} of the 55 files into {len(multi)} scans")
    alone = sorted(i for i in im if sizes[group[i]] == 1)
    check("... the regions without a neighbour, and the scans in the code", alone == [10, 11, 12, 15, 16, 27, 30, 46, 47]
          and all(len({group[i] for i in scan}) == 1 for scan in datasets.GIARRATANO_SCANS if len(scan) > 1 and scan != [10, 11, 12]))
    # OCTA-500 copy
    values = [len(np.unique(np.asarray(Image.open(next(p for p in (paths.OCTA500_3M / s / "image" / f"{sid}.bmp" for s in ("train", "val", "test")) if p.exists())))))
              for part in ("train", "val", "test") for sid in datasets.SPLITS["octa500_3m"][part]]
    t.says("grey values of the OCTA-500 copy", f"The image files have {min(values)} to {max(values)} distinct grey values")
    octa = {s_.sid: s_ for s_ in train["octa500_3m"]}
    same = [(a, b) for i, a in enumerate(sorted(octa)) for b in sorted(octa)[i + 1:] if np.array_equal(octa[a].image, octa[b].image)]
    check("the OCTA-500 copy holds one eye twice in its training part: 10333 and 10388", same == [("10333", "10388")], str(same))
    t.says("... its two labels", f"so the training part has {len(octa) - len(same)} distinct eyes. The two labels agree with a Dice of "
           f"{metrics.dice(octa['10333'].target, octa['10388'].target):.3f}:")
    t.says("... the same number in section 9.1", f"with two labels, and the two agree with a Dice of {metrics.dice(octa['10333'].target, octa['10388'].target):.3f} (section 11, point 9)")
    # the null set: its targets are the label fractions of the training parts, and the set on disk is what its script makes
    import make_null_set

    thick = float(np.mean([s_.target.mean() for s_ in datasets.load("rose1_svc_thick", "train")]))
    real = {"all": frac["giarratano"], "large": frac["octa500_3m"], "thick": thick, "thin": thin}
    check("the targets of the null set are the label fractions of the real training parts", all(abs(make_null_set.TARGETS[k] - v) < 0.0005 for k, v in real.items()),
          str({k: round(v, 4) for k, v in real.items()}))
    null_meta = json.loads((paths.SIMSETS / make_null_set.NAME / "meta.json").read_text())
    check("the null set on disk is what code/make_null_set.py makes (first five pictures and labels)", make_null_set.check())
    check("... its label fractions are within 0.005 of the targets, and its meta.json says what the script says",
          all(abs(null_meta["label_fractions"][k] - make_null_set.TARGETS[k]) < 0.005 for k in real) and null_meta["role"] == "null"
          and null_meta["mean_curves_per_image"] == make_null_set.MEAN_CURVES and null_meta["n_images"] == len(list((paths.SIMSETS / make_null_set.NAME / "images").glob("*.png"))))
    # section 11, point 13: larger components on the deep complex, training images of the search only
    import filters

    probe = {}
    search = filters.search_images(datasets.INFO["rose1_dvc"], train["rose1_dvc"])
    for method in ("adaptive_threshold", "vesselness"):
        rec = json.loads((paths.RUNS / f"filter__rose1_dvc__{method}.json").read_text())
        params = {k: (tuple(v) if isinstance(v, list) else v) for k, v in rec["params"].items()}
        maps = [filters.METHODS[method][2](filters._prep(s_), **params) > rec["cut"] for s_ in search]
        probe[method] = np.mean([filters._primary_by_min_size(m, s_, datasets.INFO["rose1_dvc"], (40, 80)) for m, s_ in zip(maps, search)], axis=0)
    a, v_ = probe["adaptive_threshold"], probe["vesselness"]
    t.says("larger components on the deep complex", f"a smallest component of 80 px lifts the adaptive threshold's score on the {WORDS[len(search)]} training images of the "
           f"search from {a[0]:.3f} to {a[1]:.3f} (the vesselness filter's falls from {v_[0]:.3f} to {v_[1]:.3f})")
    # the earlier simulator's shipped label at two other covers (first ten labels)
    ids = sorted(p.stem for p in (paths.KREITNER / "labels").iterdir())[:10]
    cover = [np.asarray(Image.open(paths.KREITNER / "labels" / f"{i}.png")).astype(bool).reshape(304, 4, 304, 4).mean(axis=(1, 3)) for i in ids]
    t.says("the earlier simulator's label at other covers", f'With "any cover" the label would mark {100 * np.mean([(c > 0).mean() for c in cover]):.0f} % of the pixels, '
           f"with half cover {100 * np.mean([(c >= 0.5).mean() for c in cover]):.0f} %.")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", action="store_true", help="also recompute the facts about the data sets (reads them; a few seconds)")
    args = ap.parse_args()
    doc = fp.load_doc()
    files_are_current(doc)
    splits_are_the_written_ones()
    t = Text((paths.EVAL / "protocol.md").read_text())
    from_records(doc, t)
    if args.data:
        from_data(t)
    print(f"{COUNT['ok']} checks passed, {len(FAILED)} failed" + ("" if args.data else " (facts about the data not checked: --data)"))
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())

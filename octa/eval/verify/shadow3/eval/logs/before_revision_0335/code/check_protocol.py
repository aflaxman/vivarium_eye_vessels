"""Does protocol.md say what the run records say?

    python -I check_protocol.py [--data]

1. results.json is what report.py makes from the run records now (all but the time stamp), and
   results.md is its rendering.
2. protocol.md is what fill_protocol.py makes from results.json now, and no placeholder is left. With
   that, every number of the protocol that is filled in agrees with results.json.
3. The numbers that are typed by hand in the template and the parts: each is recomputed here from the
   run records and the small JSON and log files, written into the sentence that carries it, and the
   sentence is looked up in protocol.md (white space aside). A sentence that is not found means that
   the text and the records disagree, or that the sentence was reworded without this file.
4. With --data, the same for the facts about the data sets (label fractions, the instrument's icon,
   the shared lines of Giarratano, ...). Reads the data, ROSE included; writes nothing; a few seconds.

Not checked here: values quoted from papers (they were compared with research/prior_work_verified.md
by reading) and the parameters of the methods where the text only repeats the code.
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
    single = [r for r in scored if r.get("stage") in ("supervised", "simulated")]
    check("runs on all labels and on simulated sets used seed 0", all(r["seed"] == ex.SEED for r in single))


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
    # section 9.1
    shared = json.loads((paths.EVAL / "giarratano_shared_lines.json").read_text())
    t.says("shared lines of Giarratano", f"so {shared['all']['lines']} lines of 91 pixels were labelled twice by the same rater")
    t.says("... their pixels", f"% of the {shared['all']['pixels']:,} pixels; on the {shared['test_side']['lines']} lines of the test side")
    # section 9.3, no real label
    gp = fp.block(doc, "giarratano")["paired_differences"][0]
    rp = fp.block(doc, "rose1_svc")["paired_differences"][0]
    check("the rows of differences are 'U-Net, earlier simulator only' minus 'best filter'",
          all(p["a"] == "unet, earlier simulator only" and p["b"].startswith("best filter") for p in (gp, rp)))
    t.says("images on which the filter is better", f"on Giarratano the filter is better on {gp['primary']['n'] - gp['primary']['a_better_on']} of the "
           f"{gp['primary']['n']} regions, on ROSE-1 superficial on all {rp['primary']['n']} images")
    check("... 'all' images of ROSE-1 superficial", rp["primary"]["a_better_on"] == 0)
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
        """The weight file belongs to a run that trained on simulated images alone (its record says so)."""
        p = paths.RUNS / f"sim__{w[:-3]}.json"
        return p.exists() and json.loads(p.read_text()).get("stage") == "simulated"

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
    q = np.mean([np.quantile(np.hypot(yy[a] - 151.5, xx[a] - 151.5), [0.05, 0.95]) for a in deep], axis=0)
    t.says("the deep-complex label", f"It marks {n_px.min()} to {n_px.max():,} pixels per image (mean {n_px.mean():.0f}; {100 * deep.mean():.1f} % of the image), "
           f"90 % of them between {q[0]:.0f} and {q[1]:.0f} pixels from the image centre")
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

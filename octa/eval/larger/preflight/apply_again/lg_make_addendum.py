"""E35: writes addendum.md, the rules of the experiment with a wider network, with its plan block. No PyTorch; trains nothing.

    ( ulimit -v 6000000; nice -n 15 PY -I -B code/lg_make_addendum.py )          writes ../addendum.md if there is none
    ... --rewrite                                                              writes it again; REFUSED once runs/ holds a record

After eval/draws/build/code/dr_make_addendum.py. The text is written from sections 4.1 to 4.14 of the judge's design
(eval/e35_design/judge/design.md) and the coordinator's decisions (D24). Sections 4.1, 4.9, 4.10, 4.12, 4.13 and 4.14 of the
design are taken into the addendum WORD FOR WORD (read from the design's file, so that no word of a rule is typed twice);
what the builder had to choose is said in section 10 of the addendum. Every number of the plan block is computed here from
its source: the draws by the harness's own datasets.few_label_draw, the fingerprints by simset.fingerprint, the SHA-256 of
every file from the file. An addendum is never changed after a training has run under it.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

import datasets  # noqa: E402  the harness's; no PyTorch
import simset  # noqa: E402

TEST = "octa500_3m"
DESIGN = fd_paths.EVAL / "e35_design" / "judge" / "design.md"
FACTS = fd_paths.EVAL / "e35_design" / "scout" / "facts.md"
OCTA = str(fd_paths.OCTA)


def sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def design_section(number: str) -> str:
    """The body of one section 4.x of the design, word for word (without its heading line)."""
    lines = DESIGN.read_text().splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith(f"### {number} "))
    end = next(i for i in range(start + 1, len(lines)) if lines[i].startswith("### ") or lines[i].startswith("## "))
    return "\n".join(lines[start + 1:end]).strip("\n")


def short(path: Path | str) -> str:
    return str(path).replace(OCTA + "/", "octa/")


def build_plan() -> dict:
    fourth = json.loads(fd_paths.FOURTH_ADDENDUM.read_text().split(fd_plan.BEGIN, 1)[1].split(fd_plan.END, 1)[0].strip().split("\n", 1)[1].rsplit("```", 1)[0])
    third = json.loads(fd_paths.THIRD_ADDENDUM.read_text().split(fd_plan.BEGIN, 1)[1].split(fd_plan.END, 1)[0].strip().split("\n", 1)[1].rsplit("```", 1)[0])
    f4, f3 = fourth["starts"][TEST], third["starts"][TEST]

    def saved(set_: str, seed: int, src: dict, file: str | None = None, record: str | None = None, kind: str | None = None) -> dict:
        file = file or src["file"]
        assert sha(Path(file)) == src["sha256"], file
        return {"origin": "saved", "set": set_, "seed": seed, "file": str(file), "sha256": src["sha256"], "record": record or src["record"], "record_kind": kind or src["record_kind"],
                "zero_threshold": src["zero_threshold"]}

    def made(set_: str, seed: int) -> dict:
        return {"origin": "made", "set": set_, "seed": seed}

    weights = fd_paths.EVAL / "weights"
    small = {
        "U_s0": saved("U", 0, f4["U_s0"]), "U_s1": saved("U", 1, f4["U_s1"]), "N_s0": saved("N", 0, f4["null_s0"]), "N_s1": saved("N", 1, f4["null_s1"]),
        "C1_s0": saved("C1", 0, f3["nullcurves"], weights / "nullcurves__octa500_3m__unet__s0.pt", str(fd_paths.DEV_RUNS / "dev__sim__nullcurves__octa500_3m__unet__s0.json"), "harness_dev"),
        "C1_s1": saved("C1", 1, f3["nullcurves_t2"], weights / "nullcurves__octa500_3m__unet__s1.pt", str(fd_paths.DEV_RUNS / "dev__sim__nullcurves__octa500_3m__unet__s1.json"), "harness_dev"),
        "C2_s0": made("C2", 0), "C2_s1": made("C2", 1),
    }
    wide = {f"{x}_s{s}": made(x, s) for x in ("U", "N", "C1", "C2") for s in (0, 1)}
    eight = list(small)
    assert list(wide) == eight
    info = datasets.INFO[TEST]
    what = {"U": "this project's set U of the tree experiment (engine as it is, 24 eyes 6501 to 6524, large-vessel label cut by lumen)",
            "N": "this project's null set: the same eyes and trees as U; capillary bed, added traits and noise drawn again (the tree experiment's check)",
            "C1": "random curves, seed 20261203 (the harness's null set, make_null_set.py)",
            "C2": "random curves, second draw, seed 20261204, made by this experiment with the same function"}
    sim_sets = {}
    for name, folder in fd_paths.SET_FOLDERS.items():
        ids = simset.identifiers(folder)
        n_val = max(1, len(ids) // 10)
        sim_sets[name] = {"kind": "project" if name in ("U", "N") else "curves", "draw_of_its_kind": 1 if name in ("U", "C1") else 2, "folder": str(folder),
                          "fingerprint": simset.fingerprint(folder, info.policy), "n_train": len(ids) - n_val, "n_select": n_val, "what": what[name]}
    manifest = json.loads((fd_paths.UNTRAINED / "manifest.json").read_text())
    assert manifest["all_hold"]
    untrained: dict = {}
    for r in manifest["files"]:
        assert sha(Path(r["file"])) == r["sha256"]
        untrained.setdefault(r["net"], {}).setdefault(r["start"], {})[str(r["draw"])] = {"seed": r["seed"], "file": r["file"], "sha256": r["sha256"]}
    draws = [0, 1, 2, 3, 4, 5]
    draw_ids = [datasets.few_label_draw(TEST, 5, d) for d in draws]
    assert draw_ids[:3] == fourth["draw_ids"][TEST]["5"] and all(set(x) <= set(datasets.SPLITS[TEST]["train"]) for x in draw_ids)
    both = ["unet_w32", "unet"]
    fast_all = [["fast", i] for i in ["scratch", "scratch_b"] + eight]
    d4 = f"{fd_paths.FOURTH_RUNS}"
    d3 = f"{fd_paths.THIRD_RUNS}"
    known4 = fourth["known_before"]["zero_label"]
    plan = {
        "experiment": "E35",
        "design": {"file": str(DESIGN), "sha256": sha(DESIGN), "facts": str(FACTS), "facts_sha256": sha(FACTS)},
        "first_addendum_sha256": sha(fd_paths.FIRST_ADDENDUM), "second_addendum_sha256": sha(fd_paths.SECOND_ADDENDUM),
        "third_addendum_sha256": sha(fd_paths.THIRD_ADDENDUM), "fourth_addendum_sha256": sha(fd_paths.FOURTH_ADDENDUM),
        "tests": [TEST],
        "k": 5,
        "nets": {"unet": {"channels": [16, 32, 64], "parameters": 118305, "what": "the harness's small U-Net, models.SmallUNet((16, 32, 64))"},
                 "unet_w32": {"channels": [32, 64, 128], "parameters": 471617, "what": "the same class with twice the widths, models.SmallUNet((32, 64, 128)); registered by name in the experiment's process"}},
        "net_order": both,
        "inits": ["scratch", "scratch_b"] + eight,
        "sim_sets": sim_sets,
        "starts": {TEST: {"unet": small, "unet_w32": wide}},
        "untrained": untrained,
        "draws": draws,
        "steps": {"5": 600},
        "window_px": 64, "batch": 4, "lr_scratch": 0.002, "lr_finetune": 0.0003, "seed_base": 100, "threads": 1,
        "pretraining": {"steps": 2000, "lr": 0.002, "window_px": 96, "batch": 4, "seeds": [0, 1], "threshold_from": "the last tenth of the set's sorted pictures", "scored": "the ten validation eyes"},
        "variants": {
            "fast": {"what": "every arm at 0.002, the harness's rate of training from scratch; 600 steps", "steps_factor": 1, "lr_scratch": 0.002, "lr_pretrained": 0.002, "inits": "all"},
            "slow": {"what": "every arm at 0.0003, the harness's rate of training further; 600 steps", "steps_factor": 1, "lr_scratch": 0.0003, "lr_pretrained": 0.0003, "inits": "all"},
            "fastlong": {"what": "training from scratch at 0.002 with twice the steps: the harness's schedule over 1,200 steps", "steps_factor": 2, "lr_scratch": 0.002, "lr_pretrained": 0.002, "inits": ["scratch"]},
        },
        "blocks": [
            {"name": "G0: the gate", "group": "G0", "kind": "gate", "test": TEST,
             "jobs": [{"kind": "few", "variant": "fast", "draw": 0, "init": "scratch", "net": "unet"},
                      {"kind": "few", "variant": "fast", "draw": 0, "init": "scratch_as_file", "net": "unet"},
                      {"kind": "pre", "set": "U", "seed": 0, "net": "unet"},
                      {"kind": "few", "variant": "fast", "draw": 0, "init": "scratch", "net": "unet_w32"},
                      {"kind": "few", "variant": "fast", "draw": 0, "init": "scratch_b", "net": "unet_w32"}]},
            {"name": "P1: the pre-trainings", "group": "P1", "kind": "pre", "test": TEST,
             "jobs": [[x, s, "unet_w32"] for s in (0, 1) for x in ("U", "C1", "N", "C2")] + [["C2", 0, "unet"], ["C2", 1, "unet"]]},
            {"name": "Z: no label, eight networks of each size", "group": "Z", "kind": "zero", "test": TEST, "nets": both, "inits": eight},
            {"name": "A5: fast, draws 0-2, both sizes: scratch, scratch_b, the eight starts", "group": "A5", "test": TEST, "k": 5, "draws": [0, 1, 2], "nets": both, "cells": fast_all},
            {"name": "L5: fastlong, draws 0-2, both sizes: scratch", "group": "L5", "test": TEST, "k": 5, "draws": [0, 1, 2], "nets": both, "cells": [["fastlong", "scratch"]]},
            {"name": "A5b: fast, draws 3-5, both sizes: scratch, scratch_b, U_s0, U_s1, N_s0, N_s1", "group": "A5b", "test": TEST, "k": 5, "draws": [3, 4, 5], "nets": both,
             "cells": [["fast", i] for i in ("scratch", "scratch_b", "U_s0", "U_s1", "N_s0", "N_s1")]},
            {"name": "S5q: slow, draws 0-2, both sizes: the eight starts", "group": "S5q", "test": TEST, "k": 5, "draws": [0, 1, 2], "nets": both, "cells": [["slow", i] for i in eight]},
            {"name": "S5s: slow, draws 0-2, both sizes: scratch, scratch_b", "group": "S5s", "test": TEST, "k": 5, "draws": [0, 1, 2], "nets": both, "cells": [["slow", "scratch"], ["slow", "scratch_b"]]},
        ],
        "gate": {"scratch_loss_last_max": 0.45, "pretraining_loss_last_max": 0.31, "first_wide_pretraining": ["U", 0, "unet_w32"],
                 "pretraining_check": {"set": "U", "seed": 0, "net": "unet", "sha256": small["U_s0"]["sha256"]},
                 "planted_cell_record": f"{d4}/draws__fast__octa500_3m__unet__k5__d0__scratch.json"},
        "made_again": {"net": "unet", "draws": [0, 1, 2], "variants": ["fast", "slow"], "records": {TEST: {
            "scratch": {"folder": d4, "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__scratch"},
            "U_s0": {"folder": d4, "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__U_s0"},
            "U_s1": {"folder": d4, "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__U_s1"},
            "N_s0": {"folder": d4, "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__null_s0"},
            "N_s1": {"folder": d4, "name": "draws__{variant}__octa500_3m__unet__k5__d{draw}__null_s1"},
            "C1_s0": {"folder": d3, "name": "fewequal__{variant}__octa500_3m__unet__k5__d{draw}__nullcurves"},
            "C1_s1": {"folder": d3, "name": "fewequal__{variant}__octa500_3m__unet__k5__d{draw}__nullcurves_t2"}}}},
        "primary": {TEST: "dice"},
        "scored_ids": {TEST: list(datasets.SPLITS[TEST]["val"])},
        "draw_ids": {TEST: {"5": draw_ids}},
        "floors": {TEST: 0.01},
        "budget_minutes": 360,
        "planned_seconds": {"cell": {"unet": 46, "unet_w32": 108}, "cell_fastlong": {"unet": 80, "unet_w32": 205}, "pre": {"unet": 240, "unet_w32": 630}, "zero": {"unet": 120, "unet_w32": 360},
                            "tests": 122},
        "time_limit_s": {"cell": 600, "cell_fastlong": 1200, "pre": 1800, "zero": 1200, "tests": 900},
        "reading": {"t": {"6": 2.571, "5": 2.776, "4": 3.182, "3": 4.303}, "floor": 0.010, "trained_out_below": 0.005, "small": "unet", "wider": "unet_w32",
                    "scratch_starts": ["scratch", "scratch_b"], "project_starts": ["U_s0", "U_s1", "N_s0", "N_s1"], "curve_starts": ["C1_s0", "C1_s1", "C2_s0", "C2_s1"],
                    "kinds": {"project": ["U", "N"], "curves": ["C1", "C2"]}, "q1_draws": [0, 1, 2, 3, 4, 5], "q2_draws": [0, 1, 2],
                    "every_sentence": "five labels, OCTA-500 validation part, large-vessel label, 0.12 and 0.47 million parameters"},
        "thresholds_kept": {"harness_grid": [round(0.05 * i, 2) for i in range(1, 20)], "wider_grid_adds": [0.002, 0.005, 0.01, 0.02, 0.03, 0.04, 0.96, 0.97, 0.98, 0.99, 0.995, 0.998],
                            "fine_grid": "0.01 to 0.99 in steps of 0.01", "number": 103},
        "known_before": {
            "what": "numbers that were known when this text was fixed (the design quotes them from the validation-part records of E27c and E27d); nothing of it is a result of this experiment",
            "small_network_gain_per_draw_fast_k5": [0.0140, 0.0231, 0.0261], "small_network_gain_mean_and_sd_fast_k5": [0.0211, 0.0063],
            "small_network_scratch_per_draw_fast_k5": [0.8864, 0.8780, 0.8686], "small_network_four_project_starts_per_draw_fast_k5": [0.9004, 0.9011, 0.8948],
            "small_network_project_minus_C1_k5": {"fast": 0.0015, "slow": 0.0165}, "third_experiment_project_minus_curves_slow_k5": [0.0136, 0.0194],
            "small_network_two_draws_of_the_project_set_after_labels_at_most": 0.0016, "small_network_two_seeds_of_the_curves_after_labels": [0.0024, 0.0058],
            "small_network_end_loss": {"scratch_fast_k5": [0.23, 0.27], "scratch_slow": [0.64, 0.83], "pretraining_on_U_s0": 0.2563, "pretraining_on_C1_s0": 0.5884, "pretraining_on_C1_s1": 0.5785},
            "zero_label_small_network": {"U_s0": known4["U_s0"], "U_s1": known4["U_s1"], "N_s0": known4["null_s0"], "N_s1": known4["null_s1"]},
        },
    }
    return plan


def minutes(seconds: float) -> str:
    return f"{seconds / 60.0 + 1e-9:.2f}"


def text_of(plan: dict, fixed: str) -> str:
    st = plan["starts"][TEST]["unet"]
    sets = plan["sim_sets"]
    un = plan["untrained"]
    table = fd_plan.block_table(plan)
    total = sum(r["planned_s"] for r in table)
    rows, run = [], 0.0
    what = {"G0": "THE GATE. The planted tests that load PyTorch (no training). Small `scratch`, fast, draw 0 (must be the fourth experiment's record). The same cell from the untrained file built under the seed 100, `scratch_as_file` (must be that record again). The small network pre-trained on U with seed 0 again (must be the saved network bit for bit: every entry of its file, section 10, point 17). Wider `scratch` and `scratch_b`, fast, draw 0 (stop rules of 3.2). Then the gate's check.",
            "P1": "Wider network: U_s0 (then its stop rule), C1_s0, N_s0, C2_s0, U_s1, C1_s1, N_s1, C2_s1. Small network: C2_s0, C2_s1.",
            "Z": "no label: the 16 networks on the ten validation eyes, each at its own threshold (it must give its record's scores again) and at a threshold from the 140 real training eyes; two jobs, one per size",
            "A5": "fast, draws 0-2, both sizes: `scratch`, `scratch_b`, the eight starts", "L5": "fastlong, draws 0-2, both sizes: `scratch`",
            "A5b": "fast, draws 3-5, both sizes: `scratch`, `scratch_b`, `U_s0, U_s1, N_s0, N_s1`", "S5q": "slow, draws 0-2, both sizes: the eight starts",
            "S5s": "slow, draws 0-2, both sizes: `scratch`, `scratch_b`"}
    for r in table:
        run += r["planned_s"]
        n = r["pretrainings"] + r["cells"]
        note = f"{r['pretrainings']} pre-training, {r['cells']} cell (and {r['run_here_counted_later']} cells of A5)" if r["group"] == "G0" else str(n)
        rows.append(f"| {r['group']} | {what[r['group']]} | {note} | {minutes(r['planned_s'])} | {minutes(run)} |")
    saved_rows = []
    for name in ("U_s0", "U_s1", "N_s0", "N_s1", "C1_s0", "C1_s1"):
        s = st[name]
        saved_rows.append(f"| `{name}` | `{short(s['file'])}` | `{s['sha256']}` | `{short(s['record'])}` (`{s['record_kind']}`) | {s['zero_threshold']} |")
    set_rows = [f"| {n} | {v['what']} | `{short(v['folder'])}` | {v['n_train']} + {v['n_select']} | `{v['fingerprint']}` |" for n, v in sets.items()]
    un_rows = []
    for net in ("unet", "unet_w32"):
        for d in range(6):
            u = un[net]["scratch_b"][str(d)]
            un_rows.append(f"| `scratch_b` | `{net}` | {d} | {u['seed']} | `{short(u['file'])}` | `{u['sha256']}` |")
    g = un["unet"]["scratch_as_file"]["0"]
    un_rows.append(f"| `scratch_as_file` (the gate's cell alone) | `unet` | 0 | {g['seed']} | `{short(g['file'])}` | `{g['sha256']}` |")
    draw_rows = [f"| {d} | {', '.join(ids)} |" for d, ids in zip(plan["draws"], plan["draw_ids"][TEST]["5"])]
    kb = plan["known_before"]
    root = short(fd_paths.REAL_ROOT)
    parts = [f"""# Fifth addendum to the protocol: the few-label test with a wider network (E35)

Fixed on {fixed} UTC, before the first training of this experiment. The SHA-256 of this file is taken by the queue when it starts and written into every record; a record made under another text is refused, not pooled. Above this text stand `eval/protocol.md`, the first addendum `eval/few_dev/addendum.md` (SHA-256 `{plan['first_addendum_sha256']}`), the second `eval/few_rate/build/addendum.md` (SHA-256 `{plan['second_addendum_sha256']}`), the third `eval/few_equal/build/addendum.md` (SHA-256 `{plan['third_addendum_sha256']}`) and the fourth `eval/draws/build/addendum.md` (SHA-256 `{plan['fourth_addendum_sha256']}`); where this text differs from them it is said here. Its design is fixed: `eval/e35_design/judge/design.md` (SHA-256 `{plan['design']['sha256']}`), sections 4.1 to 4.14 in the six-hour size, with the coordinator's decisions on its open points (decision D24, section 1.2 below). Sections 1.3, 4, 5, 7, 8 and 9 of this text are sections 4.1, 4.9, 4.10, 4.12, 4.13 and 4.14 of the design WORD FOR WORD; where the design left a choice to a builder, the choice is listed in section 10. Paths that start with `octa/` lie under `{OCTA}/`. A point is 0.01 of Dice. Code: `{root}/code/` (`fd_*.py` are changed copies of the fourth experiment's modules, `fd_guards.py` and `fd_machine.py` byte for byte the first test's; `lg_*.py` are this experiment's; they import the harness in `eval/code/` and change no file of it or of any earlier experiment). Records: `{root}/runs/`. Networks pre-trained here on simulated pictures alone: `{root}/weights/`. Tables: `{root}/results.md`. Log: `{root}/log.md`.

## 1. What is asked, and what had been seen when this was written

The four few-label experiments (`eval/few_dev/` E27, `eval/few_rate/` E27b, `eval/few_equal/` E27c, `eval/draws/` E27d) stand as they are. THIS IS A FURTHER EXPERIMENT with rules of its own. Its records are never pooled with theirs, and its tables stand beside them. Their biggest limit is one small network (118,305 parameters); this experiment asks whether a network of four times the parameters changes the picture.

### 1.1 It was designed after their numbers were seen

What was seen, by whom and when:

- By the judge who wrote the design (4 December 2026, 17:26 to 17:55 UTC), in the design's own words: both earlier designs in full, the scout's facts (`eval/e35_design/scout/facts.md`, SHA-256 `{plan['design']['facts_sha256']}`), `eval/FOR_THE_FINAL_COMPARISON.md` (items 1 to 17), the harness's `train.py` and `models.py`, the cell of E27d, the plan blocks of the addenda of E27c and E27d, THE VALIDATION-PART RECORDS OF E27d, and lines of the answers of E27c and E27d. The design 'was written knowing the validation numbers of E27, E27b, E27c and E27d: a further look at ten validation eyes that four experiments have looked at, not a replication'.
- By the coordinator: the design and the results of the four experiments and of their independent checks; from that decision D24 (1.2).
- By the builder of this stage, between 17:55 UTC and the time above: the design in full, with every number it quotes; `judge/starts.txt` (the six saved networks, their SHA-256 and the losses of their pre-trainings); the first lines of `judge/recompute.json` (the small network at 0.002: its means per draw from scratch and from the four project starts at one, five and twenty labels, the gains per draw and the end losses at one and five); the fourth addendum in full (with its table of what the kinds of starts differ by in the first test at one, five and twenty labels, its table of scores with no label, and the same numbers in its plan block); `FOR_THE_FINAL_COMPARISON.md` with the numbers its items quote; sections 1 and 2 of the scout's facts; the code of E27d and of the harness; the field names (no score) of four earlier validation-part records; the training-side fields (steps, rate, pictures, seed, threshold, the two mean losses) of the two development records of the saved curve networks. NOT opened by anyone at this stage: any file of a test part, `eval/runs`, `eval/results*`; `eval/code/check_protocol.py` was not run.

The numbers that the questions, the arms and the rules were chosen in view of (small network, OCTA-500 validation part, five labels; the plan block repeats them under `known_before`): the gain of the four starts of this project's kind over training from scratch at 0.002 is +0.0140, +0.0231, +0.0261 on the three draws of the labelled images (mean {kb['small_network_gain_mean_and_sd_fast_k5'][0]:.4f}, SD {kb['small_network_gain_mean_and_sd_fast_k5'][1]:.4f}); this project's four starts minus the first curve set is +0.0015 at 0.002 and +0.0165 at 0.0003 (E27c read +0.0136 to +0.0194 at 0.0003 in all four pairings, with one draw of each set); the two draws of this project's set lie at most 0.0016 apart after labels, the two seeds of the curves 0.0024 to 0.0058; training from scratch ends at a loss of 0.23 to 0.27 at 0.002 and of 0.64 to 0.83 at 0.0003; with no label the four small networks of this project's kind score 0.8663, 0.8664 (U) and 0.8714, 0.8715 (N) at their own thresholds. The validation eyes, the draws 0 to 2 of the labelled images, the steps and the rates are the earlier experiments': what this experiment finds is a further look at the same ten eyes, not an independent replication.

### 1.2 The coordinator's decisions on the design's open points (D24)

1. It is run now, in the six-hour size: 360 minutes of jobs. The twelve-hour part of the design's section 5 is NOT part of this experiment and not of this addendum; what would follow is decided as a new experiment when this one is read.
2. The size is four times the parameters (widths 32, 64, 128; 471,617 parameters), with both questions.
3. Draws 3, 4 and 5 of the labelled images may be used: they are new draws by the harness's own rule, all in the training part; one check of the cell's copy changes and the guard file `fd_guards.py` stays byte for byte.
4. The numbers that the judge set stand: 'trained out' as under 0.005 from twice the steps; the gate's limits (0.45 for the end loss of a wide from-scratch cell, 0.31 for the end loss of the first wide pre-training); the seeds 7000 + draw and 20261204; 95 % intervals with the draw as the unit; the floor of 0.010 of the earlier addenda.
5. Left out, as the design says: the earlier simulator of another group, the earlier set of other eyes at the wider size, one and twenty labels, the Giarratano and ROSE-1 tests.
6. No number of this experiment is quoted in a README of the package or of a data set: these are validation-part numbers of prototype sets. They go into the answer and the owner's log, each with 'validation part', the rate and the network size beside it.

### 1.3 The questions (the design's section 4.1, word for word)

{design_section('4.1')}

Words. THE SMALL NETWORK is `unet` (118,305 parameters), THE WIDER NETWORK `unet_w32` (471,617). A KIND is 'this project' (the sets U and N) or 'random curves' (C1 and C2); a kind has two DRAWS (U and N; C1 and C2). A START is a network pre-trained on one set with one seed (`U_s0` ... `C2_s1`), or training from scratch with one of its two initialisations (`scratch`, `scratch_b`). A DRAW OF THE LABELLED IMAGES is one of six choices of the five real images (draw 0 to 5). A CELL is one training on real labels: a network, a start, a variant (rate and steps) and a draw of the labelled images.

## 2. What is trained and scored

### 2.1 The network of each size

`unet`: the harness's own `models.SmallUNet((16, 32, 64))`, 118,305 parameters. `unet_w32`: the same class with the widths 32, 64, 128, `models.SmallUNet((32, 64, 128))`, 471,617 parameters (3.99 times; both counts are 459 c^2 + 50 c + 1). The wider network is added under its name in the experiment's own process (`models.NETWORKS["unet_w32"]`, `fd_core.register_networks`), with a check of the parameter count against the plan block; the harness's file `models.py` is not touched. The small network runs in every cell beside the wider one under the same text and code. The network's name stands in every record and in its name (`larger__<variant>__octa500_3m__<network>__k5__d<draw>__<start>`). One thread, one process at a time. Nothing about depth or another architecture belongs to this experiment.

### 2.2 The test and the guard

One test: OCTA-500 3 mm (`octa500_3m`), Dice against the large-vessel strokes, scored on the validation eyes 10441 to 10450, all ten in their order and nothing else. The TEST parts (OCTA-500 eyes 10451 to 10500, Giarratano regions 31 to 55, the ROSE-1 test folders) are not opened, read, listed or scored by anything here; no record of `eval/runs` and no `eval/results*` is opened; no ROSE image is loaded. The guard is the first test's file `fd_guards.py`, unchanged (SHA-256 `{sha(fd_paths.HERE / 'fd_guards.py')}`, the same in all five experiments), installed in every process that loads PyTorch. No network that saw a real label is written to disk. OCTA-500 is a provisional copy (protocol, section 11); about a fifth of its eyes are diseased.

### 2.3 The simulated sets, the starts, and the pre-trainings to make

| set | what | folder | pictures (training + threshold) | fingerprint (`simset.fingerprint`, label policy `large`) |
|---|---|---|---|---|
{chr(10).join(set_rows)}

Label policy `large` for all four. U and N are the two draws of this project's kind, C1 and C2 the two draws of the random curves. C2 was made by this stage before this text was fixed (`code/lg_make_c2.py`: the harness's `make_null_set.make(sets/null_curves_b, 300, seed=20261204)`, 163 s, no PyTorch); picture i of the curves comes from a generator seeded with [seed, i], and no file of pictures or of large-vessel labels of C2 has the bytes of a file of C1 (300 against 300, by SHA-256; `sets/c2_check.json`). The fingerprints stand in the plan block; a pre-training refuses a set whose fingerprint is another. The development records of the two saved curve networks carry no fingerprint (they are from before the harness wrote one), so that C1 as it lies is the set those two were trained on rests on its folder, its seed in `meta.json` and the harness's own check of its first five pictures.

Seeds of the pre-training: 0 and 1 for every set at both sizes. Eight starts per size: `U_s0, U_s1, N_s0, N_s1, C1_s0, C1_s1, C2_s0, C2_s1`. Their seed 2 is not used.

**Small network, saved by earlier stages and used by SHA-256** (the files their addenda name: U and N as in the fourth addendum, where N is called `null`; C1 as in the third, where it is called `nullcurves` and `nullcurves_t2`). A run refuses a file whose SHA-256 is another.

| start | file | SHA-256 | record for the reading with no label | threshold of that record |
|---|---|---|---|---|
{chr(10).join(saved_rows)}

The record of the two curve networks is the harness's DEVELOPMENT record in `eval/runs_dev`; NEVER the record of that tag in `eval/runs`, which holds test-part scores (the cell refuses a record path inside `eval/runs` without opening it).

**To make** (block P1; the harness's recipe unchanged: 2,000 steps, peak rate 0.002, batch 4, windows of 96 px, the first nine tenths of the sorted pictures to train on and the last tenth for the threshold, the pre-training's seed, one thread): the wider network on all four sets with the seeds 0 and 1 (8), the small network on C2 with the seeds 0 and 1 (2). Route: the harness's `train.run_and_score` with `train.save_record` replaced for the time of the call by a function that keeps the record in memory, and `save_weights` in this experiment's folder (`fd_core.pretrain`, inside `fd_core.harness_call`, as the tree builder's `tt_core.train_one` does it); never `experiments.simulated`, which opens the records of its tag in `eval/runs`. Nothing is written into `eval/runs`, `eval/runs_dev` or `eval/weights`, and nothing is read from `eval/runs`. The threshold comes from the set's own threshold pictures; the pictures scored at the end are the ten validation eyes through the guard and no others (the 140 real training eyes are read in block Z, for a threshold alone). Records `larger__pre__<set>__octa500_3m__<network>__s<seed>.json` in `runs/`, networks of the same name with `.pt` in `weights/`, each with its SHA-256 in its record; these networks have seen simulated pictures only. A cell that starts from one of them refuses a file that is not the one its record names, a record made under another addendum, and a record of another set (by fingerprint), seed or recipe. An eleventh pre-training, the small network on U with seed 0, belongs to the gate (3.2): it is made to be held against the saved network and no cell starts from it (`larger__precheck__U__...`).

### 2.4 Training from scratch and its two initialisations

Two initialisations for every draw of the labelled images, per size:

- `scratch`: the harness's own, under the seed 100 + draw (for the small network on draws 0 to 2 the earlier experiments' run);
- `scratch_b`: an untrained network of that size built under the seed 7000 + draw (`train.set_seed`, `models.build`, the state dict saved; `code/lg_make_untrained.py`, made before this text was fixed), handed in as a start at the variant's rate. It has seen no picture; the seed of the training, and so its windows and augmentations, stay those of the seed 100 + draw (`train.fit` makes its generator from the seed alone, so every arm and both sizes of a draw see the same windows).

| start | network | draw | built under the seed | file | SHA-256 |
|---|---|---|---|---|---|
{chr(10).join(un_rows)}

A run refuses a file whose SHA-256 is another, and a file that is no network of the job's size (by the shapes of its tensors, before any training). Every `scratch_b` file differs from the native initialisation of its draw in all eleven convolutions (the weights of the normalisation start at 1 and 0 under every seed); the gate's file IS the native initialisation of draw 0 (`untrained/manifest.json`; the planted tests build both again).

### 2.5 Labels, draws, rates, steps; what is new and what is a record made again

**k = 5 and no other.** Draws of the labelled images 0 to 5 by the harness's own `datasets.few_label_draw("octa500_3m", 5, d)`; the identifiers stand in the plan block, all of the training part 10301 to 10440 (draws 0 to 2 are those of `eval/splits.json` and of the four earlier experiments; draws 3 to 5 have been used by no experiment):

| draw | eyes |
|---|---|
{chr(10).join(draw_rows)}

Four eyes stand in two draws (10314 in 0 and 3, 10353 in 2 and 5, 10357 in 1 and 3, 10405 in 0 and 2; 26 different of 30): the six draws are not quite independent, and the tables say so.

| variant | rate, every arm | steps | who |
|---|---|---|---|
| `fast` | 0.002 | 600 | every arm |
| `slow` | 0.0003 | 600 | every arm |
| `fastlong` | 0.002 | 1,200 (the harness's schedule over 1,200 steps: warm-up over the first 5 %, cosine to 1 %) | `scratch` only |

Batch 4, windows of 64 px, AdamW (weight decay 1e-4), warm-up and cosine as the harness has them, seed 100 + draw, a fixed number of steps, the last weights, no early stopping, no model selection. The threshold of a run comes from its five trained images by the harness's rule on its own grid (0.05 to 0.95; of the thresholds within 0.002 of the best the one nearest 0.5); every record also holds the reading with the wider grid (0.002 to 0.998). A run from a saved, a made or an untrained network and a run from scratch differ in their starting weights and in nothing else at one rate, size and draw.

**New, and made again.** For the small network on draws 0 to 2 these cells are trainings that E27c or E27d hold and must come out to the last digit: `scratch` (fast, slow), `U_s0, U_s1, N_s0, N_s1` (fast, slow), `C1_s0, C1_s1` (fast, slow): 42 cells. They are made again under this addendum (records of two addenda are not pooled) and each is compared with the earlier record when it is written (`made_again` in the record: 28 fields, among them the threshold, the scores of every validation eye on both grids and the loss of every step; the earlier records are named in the plan block and none lies in `eval/runs`); A DIFFERENCE ENDS THE QUEUE, and the record that differs is kept and says where. New for the small network: the second curve set, `scratch_b`, twice the steps, draws 3 to 5, the counts per threshold. Everything of the wider network is new. So Q2 for the small network is three known set means against one new one: a test of the curves' second draw.

## 3. The blocks, their order, the minutes; the gate, the cut, the queue

### 3.1 Blocks and planned minutes

Planned seconds per job (one process, one thread, nice 5): small cell 46 (E27d's median), with twice the steps 80, small pre-training 240; wider cell 108, with twice the steps 205, wider pre-training 630 (the wider figures are the scout's means per step, 0.150 s at 64 px and 0.285 s at 96 px, the judge's scoring time, 5 s for the start and 8 % for the load). The readings of block Z are planned at 120 s (small) and 360 s (wider), the planted tests with PyTorch at 122 s.

| block | what | trainings | planned min | sum |
|---|---|---|---|---|
{chr(10).join(rows)}

**174 trainings: 11 pre-trainings and 163 on real labels; {minutes(total)} planned minutes (the design's 321.3) of a budget of 360** (11 % in hand). Q1 is complete after A5b, Q2 after S5q. The order is the order of what is kept. Within a block of trainings: draw by draw, the cells of one draw together, the wider and the small network of a cell side by side (the wider first). The three cells of the gate that are cells of A5 are trained once, in the gate, and their planned minutes stand in A5.

**The clock.** The budget counts job seconds. E27d's queue took 1.70 times its job minutes because queues take turns; so about 5.5 hours alone on the machine and up to 10 hours beside another queue.

### 3.2 The gate (block G0) and the stop rules

All on training-side numbers and on records made again, none on a validation score of the wider network. THE QUEUE ENDS and the coordinator is told when:

- a planted test fails (`code/lg_tests.py guards plan queue` before the queue starts; `code/lg_tests_torch.py` as the gate's first job);
- the small `scratch` cell (fast, draw 0) is not E27d's record `{short(plan['gate']['planted_cell_record'])}` (the loss of every step, the threshold, the scores of every validation eye on both grids);
- the same cell from the untrained file built under the seed 100 (`scratch_as_file`) is not that record again (then `scratch_b` would not be the harness's training with other weights);
- the small network pre-trained on U with seed 0 by this experiment's route is not the saved network bit for bit: an entry of its file's archive (the pickled structure, one of the 32 tensors, the version or byte-order entries) has other bytes than the same entry of the saved file (SHA-256 `{plan['gate']['pretraining_check']['sha256']}`); the two files themselves cannot have one SHA-256 (section 10, point 17);
- a wider from-scratch gate cell (`scratch` or `scratch_b`, fast, draw 0) has a loss that is not finite, a ceiling by the record's own check (`output_check`), or a mean loss of its last 50 steps above 0.45 (the small network ends at 0.23 to 0.27 there; an arm that does not train ends at 0.6 to 0.9);
- the wider network's first pre-training (U, seed 0; the first job of block P1) has a loss that is not finite or a mean loss of its last 50 steps above 0.31 (the small network ends at 0.256 on U);
- later: a cell that an earlier experiment holds is not that record again (2.5); a reading of block Z does not give its record's scores again; three jobs in a row fail.

The gate's check is `code/lg_tests.py gate` (no PyTorch; it reads the five records and the one file), the stop rule of the first wide pre-training `code/lg_tests.py pregate`. No rate, step count or recipe is changed inside the experiment: if the gate ends the queue, the result is that sentence.

### 3.3 The cut, fixed here

Budget 360 minutes of jobs: the wall seconds of every process of the queue that loaded PyTorch, whatever its end (`logs/queue_jobs.jsonl`, all calls of the queue, the gate's among them; the checks without PyTorch, the tables, and a job that found the machine busy and loaded nothing are not counted). Before the first job of a block the planned minutes of its jobs that have no record are added to the minutes spent; over the budget, that block and every later one are NOT run. Nothing is run in another order, nothing is added. A reading needs three whole draws at both sizes, and the number of draws stands beside every number. Nothing is said by this experiment about what was not run.

### 3.4 The queue

`code/lg_queue.py`, E27d's `dr_queue.py` with this plan: one job at a time at nice 5, one thread, 6 GB of address space; a job starts only while no other process on the machine has PyTorch loaded; it kills nothing that is not its own and LEAVES THE WEIGHT OF ITS SCHEDULING GROUP ALONE (item 16 of `FOR_THE_FINAL_COMPARISON.md`; E27d's queue wrote into `/proc/self/autogroup`, this one does not). A time limit per kind of job: 600 s for a cell, 1,200 s for a cell with twice the steps, 1,800 s for a pre-training, 1,200 s for the readings of one network size, 900 s for the planted tests; a job that passes its limit is ended and counts as failed. It is resumable (a record that is there is not made again; a job that was cut is run again from its start and gives the same record), and never runs as two copies. **No second thread and no second process.** A file `STOP` in the folder ends it after its running job, `PAUSE` holds it.

## 4. The rules of reading (the design's section 4.9, word for word)

{design_section('4.9')}

## 5. What is kept (the design's section 4.10, word for word)

{design_section('4.10')}

In the record these are `counts` (`thresholds`: the 103 thresholds; `scored`: per validation eye its pixels, its labelled pixels and, per threshold, the pixels marked and the pixels both mark; `trained`: the same for the five trained images; `check`: what the counts gave when they were held against the record), `net`, `net_channels`, `parameters`, `initialisation` (kind, seed, SHA-256 of the file), `init_weights`, `losses`, `loss_not_finite`, `s_per_step`, `load_average_at_start`, `load_average_at_end`, `made_again`. A record is not written unless its counts give the harness's own numbers again: the Dice of every validation eye at the chosen threshold on both grids, and the harness's choice of the threshold with its score on the trained images on both grids.

## 6. The cell's copy and the planted tests (the design's section 4.11)

The code is a copy of `eval/draws/build/code` with the seven declared changes of the design: (1) the network is a field of the job and of the plan (`nets`), registered by name with its parameter count; (2) record names hold the network; (3) the check 'draws 0 to 2' becomes 'the draws and identifiers of the plan block', each still held against `datasets.few_label_draw` and, by the guard, against the training part; (4) the variant `fastlong` (steps factor 2, `scratch` only) and its check; (5) a start of the kind 'untrained' (file, SHA-256, seed, no set, no record); (6) the counts per threshold; (7) the pre-training job and its stop rule. The guard is not changed. Every change is in `log.md` with a diff against E27d's file (`logs/diff_*.txt`); what else differs is said there too (the queue's time limits and its scheduling group; the comparison of the cells made again; block Z's second reading).

Planted tests, each written down with its result in `tests_out/results.json` and `log.md`: the guard refuses a test part, a validation eye in training (also with the new draws) and a moved split; cells, draws, variants, starts, networks and pre-trainings that the plan does not have are refused; a record of another addendum is refused; a start file of another size is refused by its shape; every saved network and every untrained file that is used loads and has the SHA-256 of this text; C2 shares no picture with C1; each `scratch_b` file differs from the native initialisation of its draw; the kept counts give the harness's own two readings again on made-up outputs; the plan has the counts and minutes of section 3.1; the cut rule cuts whole blocks from the end on made-up minutes; in the real folder every job of the plan passes the strict checks of the cell, and the gate's five trainings run up to the harness's first training step and are stopped there (`code/lg_tests_strict.py`: nothing trained, nothing written); the table maker gives the words of section 4 on made-up records with a known truth (`code/lg_tests_tables.py`).

## 7. What it should resolve (the design's section 4.12, word for word; from the small network, known before)

{design_section('4.12')}

## 8. The items of `FOR_THE_FINAL_COMPARISON.md` (the design's section 4.13, word for word)

{design_section('4.13')}

## 9. What it cannot say (the design's section 4.14, word for word)

{design_section('4.14')}

Beside these: it was designed after four experiments on the same ten validation eyes were seen (1.1); and whatever it shows is to be confirmed once, on the test parts, with rules fixed first.

## 10. Where the design left a choice to the builder

Each of these is a choice of the builder of this stage, made before any training and listed for the reader who checks the stage. None adds an arm, a cell, a draw, a rate or a rule.

1. **Block Z as two jobs** (one per network size, eight readings each; planned 120 s and 360 s = the design's 8.0 minutes; limit 1,200 s). The design gives the block and its minutes, not its jobs.
2. **The threshold 'from the 140 real training eyes'** (R5's second reading) is taken as the tree experiment took its reading 2: the harness's own `choose_threshold` on the 140 training eyes with the grid widened by this cell's twelve thresholds (0.002 to 0.998); no validation eye has a say in it.
3. **A network that this experiment pre-trains is read with no label against its own pre-training record** (its threshold, and the demand that the file gives that record's ten scores again), as the saved networks are read against theirs.
4. **A time limit of 1,200 s for a cell with twice the steps** (the design says 600 s for a cell; a wider cell with 1,200 steps is planned at 205 s and a shared machine has run jobs at twice their plan and more). A limit ends a job that hangs; it changes no number.
5. **The cut on a restart inside a block**: when a call of the queue comes back into a block that it left unfinished, the same sum is formed for the jobs of the block that have no record, and the rest of the block is not run if it is over the budget. The design's words ('its jobs that have no record') are read so.
6. **What counts as spent**: every line of the queue's job log but the tables, the checks without PyTorch and a job that found the machine busy before it loaded PyTorch (E27d's queue counted those waits; the design counts 'every process of the queue that loaded PyTorch').
7. **The planted tests with PyTorch are planned at 122 s**, which with the gate's pre-training (240 s) and its one cell of its own (46 s) is the design's 6.8 minutes for G0.
8. **'Each run's best threshold'** (the mark OTHER WORD AT EACH RUN'S BEST THRESHOLD, and 'what each run loses to' its threshold): the threshold of the 103 kept thresholds at which the run's mean Dice over the ten validation eyes is highest. It is read on the scored eyes themselves, so it is a bound and a mark, never a reading; no word is formed from it.
9. **THIN and NEAR** are formed for the words of R1, R2, R3, R4 and R6 by computing the rule ten times, each time with every score taken over the nine other validation eyes (the threshold of a run comes from its five trained images and does not move); they are formed in the same way for the word on D(wider) - D(small) of R4. For R5 no mark is formed: the range of 'the lowest of this project's four minus the highest of the curves' four' without one validation eye is printed (at the networks' own thresholds). **OTHER WORD ON THE WIDER GRID** is the same rule with every score read at the threshold of the wider grid.
10. **Details of the rules where the words leave more than one reading**: in R1 and R2 a draw counts when every cell that the number needs is there at BOTH sizes (the design: 'a draw with a missing cell does not count for either size'), n is the number of such draws and t that of n; G2 is formed with P(n, fast, d). In R3 'the two differences seed by seed' are the means over the draws of the labelled images of S(second draw, seed s) - S(first draw, seed s) for s = 0 and 1. In R4 'the smallest of them' is the smallest of the four across in absolute value; 'with seed 0 alone' is D formed from the four starts of seed 0 (one per set), and likewise seed 1; D(wider) - D(small) is 'larger than each of the four differences inside a kind' in absolute values, and the word is 'larger' where D(wider) - D(small) is above zero and 'smaller' where it is below, D being this project's kind minus the curves'. In R5 'stands apart' is asked of each size by itself, and the two readings of 'scores higher / lower' must have one sign. Every interval over three draws uses t = 4.303.
11. **The made-again comparison uses 28 fields** of the record (the design names per-image Dice and the loss of every step; the others are numbers of the same training: threshold, score on the trained images, both mean losses, the wider grid's reading, the output check, the identifiers).
12. **The harness's `simset.py` is added to the files whose SHA-256 every record carries** (a pre-training reads its set through it).
13. **Where a rule of section 4 names a word for one outcome only**, the other outcome is worded as the rules of evidence of the project ask ('no difference shown', never 'does not'): in R5, 'not shown to stand apart from random curves with no label at that size', with both gaps beside it; for D(wider) - D(small) of R4, 'no change of the difference between the kinds shown with the wider network at that rate', with the largest of its half width, 0.010 and the four differences inside a kind beside it. Where fewer than three whole draws have the cells a number needs, the tables say 'not read' and which draws are whole.
14. **The planted tests with PyTorch are the gate's first job, and a job that has its record is not run again**: where they hold on the code and the addendum as they lie (the builder ran them under this text), the gate does not run them a second time; a change to any file of the code makes them run again. What the builder ran by hand (about two minutes of processes with PyTorch loaded, nothing trained) was no process of the queue and is not counted in the budget.
15. **The gate is the queue's first block.** `lg_queue.py --gate` runs block G0 alone and ends; the whole queue runs the jobs of G0 that have no record before anything else, and nothing after G0 unless the gate's check holds on the code and the addendum as they lie.
16. **Not copied from E27d's folder**: its table maker, its second computation, its answer and recount scripts (`dr_tables.py`, `dr_check.py`, `dr_answer.py`, `dr_finish.py`, `dr_recount*.py`, `dr_tests_tables.py`, `fd_tables.py`) and its start script: they compute E27d's rules, which are not this experiment's. This experiment's table maker is `code/lg_tables.py`; it writes its own SHA-256 into its output. The second computation by separate code is the work of the stage that reads the records.
17. **The gate holds the saved NETWORK, not the SHA-256 of the saved file.** The design's stop rule reads 'is not the saved file (SHA-256 930f7e7f…)'. `torch.save` writes the name of the file, without its ending, as the folder of every entry of the archive that it makes, so a network written as `larger__precheck__U__octa500_3m__unet__s0.pt` cannot have the SHA-256 of `tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt`, whatever its weights. The reader of this stage tried it before this text was fixed: the saved network, loaded and saved again under the gate's file name, has another SHA-256 (`7eccc42a…`) and the same 38 entries. The gate's check (`lg_tests.archive_entries`) therefore holds every entry of the archive, without that folder name, against the same entry of the saved file, byte for byte; a network with one weight moved by one step of float32 is refused (two planted checks in the section `weights`). This corrects a rule that no file of another name could have met; it widens nothing: a network that differs from the saved one in any bit of any tensor ends the queue as before.

## 11. What was known, and what was run, before this text was fixed

- Known: everything in section 1 and the design.
- Run by this stage before the text was fixed: NO TRAINING of any kind, no timing run, no pilot. Without PyTorch: the making and the check of the second curve set (`code/lg_make_c2.py`); this file's generator (`code/lg_make_addendum.py`: the draws, the fingerprints of the four sets, the SHA-256 of the files); listings of field names of four earlier validation-part records and of the training-side fields of the two development records of the curve networks. With PyTorch loaded and nothing trained: `code/lg_make_untrained.py` (thirteen untrained networks built under their seeds and saved; no picture opened); and the planted tests of the next point, against earlier copies of this text (five, written between 18:22 and 18:38 UTC to try the code against its plan block and to correct the text; `log.md` names each by its SHA-256 with the tests that ran under it; no training has run under any, and this text replaces them). Two of those tests read real pictures through the guard and train on none: the refusals of `lg_tests_torch.py` load the training and the validation part, as E27d's did, and ONE of them runs the saved small network `C1_s0` over the ten validation eyes to show that the reading is refused against the record of `C1_s1` (the scores are held against that record inside the function; none was printed or kept); `lg_tests_strict.py` loads the five images of draw 0 and the validation part for the gate's jobs and stops each job at the harness's first training step. No score of a validation eye was printed or kept by any of this.
- Run by the independent reader of this stage before this text was fixed (`larger/preflight/`, 4 December 2026, 18:43 to 19:05 UTC), in a copy of the code: the planted tests without PyTorch; `lg_tests_torch.py` and `lg_tests_strict.py` (PyTorch loaded, NOTHING TRAINED; they read the real TRAINING and VALIDATION pictures through the guard as the builder's runs did, and one of them runs the saved network `C1_s0` over the ten validation eyes for a refusal; no score of a validation eye was printed or kept); the saved small network `U_s0` loaded and saved again under two file names (no picture); the gate's check on made-up records. The text that this one replaces (SHA-256 `0c179ff333b52a3e059f7c7611a88f6d58252c3776559f4eff3515782a502a18`, fixed at 18:40 UTC) differs from it in the wording of the gate's third stop rule (sections 2.3, 3.1 and 3.2, and section 10, point 17) and in this point; no training ran under it.
- Run after the text was fixed and before any training, the PLANTED TESTS of this copy of the code: `lg_tests.py guards plan queue` (no PyTorch), `lg_tests_tables.py` (no PyTorch, made-up records), `lg_tests_torch.py` and `lg_tests_strict.py` (PyTorch loaded, `train.fit` replaced by a function that raises: no training; they read real TRAINING and VALIDATION pictures through the guard, as said above, and train on none; nothing is written into `runs/` or `weights/`). Their results are in `tests_out/results.json` and in `log.md`.
- NOT run by the builder: the gate (its five trainings, among them the first trainings of this experiment on real images) and everything after it. The gate is run by a colleague after an independent reader has seen this text: `code/lg_gate.sh`; the whole queue: `code/lg_start.sh`.

## 12. The plan block

The queue (`code/lg_queue.py`), the functions that run a job (`code/fd_core.py`) and the table maker (`code/lg_tables.py`) take the jobs, their order and every number below from this block and from nowhere else. Start of the gate alone, and of the whole queue (each detached, in a session of its own, with its own log; `bash code/lg_gate.sh` and `bash code/lg_start.sh` look for notes from the coordinator, run the planted tests without PyTorch and then one of these two lines; the second does not start before the gate holds):

    cd {fd_paths.REAL_ROOT}
    setsid nohup {fd_paths.PY} -I -B code/lg_queue.py --gate >> logs/queue.out 2>&1 < /dev/null &
    setsid nohup {fd_paths.PY} -I -B code/lg_queue.py >> logs/queue.out 2>&1 < /dev/null &

(`--dry-run` lists the jobs, the blocks and their minutes; a file `STOP` in the folder ends the queue after its running job, `PAUSE` holds it; started again it goes on from its records; a second copy is refused.) `known_before` repeats, for the tables, numbers that were known when this text was fixed (section 1.1); nothing of it is a result of this experiment.

{fd_plan.BEGIN}
```json
{json.dumps(plan, indent=1)}
```
{fd_plan.END}
"""]
    return "".join(parts)


def main() -> int:
    target = fd_paths.REAL_ROOT / "addendum.md"
    rewrite = "--rewrite" in sys.argv[1:]
    records = list((fd_paths.REAL_ROOT / "runs").glob("*.json")) if (fd_paths.REAL_ROOT / "runs").exists() else []
    if target.exists() and not rewrite:
        print(f"NOT WRITTEN: {target} is there (SHA-256 {sha(target)}); --rewrite writes it again while no record exists")
        return 2
    if target.exists() and records:
        print(f"REFUSED: {len(records)} records lie in runs/: an addendum is never changed after a training has run under it")
        return 2
    plan = build_plan()
    fixed = time.strftime("%d %B %Y, %H:%M", time.gmtime())
    text = text_of(plan, fixed)
    fd_plan.parse(text)  # the block must be a plan this code reads
    if target.exists():
        os.chmod(target, 0o644)
    target.write_text(text)
    os.chmod(target, 0o444)
    print(f"wrote {target}: {len(text)} characters, SHA-256 {sha(target)}, fixed {fixed} UTC")
    return 0


if __name__ == "__main__":
    sys.exit(main())

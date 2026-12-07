"""E35, the checker: every record held against the plan block of the addendum, by code of my own.
Standard library only (hashlib, json).  Reads; writes one JSON of its findings."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

EVAL = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval")
BUILD = EVAL / "larger/build"
RUNS = BUILD / "runs"
ADD = BUILD / "addendum.md"
FIRST_TRAINING_NOT_BEFORE = "2026-12-04 19:07:32"  # the addendum's file time


def sha(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


text = ADD.read_text()
plan = json.loads(text.split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().removeprefix("```json").rsplit("```", 1)[0])
ASHA = sha(ADD)
problems: list[str] = []
notes: dict = {"addendum_sha256": ASHA}


def bad(msg: str) -> None:
    problems.append(msg)


# ---- the names the plan asks for, formed here block by block
want: dict[str, dict] = {}
T = "octa500_3m"
for b in plan["blocks"]:
    kind = b.get("kind", "few")
    if kind == "gate":
        for j in b["jobs"]:
            if j["kind"] == "few":
                want[f"larger__{j['variant']}__{T}__{j['net']}__k5__d{j['draw']}__{j['init']}"] = {"kind": "few", "variant": j["variant"], "net": j["net"], "draw": j["draw"], "init": j["init"], "block": b["group"]}
            else:
                want[f"larger__precheck__{j['set']}__{T}__{j['net']}__s{j['seed']}"] = {"kind": "pre", "set": j["set"], "seed": j["seed"], "net": j["net"], "check": True, "block": b["group"]}
    elif kind == "pre":
        for s, seed, net in b["jobs"]:
            want[f"larger__pre__{s}__{T}__{net}__s{seed}"] = {"kind": "pre", "set": s, "seed": seed, "net": net, "check": False, "block": b["group"]}
    elif kind == "zero":
        for net in b["nets"]:
            for i in b["inits"]:
                want[f"larger__zero__{T}__{net}__{i}"] = {"kind": "zero", "net": net, "init": i, "block": b["group"]}
    else:
        for d in b["draws"]:
            for v, i in b["cells"]:
                for net in b["nets"]:
                    name = f"larger__{v}__{T}__{net}__k5__d{d}__{i}"
                    if name in want:
                        want[name]["also_in"] = b["group"]
                    else:
                        want[name] = {"kind": "few", "variant": v, "net": net, "draw": d, "init": i, "block": b["group"]}
have = {p.stem: p for p in RUNS.iterdir()}
notes["files_in_runs"] = len(have)
notes["names_of_the_plan"] = len(want)
notes["missing"] = sorted(set(want) - set(have))
notes["not_of_the_plan"] = sorted(set(have) - set(want))
notes["not_json"] = sorted(p.name for p in RUNS.iterdir() if p.suffix != ".json")
if notes["missing"] or notes["not_of_the_plan"] or notes["not_json"]:
    bad("the files of runs/ are not exactly the records of the plan")
notes["counts"] = {k: sum(1 for w in want.values() if w["kind"] == k) for k in ("few", "pre", "zero")}

# ---- the code hashes: one set, equal to the files as they lie
code_now = {"larger": {f: sha(BUILD / "code" / f) for f in ("fd_core.py", "fd_guards.py", "fd_plan.py", "fd_paths.py", "fd_machine.py", "fd_run_one.py", "lg_counts.py")},
            "harness": {f: sha(EVAL / "code" / f) for f in ("train.py", "datasets.py", "metrics.py", "models.py", "experiments.py", "paths.py", "simset.py")}}
notes["fd_guards_sha256"] = code_now["larger"]["fd_guards.py"]
notes["lg_tables_sha256"] = sha(BUILD / "code" / "lg_tables.py")

TRAIN = [str(i) for i in range(10301, 10441)]
VAL = [str(i) for i in range(10441, 10451)]
TESTPART = {str(i) for i in range(10451, 10501)}
PARAMS = {n: plan["nets"][n]["parameters"] for n in plan["nets"]}
RATE = {"fast": 0.002, "fastlong": 0.002, "slow": 0.0003}
FACTOR = {"fast": 1, "fastlong": 2, "slow": 1}
file_hashes: dict[str, str] = {}


def hash_of(path: str) -> str:
    if path not in file_hashes:
        file_hashes[path] = sha(Path(path))
    return file_hashes[path]


recs = {n: json.loads(have[n].read_text()) for n in want if n in have}
labelled: dict[str, set] = {}
pixels: dict[str, set] = {}
starts_seen = []
made_again = {"expected": 0, "equal": 0, "none_where_new": 0, "own_comparison_equal": 0, "own_comparison_values": 0}
ceilings, at_end_of_grid, not_finite = [], [], []
earliest, latest = None, None
for name, w in sorted(want.items()):
    if name not in recs:
        continue
    r = recs[name]
    if r.get("name") != name:
        bad(f"{name}: the record names itself {r.get('name')}")
    if r.get("addendum_sha256") != ASHA:
        bad(f"{name}: addendum {r.get('addendum_sha256')}")
    if r.get("code_sha256") != code_now:
        bad(f"{name}: its code hashes are not those of the files as they lie")
    if r.get("net") != w["net"] or r.get("parameters") != PARAMS[w["net"]] or r.get("net_channels") != plan["nets"][w["net"]]["channels"]:
        bad(f"{name}: network or parameter count")
    if r.get("threads") != 1 or r.get("strict") is not True or r.get("data_source") != "real" or r.get("test_set") != T or r.get("primary") != "dice":
        bad(f"{name}: threads, strict, data source, test or score")
    if r.get("scored_ids") != VAL or [p["sid"] for p in r["per_image"]] != VAL or [p["sid"] for p in r["counts"]["scored"]] != VAL or [p["sid"] for p in r["output_check"]["per_image"]] != VAL or r.get("n_test") != 10:
        bad(f"{name}: the scored images are not the ten validation eyes in order")
    if set(json.dumps(r.get("scored_ids")).replace('"', " ").replace(",", " ").split()) & TESTPART:
        bad(f"{name}: a test identifier among the scored")
    for p in r["counts"]["scored"]:
        labelled.setdefault(p["sid"], set()).add(p["labelled"])
        pixels.setdefault(p["sid"], set()).add(p["pixels"])
    for key in ("started_utc", "written_utc"):
        if not (FIRST_TRAINING_NOT_BEFORE < r[key]):
            bad(f"{name}: {key} {r[key]} is not after the addendum was fixed")
    earliest = min(earliest or r["started_utc"], r["started_utc"])
    latest = max(latest or r["written_utc"], r["written_utc"])
    if r["output_check"]["ceiling"]:
        ceilings.append(name)
    if r.get("threshold_at_end_of_grid"):
        at_end_of_grid.append(name)
    if w["kind"] == "few":
        d, v, init = w["draw"], w["variant"], w["init"]
        ids = plan["draw_ids"][T]["5"][d]
        ok = (r.get("stage") == "few_labels_larger" and r.get("variant") == v and r.get("draw") == d and r.get("k") == 5 and r.get("init") == init
              and r.get("train_ids") == ids and r.get("trained_on") == ids and [p["sid"] for p in r["counts"]["trained"]] == ids
              and r.get("n_train") == 5 and r.get("n_select") == 5 and set(ids) <= set(TRAIN) and not (set(ids) & (set(VAL) | TESTPART))
              and r.get("steps") == 600 * FACTOR[v] and r.get("steps_factor") == FACTOR[v] and r.get("lr") == RATE[v] and r.get("seed") == 100 + d
              and r.get("batch") == 4 and r.get("crop") == 64 and len(r["losses"]) == r["steps"] and r.get("loss_not_finite") is False
              and all(isinstance(x, float) and x == x and abs(x) < 1e6 for x in r["losses"]) and r.get("fine_tuned_weights_kept") is False
              and [p["sid"] for p in r["wider_grid"]["per_image"]] == VAL and r.get("select_on") == "the k training images")
        if not ok:
            bad(f"{name}: a field of the cell is not the plan's")
        if r.get("loss_not_finite"):
            not_finite.append(name)
        for p in r["counts"]["trained"]:
            labelled.setdefault("trained " + p["sid"], set()).add(p["labelled"])
        how, iw = r["initialisation"], r["init_weights"]
        if init == "scratch":
            if not (how == {"kind": "the harness's own initialisation", "seed": 100 + d, "file_sha256": None} and iw is None):
                bad(f"{name}: scratch is not the harness's own initialisation")
            start_file = None
        elif init in ("scratch_b", "scratch_as_file"):
            u = plan["untrained"][w["net"]][init][str(d)]
            if not (how["seed"] == u["seed"] and how["file_sha256"] == u["sha256"] and iw["file"] == u["file"] and iw["sha256"] == u["sha256"] and hash_of(u["file"]) == u["sha256"]
                    and u["seed"] == (7000 + d if init == "scratch_b" else 100)):
                bad(f"{name}: the untrained file is not the plan's")
            start_file = u["file"]
        else:
            st = plan["starts"][T][w["net"]][init]
            if st["origin"] == "saved":
                if not (iw["file"] == st["file"] and iw["sha256"] == st["sha256"] == how["file_sha256"] and hash_of(st["file"]) == st["sha256"] and iw["set"] == st["set"] and iw["pretraining_seed"] == st["seed"] == how["seed"]):
                    bad(f"{name}: the saved start is not the plan's file")
                start_file = st["file"]
            else:
                pre = f"larger__pre__{st['set']}__{T}__{w['net']}__s{st['seed']}"
                pr = recs[pre]
                f = str(BUILD / "weights" / f"{pre}.pt")
                if not (iw["file"] == f and iw["sha256"] == pr["weights"]["sha256"] == how["file_sha256"] and hash_of(f) == iw["sha256"] and iw["record"] == str(have[pre]) and iw["set"] == st["set"]
                        and iw["pretraining_seed"] == st["seed"] == how["seed"] and pr["written_utc"] < r["started_utc"]):
                    bad(f"{name}: the start made by this experiment is not the network of its pre-training record")
                start_file = f
        starts_seen.append((w["net"], init, d, v, start_file))
        # made again
        m = plan["made_again"]
        expect = w["net"] == m["net"] and d in m["draws"] and v in m["variants"] and init in m["records"][T]
        ma = r.get("made_again")
        if expect:
            made_again["expected"] += 1
            spec = m["records"][T][init]
            old_path = Path(spec["folder"]) / (spec["name"].format(variant=v, draw=d) + ".json")
            if EVAL / "runs" in old_path.parents:
                bad(f"{name}: the earlier record lies in eval/runs")
                continue
            if not (ma and ma.get("found") and ma.get("equal") and ma.get("differ") == [] and ma.get("record") == str(old_path)):
                bad(f"{name}: made_again does not say equal")
            else:
                made_again["equal"] += 1
            old = json.loads(old_path.read_text())
            mine = 0
            same = (old["threshold"] == r["threshold"] and old["losses"] == r["losses"] and old["per_image"] == r["per_image"] and old["wider_grid"] == r["wider_grid"]
                    and old["select_score"] == r["select_score"] and old["train_ids"] == r["train_ids"] and old["scored_ids"] == r["scored_ids"] and old["seed"] == r["seed"]
                    and old["lr"] == r["lr"] and old["steps"] == r["steps"] and old["summary"] == r["summary"] and old["loss_last"] == r["loss_last"])
            mine = 1 + len(r["losses"]) + 13 * 10 * 2 + 5
            made_again["own_comparison_values"] += mine
            if same:
                made_again["own_comparison_equal"] += 1
            else:
                bad(f"{name}: not the earlier record {old_path.name} in my own comparison")
        else:
            if ma is not None:
                bad(f"{name}: made_again is set for a cell that is new")
            else:
                made_again["none_where_new"] += 1
    elif w["kind"] == "pre":
        s = plan["sim_sets"][w["set"]]
        f = BUILD / "weights" / f"{name}.pt"
        ok = (r.get("stage") == "pretraining_larger" and r.get("steps") == 2000 and r.get("lr") == 0.002 and r.get("crop") == 96 and r.get("batch") == 4 and r.get("seed") == w["seed"]
              and r.get("n_train") == s["n_train"] and r.get("n_select") == s["n_select"] and r.get("sim_fingerprint") == s["fingerprint"] and r.get("sim_folder") == s["folder"]
              and r.get("sim_set") == w["set"] and r.get("sim_policy") == "large" and r.get("trained_on") == "simulated pictures only" and r.get("train_ids") == []
              and r.get("check_only") is w["check"] and len(r["losses"]) == 2000 and r.get("loss_not_finite") is False and r["weights"]["file"] == str(f) and hash_of(str(f)) == r["weights"]["sha256"]
              and r.get("warnings") == ([] if s["kind"] == "project" else ["device of the set is generic, of the test set optovue_rtvue_xr", "slab of the set is svc, of the test set inner_retina"]))
        if not ok:
            bad(f"{name}: a field of the pre-training is not the plan's")
    else:
        st = plan["starts"][T][w["net"]][w["init"]]
        p = r["pretraining"]
        ok = (r.get("stage") == "zero_shot_larger" and r.get("init") == w["init"] and r.get("steps") == 0 and r.get("train_ids") == [] and r.get("trained_on") == []
              and r.get("threshold_part_ids") == TRAIN and p["steps"] == 2000 and p["lr"] == 0.002 and p["seed"] == st["seed"] and p["crop"] == 96 and p["batch"] == 4
              and p["n_train"] == plan["sim_sets"][st["set"]]["n_train"] and p["n_select"] == plan["sim_sets"][st["set"]]["n_select"]
              and r["largest_difference_to_that_record"] <= 1e-9 and [q["sid"] for q in r["reading_2"]["per_image"]] == VAL and r.get("fine_tuned_weights_kept") is False)
        if st["origin"] == "saved":
            ok = ok and r["init_weights"]["sha256"] == st["sha256"] and hash_of(st["file"]) == st["sha256"] and r["threshold"] == st["zero_threshold"] and r["weights_from_run"] == st["record"]
        else:
            pre = f"larger__pre__{st['set']}__{T}__{w['net']}__s{st['seed']}"
            ok = ok and r["init_weights"]["sha256"] == recs[pre]["weights"]["sha256"] and r["threshold"] == recs[pre]["threshold"] and r["weights_from_run"] == str(have[pre])
            ok = ok and [q["dice"] for q in r["per_image"]] == [q["dice"] for q in recs[pre]["per_image"]]
        notes.setdefault("zero_pretraining", {})[name] = {"steps": p["steps"], "lr": p["lr"], "seed": p["seed"], "crop": p["crop"], "batch": p["batch"], "n_train": p["n_train"], "n_select": p["n_select"],
                                                         "fingerprint": p.get("sim_fingerprint"), "threads": p.get("threads"), "loss_last": p.get("loss_last"), "torch": p.get("torch"),
                                                         "difference_to_its_record": r["largest_difference_to_that_record"], "form": r["weights_memory_format"][:13]}
        if not ok:
            bad(f"{name}: a field of the reading with no label is not the plan's")

notes["earliest_started_utc"], notes["latest_written_utc"] = earliest, latest
notes["labelled_pixels_one_number_per_picture"] = all(len(v) == 1 for v in labelled.values()) and all(len(v) == 1 for v in pixels.values())
notes["pictures_with_counts"] = len(labelled)
notes["labelled_share_of_the_ten_validation_eyes"] = sum(next(iter(labelled[s])) for s in VAL) / sum(next(iter(pixels[s])) for s in VAL)
notes["made_again"] = made_again
notes["ceilings"] = ceilings
notes["threshold_at_end_of_grid"] = at_end_of_grid
notes["loss_not_finite"] = not_finite
notes["files_hashed_again"] = len(file_hashes)
# the gate's network against the saved one: the SHA-256 differ by the folder name inside the archive; the plan says so
notes["precheck_sha256"] = recs[f"larger__precheck__U__{T}__unet__s0"]["weights"]["sha256"]
# within a cell: for every (net, variant, draw) the arms share seed, steps, rate, images, windows; only the start differs
groups: dict = {}
for name, w in want.items():
    if w["kind"] != "few":
        continue
    r = recs[name]
    key = (w["net"], w["variant"], w["draw"])
    sig = (r["seed"], r["steps"], r["lr"], r["batch"], r["crop"], tuple(r["train_ids"]), tuple(r["scored_ids"]), r["threads"], json.dumps(r["code_sha256"], sort_keys=True), r["n_train"], r["n_select"])
    groups.setdefault(key, set()).add(sig)
notes["cells_of_one_network_variant_draw_share_everything_but_the_start"] = all(len(v) == 1 for v in groups.values())
notes["groups"] = len(groups)
# across the sizes: the same seed, images, steps and rate for a (variant, draw)
across: dict = {}
for name, w in want.items():
    if w["kind"] != "few":
        continue
    r = recs[name]
    across.setdefault((w["variant"], w["draw"]), set()).add((r["seed"], r["steps"], r["lr"], tuple(r["train_ids"])))
notes["both_sizes_share_seed_steps_rate_images"] = all(len(v) == 1 for v in across.values())
# every start: the SHA-256 of its file, one per (net, start[, draw])
by_start: dict = {}
for net, init, d, v, f in starts_seen:
    if f is not None:
        by_start.setdefault((net, init if not init.startswith("scratch") else f"{init} d{d}"), set()).add(file_hashes[f])
notes["one_file_per_start"] = all(len(v) == 1 for v in by_start.values())
notes["distinct_start_files"] = len({next(iter(v)) for v in by_start.values()})
notes["starts"] = len(by_start)
notes["problems"] = problems
json.dump(notes, open(sys.argv[1], "w"), indent=1)
for k, v in notes.items():
    if k not in ("zero_pretraining",):
        print(k, ":", v if not isinstance(v, list) or len(v) < 12 else f"{len(v)} entries")
print()
for k, v in notes["zero_pretraining"].items():
    print(k, v)

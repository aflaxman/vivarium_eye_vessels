"""A SECOND COMPUTATION of the tables of the third few-label experiment, with code of its own, and an audit of the records.

    python -I -B fe_check.py            writes ../check.json and prints what agrees and what does not

Nothing is imported from fe_tables.py or from the first test's fd_tables.py: the records are read again from runs/,
the plan block is cut out of the addendum by hand, and every rule of the addendum's section 4 is written out a second
time below (mean and spread, the rule of a cell on both grids, the range without one image and the two marks, two
trainings, both rates, the pairs, carried, the column chosen on the k images, the two parts of the unequal
difference). The result is held against results.json number for number. No PyTorch.
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT.parent.parent
TOL = 1e-12


def avg(x):
    return sum(x) / len(x)


def spread(x):
    m = avg(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def grid_rule(x, floor):
    m, s = avg(x), spread(x)
    if (min(x) > 0 or max(x) < 0) and abs(m) > s and abs(m) >= floor:
        return "up" if m > 0 else "down"
    return "nothing"


def cell_rule(d, dw, floor):
    if len(d) < 3:
        return "incomplete"
    first = grid_rule(d, floor)
    if first == "nothing":
        return "nothing"
    return first if grid_rule(dw, floor) == first else "nothing"


def together(readings):
    if not readings or "incomplete" in readings:
        return "incomplete"
    return readings[0] if len(set(readings)) == 1 else "differ"


def over_rates(fast, slow, up, down):
    if "incomplete" in (fast, slow):
        return "incomplete"
    if "differ" in (fast, slow):
        return "it depends on the training"
    if fast != slow:
        return "it depends on the rate"
    return {"up": up, "down": down}.get(fast, "no difference shown")


def over_k(words):
    ups, downs = words.count("up"), words.count("down")
    if ups >= 2 and not downs:
        return "carried, up"
    if downs >= 2 and not ups:
        return "carried, down"
    if ups and downs:
        return "no: the direction changes with k"
    return "at one k only" if ups or downs else "nothing"


def main() -> int:
    text = (ROOT / "addendum.md").read_text()
    sha = hashlib.sha256((ROOT / "addendum.md").read_bytes()).hexdigest()
    plan = json.loads(text.split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().removeprefix("```json").removesuffix("```"))
    res = json.loads((ROOT / "results.json").read_text())
    recs, zeros, audit = {}, {}, {"files": 0, "faults": []}
    fixed = os.stat(ROOT / "addendum.md").st_mtime
    versions = set()
    spans = []
    for path in sorted(glob.glob(str(ROOT / "runs" / "*.json"))):
        r = json.loads(Path(path).read_text())
        audit["files"] += 1
        nm = Path(path).stem
        fault = lambda why: audit["faults"].append(f"{nm}: {why}")  # noqa: E731
        if r.get("addendum_sha256") != sha:
            fault("another addendum")
            continue
        versions.add(json.dumps(r["code_sha256"], sort_keys=True))
        if r["name"] != nm:
            fault("its name is not its file's")
        if r["scored_ids"] != plan["scored_ids"][r["test_set"]] or [x["sid"] for x in r["per_image"]] != plan["scored_ids"][r["test_set"]]:
            fault("the scored images are not the validation part")
        if r.get("fine_tuned_weights_kept") is not False:
            fault("a network was kept")
        import calendar
        import time as _t
        t_start = calendar.timegm(_t.strptime(r["started_utc"], "%Y-%m-%d %H:%M:%S"))
        t_end = calendar.timegm(_t.strptime(r["ended_utc"], "%Y-%m-%d %H:%M:%S"))
        if t_start < int(fixed):
            fault("started before the addendum was fixed")
        spans.append((t_start, t_end, nm))
        if r["stage"] == "zero_shot_equal":
            st = plan["starts"][r["test_set"]][r["init"]]
            if r["init_weights"]["sha256"] != st["sha256"] or r["threshold"] != st["zero_threshold"] or r["steps"] != 0 or r["n_train"] != 0:
                fault("a reading that is not the plan's network at its own threshold, untrained")
            zeros[(r["test_set"], r["init"])] = r
            continue
        v, t, k, d, i = r["variant"], r["test_set"], r["k"], r["draw"], r["init"]
        want_lr = {"fast": 0.002, "slow": 0.0003}[v]
        want_steps = {1: 500, 5: 600, 20: 1000}[k]
        ids = plan["draw_ids"][t][str(k)][d]
        if nm != f"fewequal__{v}__{t}__unet__k{k}__d{d}__{i}":
            fault("its name does not say what it is")
        if (r["lr"], r["steps"], r["seed"], r["threads"], r["crop"], r["batch"], r["parameters"], r["n_train"], r["n_test"]) != (want_lr, want_steps, 100 + d, 1, 64, 4, 118305, k, len(plan["scored_ids"][t])):
            fault("a number of its training is not the plan's")
        if r["train_ids"] != ids or [x.split("_")[-1] for x in r["trained_on"]] != ids or set(r["trained_on"]) & set(r["scored_ids"]):
            fault("its training images are not the draw")
        if len(r["losses"]) != want_steps or abs(avg(r["losses"][-50:]) - r["loss_last"]) > 1e-6:
            fault("the loss of every step is not there or is not the harness's")
        if i == "scratch":
            if r["init_weights"] is not None:
                fault("a run from scratch with a saved network")
        else:
            st = plan["starts"][t][i]
            if r["init_weights"]["sha256"] != st["sha256"] or r["init_weights"]["pretraining_seed"] != st["seed"] or not r["init_weights"]["file"].endswith(f"{st['tag']}__{t}__unet__s{st['seed']}.pt"):
                fault("it started from another file than the plan names")
        if (v, t, k, d, i) in recs:
            fault("a second record of one cell")
        recs[(v, t, k, d, i)] = r
    spans.sort()
    overlap = [f"{a[2]} and {b[2]}" for a, b in zip(spans, spans[1:]) if b[0] < a[1]]
    audit.update(trainings=len(recs), readings=len(zeros), versions_of_the_code=len(versions), records_that_overlap_in_time=overlap,
                 first_record_started_s_after_the_addendum=(spans[0][0] - int(fixed)) if spans else None)
    files = [p for p in glob.glob(str(ROOT / "**" / "*"), recursive=True) if os.path.isfile(p)]
    audit["files_under_build"] = len(files)
    audit["files_that_could_hold_a_network_or_an_array"] = [p for p in files if p.endswith((".pt", ".pth", ".npy", ".npz", ".png", ".tif", ".bmp", ".jpg", ".pkl", ".ckpt"))]

    P = lambda r: r["primary"]  # noqa: E731
    val = lambda r: r["summary"][P(r)]["mean"]  # noqa: E731
    wide = lambda r: r["wider_grid"]["summary"][P(r)]["mean"]  # noqa: E731
    rows = lambda r: [x[P(r)] for x in r["per_image"]]  # noqa: E731
    agree = {"numbers": 0, "readings": 0, "marks": 0, "statements": 0, "carried": 0, "ranges": 0}
    differ: list[str] = []

    def same(kind, mine, theirs, what):
        ok = (abs(mine - theirs) <= TOL) if isinstance(mine, float) and isinstance(theirs, float) else mine == theirs
        if ok:
            agree[kind] += 1
        else:
            differ.append(f"{what}: mine {mine}, tables {theirs}")

    def pick(t, k, i, d, grid):
        """The run of the rate that the k images choose (a tie: 0.0003), on one grid."""
        f, s = recs[("fast", t, k, d, i)], recs[("slow", t, k, d, i)]
        ff, fs = (f["select_score"], s["select_score"]) if grid == "h" else (f["wider_grid"]["select_score"], s["wider_grid"]["select_score"])
        return f if ff > fs else s

    def paired(t, k, a, b, what, theirs):
        """a and b are functions draw -> (score, wide score, per-image scores); compare everything with the tables' cell."""
        draws = [d for d in plan["draws"] if a(d) is not None and b(d) is not None]
        d1 = [a(d)[0] - b(d)[0] for d in draws]
        d2 = [a(d)[1] - b(d)[1] for d in draws]
        floor = plan["floors"][t]
        reading = cell_rule(d1, d2, floor)
        same("readings", reading, theirs["reading"], what + " reading")
        if len(draws) < 3:
            return reading
        m, s = avg(d1), spread(d1)
        same("numbers", m, theirs["mean"], what + " mean")
        same("numbers", s, theirs["sd"], what + " sd")
        for x, y in zip(d1 + d2, theirs["per_draw"] + theirs["per_draw_wide"]):
            same("numbers", x, y, what + " per draw")
        n = len(a(draws[0])[2])
        without = []
        for j in range(n):
            without.append(avg([avg(a(d)[2][:j] + a(d)[2][j + 1:]) - avg(b(d)[2][:j] + b(d)[2][j + 1:]) for d in draws]))
        same("ranges", min(without), theirs["without_one_image"][0], what + " lowest without one image")
        same("ranges", max(without), theirs["without_one_image"][1], what + " highest without one image")
        mark = ""
        if reading in ("up", "down") and any(abs(x) < floor or x * m <= 0 for x in without):
            mark = "THIN"
        if reading == "nothing" and (min(d1) > 0 or max(d1) < 0) and abs(m) > s and abs(m) < floor and any(abs(x) >= floor and x * m > 0 for x in without):
            mark = "NEAR THE FLOOR"
        same("marks", mark, theirs["mark"], what + " mark")
        return reading

    def of(v, t, k, i):
        return lambda d: (lambda r: None if r is None else (val(r), wide(r), rows(r)))(recs.get((v, t, k, d, i)))

    def of_chosen(t, k, i):
        def f(d):
            if ("fast", t, k, d, i) not in recs or ("slow", t, k, d, i) not in recs:
                return None
            h, w = pick(t, k, i, d, "h"), pick(t, k, i, d, "w")
            return val(h), wide(w), rows(h)
        return f

    for t in plan["tests"]:
        tt = res["tests"].get(t, {"k": {}, "zero": {}})
        for (zt, zi), z in zeros.items():
            if zt == t:
                same("numbers", val(z), tt["zero"][zi]["score"], f"{t} {zi} before any label")
        said = {}
        for k in (1, 5, 20):
            if str(k) not in tt["k"]:
                if any(key[1] == t and key[2] == k for key in recs):
                    differ.append(f"{t} k={k}: records exist but the tables have no block")
                continue
            kd = tt["k"][str(k)]
            got = {}
            for i in plan["starts"][t]:
                their = kd["vs_scratch"][i]
                got[i] = {v: paired(t, k, of(v, t, k, i), of(v, t, k, "scratch"), f"{t} k={k} {i} minus scratch at {v}", their[v]) for v in ("fast", "slow")}
                got[i]["chosen"] = paired(t, k, of_chosen(t, k, i), of_chosen(t, k, "scratch"), f"{t} k={k} {i} chosen", their["chosen"])
                if "first_test_unequal" in their:
                    paired(t, k, of("slow", t, k, i), of("fast", t, k, "scratch"), f"{t} k={k} {i} unequal", their["first_test_unequal"])
                    if i in kd["parts"]:
                        u = [recs[("slow", t, k, d, i)] for d in plan["draws"]]
                        sf = [recs[("fast", t, k, d, "scratch")] for d in plan["draws"]]
                        ss = [recs[("slow", t, k, d, "scratch")] for d in plan["draws"]]
                        same("numbers", avg([val(x) - val(y) for x, y in zip(u, ss)]), kd["parts"][i]["start_minus_scratch_both_slow"], f"{t} k={k} {i} part 1")
                        same("numbers", avg([val(x) - val(y) for x, y in zip(ss, sf)]), kd["parts"][i]["scratch_slow_minus_scratch_fast"], f"{t} k={k} {i} part 2")
            for i in ["scratch"] + list(plan["starts"][t]):
                if i in kd["rate_effect"]:
                    paired(t, k, of("fast", t, k, i), of("slow", t, k, i), f"{t} k={k} {i} 0.002 minus 0.0003", kd["rate_effect"][i])
                if i in kd["chosen_counts"]:
                    ds = [d for d in plan["draws"] if ("fast", t, k, d, i) in recs and ("slow", t, k, d, i) in recs]
                    same("numbers", sum(pick(t, k, i, d, "h") is recs[("fast", t, k, d, i)] for d in ds), kd["chosen_counts"][i]["chose_0.002"], f"{t} k={k} {i} draws that choose 0.002")
            for sname, members in plan["sets"][t].items():
                their = kd["sets"][sname]
                mine = {c: together([got[m][c] for m in members]) for c in ("fast", "slow", "chosen")}
                for c in mine:
                    same("readings", mine[c], their[c], f"{t} k={k} set {sname} at {c}")
                st = over_rates(mine["fast"], mine["slow"], "helps", "costs")
                same("statements", st, their["statement"], f"{t} k={k} set {sname} statement")
                said.setdefault(("set", sname), {})[k] = (st, mine["fast"], mine["slow"])
                if len(members) == 2 and "apart" in their:
                    for v in ("fast", "slow"):
                        paired(t, k, of(v, t, k, members[0]), of(v, t, k, members[1]), f"{t} k={k} {sname} two trainings apart at {v}", their["apart"][v])
            for n, (a, b) in enumerate(plan["set_pairs"][t]):
                their = kd["pairs"][n]
                mine = {}
                for v in ("fast", "slow"):
                    rs = []
                    for x in plan["sets"][t][a]:
                        for y in plan["sets"][t][b]:
                            cellt = next(p for p in their["pairings"][v] if p["a"] == x and p["b"] == y)
                            rs.append(paired(t, k, of(v, t, k, x), of(v, t, k, y), f"{t} k={k} {x} minus {y} at {v}", cellt))
                    mine[v] = together(rs)
                    same("readings", mine[v], their[v], f"{t} k={k} pair {a} minus {b} at {v}")
                st = over_rates(mine["fast"], mine["slow"], "a better start", "a worse start")
                same("statements", st, their["statement"], f"{t} k={k} pair {a} minus {b} statement")
                said.setdefault(("pair", f"{a} minus {b}"), {})[k] = (st, mine["fast"], mine["slow"])
        for (kind, nm), by_k in said.items():
            their = tt["over_k"]["sets" if kind == "set" else "pairs"][nm]
            if len(by_k) == 3 and all(x[0] != "incomplete" for x in by_k.values()):
                word = lambda s: "up" if s in ("helps", "a better start") else "down" if s in ("costs", "a worse start") else "nothing"  # noqa: E731
                same("carried", over_k([word(by_k[k][0]) for k in (1, 5, 20)]), their["carried"], f"{t} {nm} carried")
                for col, name in ((1, "carried_at_0.002"), (2, "carried_at_0.0003")):
                    if all(by_k[k][col] != "incomplete" for k in (1, 5, 20)):
                        same("carried", over_k([by_k[k][col] if by_k[k][col] in ("up", "down") else "nothing" for k in (1, 5, 20)]), their[name], f"{t} {nm} {name}")
        # the first test's cells made again, compared by this code
        first_same = first_n = 0
        for (v, tt_, k, d, i), r in recs.items():
            if tt_ != t or not ((v == "fast" and i == "scratch") or (v == "slow" and i != "scratch" and plan["starts"][t][i]["training"] == 1 and i != "kreitnerstroke")):
                continue
            p = EVAL / "few_dev" / "runs" / f"fewdev__{t}__unet__k{k}__d{d}__{i}.json"
            if p.exists():
                f = json.loads(p.read_text())
                first_n += 1
                first_same += all(f[x] == r[x] for x in ("threshold", "select_score", "per_image", "summary", "loss_first", "loss_last", "wider_grid", "output_check", "lr", "steps", "seed"))
        audit.setdefault("first_test_cells_made_again", {})[t] = f"{first_same} of {first_n} identical"
        same("numbers", first_same, sum(x["identical"] for x in tt.get("identity", [])), f"{t} cells identical to the first test's")
    same("numbers", len(recs), res["n_trainings"], "the number of trainings")
    out = {"addendum_sha256": sha, "audit": audit, "agree": agree, "differ": differ}
    (ROOT / "check.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in audit.items() if k != "faults"}, indent=1))
    print("faults of records:", audit["faults"] or "none")
    print("agree:", agree, "| differ:", len(differ))
    for x in differ[:20]:
        print("  DIFFER", x)
    return 0 if not differ and not audit["faults"] else 1


if __name__ == "__main__":
    sys.exit(main())

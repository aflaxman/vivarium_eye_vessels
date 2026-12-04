"""The second builder's computation (written 4 December 2026, 14:05 to 14:06 UTC (this line set right at 14:31), AFTER numbers of this experiment were seen). No PyTorch.

    python -I -B fe_second.py            part A, part B and part C; writes ../second.json and prints

Code of its own: nothing is imported from fe_tables.py, fd_tables.py or fe_check.py. The records are read again
from runs/ (this experiment, E3), eval/few_dev/runs (the first test, E1; read only) and eval/few_rate/build/runs (the
second experiment, E2; read only). It decides no number and no reading of the answer: it holds what is there against
a computation that was written by another hand.

  A. THE TABLES 'START BY RATE' OF ROSE-1 SUPERFICIAL AND GIARRATANO a second time. fe_check.py (the first builder's
     second computation) covers every cell that is formed inside this experiment; it does not cover the tables in
     which this experiment's means stand beside the two earlier experiments' (results.json, `group_d`): the means by
     source, what the higher rate gives, a start against scratch at each rate, the first test's unequal difference,
     the reading that the same criteria give, the marks and the dagger. They are computed here from the records and
     held against results.json.
  B. THE NUMBERS OF THE PROSE. Every range, count and mean that the hand-written parts of the answer state (sections
     0, 6 and 9) is computed here from the records and printed, to be held against the text by eye.
  C. AN AUDIT of what the second builder states about the run: the records by block, the cells of the plan without
     a record, and that no record was written by a job that the queue's list does not have.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVAL = ROOT.parent.parent
E1 = EVAL / "few_dev" / "runs"
E2 = EVAL / "few_rate" / "build" / "runs"
FLOOR = 0.010
KS = (1, 5, 20)
DRAWS = (0, 1, 2)
LR = {"fast": 0.002, "slow": 0.0003}


def mu(x):
    return sum(x) / len(x)


def sd(x):
    m = mu(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def one(d):
    m = mu(d)
    return (min(d) > 0 or max(d) < 0) and abs(m) > sd(d) and abs(m) >= FLOOR


def rule(d, dw):
    """The rule of a cell (addendum 4.1), written out a third time."""
    if len(d) < 3:
        return "incomplete"
    if not one(d):
        return "nothing"
    if not (one(dw) and (mu(dw) > 0) == (mu(d) > 0)):
        return "nothing"
    return "up" if mu(d) > 0 else "down"


class Arm:
    """One arm of one cell: per draw the score, the wider-grid score, the per-image scores, and where it comes from."""

    def __init__(self, recs: dict, source: str):
        self.recs, self.source = recs, source

    def __len__(self):
        return len(self.recs)

    def v(self, d):
        r = self.recs[d]
        return r["summary"][r["primary"]]["mean"]

    def w(self, d):
        r = self.recs[d]
        return r["wider_grid"]["summary"][r["primary"]]["mean"]

    def rows(self, d):
        r = self.recs[d]
        return [x[r["primary"]] for x in r["per_image"]]

    def mean(self):
        return mu([self.v(d) for d in DRAWS])


def diff(a: Arm, b: Arm) -> dict:
    if len(a) < 3 or len(b) < 3:
        return {"n": min(len(a), len(b)), "reading": "incomplete"}
    d = [a.v(i) - b.v(i) for i in DRAWS]
    dw = [a.w(i) - b.w(i) for i in DRAWS]
    n = len(a.rows(0))
    loo = [mu([mu(a.rows(i)[:j] + a.rows(i)[j + 1:]) - mu(b.rows(i)[:j] + b.rows(i)[j + 1:]) for i in DRAWS]) for j in range(n)]
    m, s = mu(d), sd(d)
    reading = rule(d, dw)
    mark = ""
    if reading in ("up", "down") and any(abs(x) < FLOOR or x * m <= 0 for x in loo):
        mark = "THIN"
    if reading == "nothing" and (min(d) > 0 or max(d) < 0) and abs(m) > s and abs(m) < FLOOR and any(abs(x) >= FLOOR and x * m > 0 for x in loo):
        mark = "NEAR THE FLOOR"
    wins = sum((x - y > 0) == (m > 0) for i in DRAWS for x, y in zip(a.rows(i), b.rows(i)))
    return {"n": 3, "mean": m, "sd": s, "per_draw": d, "loo": [min(loo), max(loo)], "reading": reading, "mark": mark, "dagger": a.source != b.source,
            "image_draws": [wins, 3 * n], "sources": sorted({a.source, b.source})}


def load_e3(sha: str) -> tuple[dict, dict]:
    few, zero = {}, {}
    for p in sorted((ROOT / "runs").glob("fewequal__*.json")):
        r = json.loads(p.read_text())
        assert r["addendum_sha256"] == sha, p.name
        if r["stage"] == "zero_shot_equal":
            zero[(r["test_set"], r["init"])] = r
        else:
            assert r["lr"] == LR[r["variant"]] and r["name"] == p.stem, p.name
            few[(r["variant"], r["test_set"], r["k"], r["draw"], r["init"])] = r
    return few, zero


def read(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def earlier_arm(test: str, k: int, init: str, rate: str) -> Arm:
    """An arm from the two earlier experiments, by what each of them ran (addendum 4.11): the first test ran scratch at
    0.002 and a start at 0.0003; the second experiment ran a start at 0.002 (RATE), scratch at 0.0003 (SLOW) and, as
    its `base`, the first test's run from scratch again."""
    recs, src = {}, set()
    for d in DRAWS:
        cands = []
        if init == "scratch" and rate == "fast":
            cands += [(E2 / f"fewrate__base__{test}__unet__k{k}__d{d}__scratch.json", "E2"), (E1 / f"fewdev__{test}__unet__k{k}__d{d}__scratch.json", "E1")]
        elif init == "scratch" and rate == "slow":
            cands += [(E2 / f"fewrate__slow__{test}__unet__k{k}__d{d}__scratch.json", "E2")]
        elif rate == "fast":
            cands += [(E2 / f"fewrate__rate__{test}__unet__k{k}__d{d}__{init}.json", "E2")]
        else:
            cands += [(E1 / f"fewdev__{test}__unet__k{k}__d{d}__{init}.json", "E1")]
        for p, s in cands:
            r = read(p)
            if r is not None:
                want = LR[rate]
                assert abs(r["lr"] - want) < 1e-12 and r["k"] == k and r["draw"] == d and r["init"] == init and r["steps"] == {1: 500, 5: 600, 20: 1000}[k], p.name
                recs[d], _ = r, src.add(s)
                break
    return Arm(recs, "+".join(sorted(src)))


def main() -> int:
    sha = hashlib.sha256((ROOT / "addendum.md").read_bytes()).hexdigest()
    text = (ROOT / "addendum.md").read_text()
    plan = json.loads(text.split("<!-- PLAN-JSON-BEGIN -->")[1].split("<!-- PLAN-JSON-END -->")[0].strip().removeprefix("```json").removesuffix("```"))
    res = json.loads((ROOT / "results.json").read_text())
    few, zero = load_e3(sha)
    out: dict = {"addendum_sha256": sha, "trainings": len(few), "readings": len(zero), "A": {"agree": 0, "differ": []}, "B": {}, "C": {}}

    def e3(test, k, init, rate) -> Arm:
        return Arm({d: few[(rate, test, k, d, init)] for d in DRAWS if (rate, test, k, d, init) in few}, "E3")

    # ---------------------------------------------------------------- A
    A = out["A"]

    def same(mine, theirs, what):
        ok = abs(mine - theirs) <= 1e-12 if isinstance(mine, float) and isinstance(theirs, (int, float)) else mine == theirs
        if ok:
            A["agree"] += 1
        else:
            A["differ"].append(f"{what}: mine {mine}, tables {theirs}")

    def same_diff(mine: dict, theirs: dict, what: str):
        same(mine["reading"], theirs["reading"], what + " reading")
        if mine["n"] < 3:
            return
        same(mine["mean"], theirs["mean"], what + " mean")
        same(mine["sd"], theirs["sd"], what + " sd")
        for x, y in zip(mine["per_draw"], theirs["per_draw"]):
            same(x, y, what + " per draw")
        same(mine["loo"][0], theirs["without_one_image"][0], what + " lowest without one image")
        same(mine["loo"][1], theirs["without_one_image"][1], what + " highest without one image")
        same(mine["mark"], theirs["mark"], what + " mark")
        same(mine["dagger"], theirs["dagger"], what + " dagger")

    by_rate: dict = {}
    for test in plan["not_clean_for_the_projects_pictures"]:
        for k in KS:
            arms = {}
            for init in plan["inits"][test]:
                for rate in ("fast", "slow"):
                    a = e3(test, k, init, rate)
                    if len(a) == 0:  # nothing of this experiment: the earlier experiments' arm stands in its place, named by its source
                        a = earlier_arm(test, k, init, rate)
                    arms[(init, rate)] = a
            theirs = res["tests"][test]["group_d"].get(str(k), {"arms": {}, "vs_scratch": {}, "rate_effect": {}})
            tab: dict = {"means": {}, "rate_effect": {}, "vs_scratch": {}}
            for (init, rate), a in arms.items():
                if len(a) == 3:
                    tab["means"].setdefault(init, {})[rate] = [a.mean(), a.source]
                    t = theirs["arms"].get(init, {}).get(rate)
                    if t is None:
                        A["differ"].append(f"{test} k={k} {init} {rate}: I have a mean ({a.source}), the tables have none")
                    else:
                        same(a.mean(), t["mean"], f"{test} k={k} {init} at {rate} mean")
                        same(a.source.split("+"), t["source"], f"{test} k={k} {init} at {rate} source")
                elif init in theirs["arms"] and rate in theirs["arms"][init]:
                    A["differ"].append(f"{test} k={k} {init} {rate}: the tables have a mean, I have {len(a)} draws")
            for init in plan["inits"][test]:
                f, s = arms[(init, "fast")], arms[(init, "slow")]
                if len(f) == 3 and len(s) == 3:
                    tab["rate_effect"][init] = diff(f, s)
                    same_diff(tab["rate_effect"][init], theirs["rate_effect"][init], f"{test} k={k} {init} 0.002 minus 0.0003")
                elif init in theirs["rate_effect"]:
                    A["differ"].append(f"{test} k={k} {init}: the tables have a rate effect, I have none")
                if init == "scratch":
                    continue
                row = {r: diff(arms[(init, r)], arms[("scratch", r)]) for r in ("fast", "slow")}
                row["unequal"] = diff(arms[(init, "slow")], arms[("scratch", "fast")])
                fr, sr = row["fast"]["reading"], row["slow"]["reading"]
                row["statement"] = ("incomplete" if "incomplete" in (fr, sr) else "it depends on the rate" if fr != sr else {"up": "helps", "down": "costs"}.get(fr, "no difference shown"))
                tab["vs_scratch"][init] = row
                if theirs["vs_scratch"]:
                    t = theirs["vs_scratch"][init]
                    for r in ("fast", "slow"):
                        same_diff(row[r], t[r], f"{test} k={k} {init} minus scratch at {r}")
                    same_diff(row["unequal"], t["first_test_unequal"], f"{test} k={k} {init} unequal")
                    same(row["statement"], t["statement_if_read"], f"{test} k={k} {init} statement if read")
            by_rate[f"{test} k={k}"] = tab
    out["A"]["tables"] = by_rate

    # ---------------------------------------------------------------- B
    B = out["B"]
    pt = lambda x: round(100 * x, 2)  # noqa: E731  points of Dice
    for test in plan["tests"]:
        T: dict = {}
        sets = plan["sets"][test]
        ks = [k for k in KS if all(len(e3(test, k, "scratch", r)) == 3 for r in ("fast", "slow"))]
        T["k_run_whole"] = ks
        T["zero"] = {i: round(z["summary"][z["primary"]]["mean"], 4) for (t, i), z in zero.items() if t == test}
        for k in ks:
            K: dict = {}
            sc = {r: e3(test, k, "scratch", r) for r in ("fast", "slow")}
            d = diff(sc["fast"], sc["slow"])
            K["scratch_fast_minus_slow"] = {"points": pt(d["mean"]), "loo_points": [pt(x) for x in d["loo"]], "reading": d["reading"], "mark": d["mark"], "per_draw_points": [pt(x) for x in d["per_draw"]]}
            K["scratch"] = {r: {"dice": round(sc[r].mean(), 4), "fit": round(mu([sc[r].recs[i]["select_score"] for i in DRAWS]), 4), "end_loss": round(mu([sc[r].recs[i]["loss_last"] for i in DRAWS]), 4),
                                "ceilings": sum(bool(sc[r].recs[i]["output_check"]["ceiling"]) for i in DRAWS)} for r in sc}
            K["vs_scratch_points"], K["rate_effect_points"], K["fit_and_loss"], K["after_minus_before_points"] = {}, {}, {}, {}
            above = {"fast": [0, 0], "slow": [0, 0]}
            higher = [0, 0]
            chose = [0, 0]
            for r in ("fast", "slow"):
                pass
            for init in ["scratch"] + list(plan["starts"][test]):
                f, s = e3(test, k, init, "fast"), e3(test, k, init, "slow")
                if len(f) < 3 or len(s) < 3:
                    continue
                for i in DRAWS:
                    higher[0] += f.v(i) > s.v(i)
                    higher[1] += 1
                    chose[0] += f.recs[i]["select_score"] > s.recs[i]["select_score"]
                    chose[1] += 1
                if init == "scratch":
                    continue
                re_ = diff(f, s)
                K["rate_effect_points"][init] = [pt(re_["mean"]), re_["reading"], re_["mark"], [pt(x) for x in re_["per_draw"]]]
                K["fit_and_loss"][init] = {r: [round(mu([a.recs[i]["select_score"] for i in DRAWS]), 4), round(mu([a.recs[i]["loss_last"] for i in DRAWS]), 4)] for r, a in (("fast", f), ("slow", s))}
                row = {}
                for r, a in (("fast", f), ("slow", s)):
                    dd = diff(a, sc[r])
                    row[r] = [pt(dd["mean"]), dd["reading"], dd["mark"], [pt(x) for x in dd["per_draw"]], [pt(x) for x in dd["loo"]], dd["image_draws"]]
                    above[r][0] += sum(x > 0 for x in dd["per_draw"])
                    above[r][1] += 3
                    if (test, init) in zero:
                        z = zero[(test, init)]
                        K["after_minus_before_points"].setdefault(init, {})[r] = pt(a.mean() - z["summary"][z["primary"]]["mean"])
                un = diff(s, sc["fast"])
                row["unequal"] = [pt(un["mean"]), un["reading"], un["mark"]]
                row["rate_gives_start_beyond_scratch_points"] = [pt(row["fast"][0] / 100 - row["slow"][0] / 100), [round(a - b, 2) for a, b in zip(row["fast"][3], row["slow"][3])]]
                K["vs_scratch_points"][init] = row
            K["start_draws_above_scratch"] = above
            K["arm_draws_in_which_0.002_is_higher_on_validation"] = higher
            K["arm_draws_in_which_the_k_images_choose_0.002"] = chose
            K["pairs_points"] = {}
            for a_set, b_set in plan["set_pairs"][test]:
                P = {}
                for r in ("fast", "slow"):
                    ms = []
                    for x in sets[a_set]:
                        for y in sets[b_set]:
                            dd = diff(e3(test, k, x, r), e3(test, k, y, r))
                            if dd["n"] == 3:
                                ms.append((pt(dd["mean"]), dd["reading"], dd["mark"], sum(v > 0 for v in dd["per_draw"])))
                    P[r] = {"range": [min(m[0] for m in ms), max(m[0] for m in ms)] if ms else None, "readings": [m[1] + (" " + m[2] if m[2] else "") for m in ms], "draws_positive": [m[3] for m in ms]}
                K["pairs_points"][f"{a_set} minus {b_set}"] = P
            K["two_trainings_apart_points"] = {}
            for sname, members in sets.items():
                if len(members) == 2:
                    K["two_trainings_apart_points"][sname] = {r: pt(diff(e3(test, k, members[0], r), e3(test, k, members[1], r))["mean"]) for r in ("fast", "slow")}
            T[f"k={k}"] = K
        T["two_trainings_apart_before_any_label_points"] = {s: pt(zero[(test, m[0])]["summary"]["dice"]["mean"] - zero[(test, m[1])]["summary"]["dice"]["mean"]) for s, m in sets.items() if len(m) == 2 and (test, m[0]) in zero}
        B[test] = T

    # ---------------------------------------------------------------- C
    C = out["C"]
    blocks: dict = {}
    for b in plan["blocks"]:
        if b.get("kind") == "zero":
            need = [("zero", b["test"], i) for i in b["inits"]]
            have = sum((b["test"], i) in zero for i in b["inits"])
        else:
            need = [(v, b["test"], b["k"], d, i) for d in DRAWS for v, i in b["cells"]]
            have = sum(x in few for x in need)
        blocks[b["name"]] = f"{have} of {len(need)}"
    C["records_by_block"] = blocks
    planned = {(v, b["test"], b["k"], d, i) for b in plan["blocks"] if b.get("kind") != "zero" for d in DRAWS for v, i in b["cells"]}
    C["trainings_planned"] = len(planned)
    C["trainings_with_a_record"] = len(planned & set(few))
    C["records_that_are_no_cell_of_the_plan"] = sorted(str(x) for x in set(few) - planned)
    jobs = [json.loads(x) for x in (ROOT / "logs" / "queue_jobs.jsonl").read_text().splitlines()]
    done = [j for j in jobs if j.get("kind") in ("few", "zero", "tests")]
    C["queue"] = {"jobs_ended": len(done), "failed": sum(not j.get("ok") for j in done), "gave_way": sum(j.get("kind") == "gave_way" for j in jobs),
                  "minutes_of_jobs": round(sum(j.get("wall_s", 0.0) for j in jobs if j.get("kind") not in ("tables", "compare")) / 60.0, 2),
                  "wall_s_by_k": {str(k): [min(v), max(v), round(mu(v), 1)] for k in KS if (v := [j["wall_s"] for j in done if j["kind"] == "few" and j.get("k") == k and j.get("ok")])},
                  "wall_s_by_k_octa500": {str(k): [min(v), max(v), round(mu(v), 1)] for k in KS if (v := [j["wall_s"] for j in done if j["kind"] == "few" and j.get("k") == k and j.get("ok") and j.get("test") == "octa500_3m"])},
                  "largest_process_mb": max(j["peak_rss_mb"] for j in done), "first_ended": min(j["ended"] for j in done), "last_ended": max(j["ended"] for j in done)}
    spans = sorted((r["started_utc"], r["ended_utc"], r["name"]) for r in list(few.values()) + list(zero.values()))
    C["records_that_overlap_in_time"] = [f"{a[2]} and {b[2]}" for a, b in zip(spans, spans[1:]) if b[0] < a[1]]
    C["first_and_last_record"] = [spans[0][0], spans[-1][1]]
    C["versions_of_the_code"] = len({json.dumps(r["code_sha256"], sort_keys=True) for r in list(few.values()) + list(zero.values())})
    C["peak_wall_s_of_a_training"] = max(r["wall_s"] for r in few.values())

    (ROOT / "second.json").write_text(json.dumps(out, indent=1))
    print(f"A: {A['agree']} values of the tables 'start by rate' (group d) agree; {len(A['differ'])} differ")
    for x in A["differ"][:30]:
        print("   DIFFER", x)
    if sys.argv[1:] != ["quiet"]:
        print(json.dumps(B, indent=None, separators=(",", ":"))[:0])
        for test, T in B.items():
            print(f"\n===== B: {test}; k run whole: {T['k_run_whole']}; before any label: {T['zero']}; two trainings apart before any label (points): {T['two_trainings_apart_before_any_label_points']}")
            for k in T["k_run_whole"]:
                K = T[f"k={k}"]
                print(f"--- k={k}: scratch 0.002 minus 0.0003: {K['scratch_fast_minus_slow']}")
                print(f"    scratch: {K['scratch']}")
                for init, row in K["vs_scratch_points"].items():
                    print(f"    {init:26s} fast {row['fast'][0]:+.2f} {row['fast'][1]:8s}{row['fast'][2]:15s} draws {row['fast'][3]} loo {row['fast'][4]} img-draws {row['fast'][5]}")
                    print(f"    {'':26s} slow {row['slow'][0]:+.2f} {row['slow'][1]:8s}{row['slow'][2]:15s} draws {row['slow'][3]} loo {row['slow'][4]} img-draws {row['slow'][5]}")
                    print(f"    {'':26s} unequal {row['unequal']}; the rate gives the start beyond scratch {row['rate_gives_start_beyond_scratch_points']}; rate effect {K['rate_effect_points'][init]}")
                    print(f"    {'':26s} fit/end loss {K['fit_and_loss'][init]}; after minus before {K['after_minus_before_points'].get(init)}")
                print(f"    start-draws above scratch: {K['start_draws_above_scratch']}; 0.002 higher on validation: {K['arm_draws_in_which_0.002_is_higher_on_validation']}; k images choose 0.002: {K['arm_draws_in_which_the_k_images_choose_0.002']}")
                for name, P in K["pairs_points"].items():
                    print(f"    PAIR {name:44s} fast {P['fast']['range']} {P['fast']['readings']} +draws {P['fast']['draws_positive']} | slow {P['slow']['range']} {P['slow']['readings']} +draws {P['slow']['draws_positive']}")
                print(f"    two trainings apart (points): {K['two_trainings_apart_points']}")
        print("\n===== C:", json.dumps(C, indent=1))
    return 0 if not A["differ"] else 1


if __name__ == "__main__":
    sys.exit(main())

"""Sets the tables and the READING into the answer: answer.md from answer_src.md, results.json, results.md and check.json. No PyTorch.

    python -I -B fe_answer.py            writes ../answer.md
    python -I -B fe_answer.py reading    prints the reading only

The text of the answer (answer_src.md) is written by hand; every table in it and the whole section "the reading" are
set in by this code, so that the reading says what the rule of the addendum gives and nothing else: each sentence is
a fixed form of words for one outcome of sections 4.4 to 4.8 and 5 of the addendum, filled with the numbers of
results.json. Placeholders: <<READING>>, <<IDENTITY>>, <<CHECK>>, <<QUEUE>>, <<BLOCK test | heading>> (a block of
results.md), <<BYRATE test k>> (start by rate, means), <<OVERVIEW test>> (the statements of every set at every k).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

RATE = {"fast": "0.002", "slow": "0.0003"}
WHO = {"g1lumen_units_inner": "the project's set with large vessels cut by lumen", "g1_units_inner": "the project's set with large vessels read from the picture",
       "kreitner": "the earlier simulator (Kreitner et al. 2024), a yardstick", "nullcurves": "random curves, a yardstick",
       "kreitnerstroke": "the earlier simulator's pictures with stroke labels; ONE training", "g1s_units_svc": "the project's set with the stricter new label ‡; one training",
       "r2_units_all_svc": "the project's round 2 set with the old label ‡; one training", "g1_units_svc": "the project's set, pattern 'units' ‡; one training",
       "g1_sprouts_svc": "the project's set, pattern 'sprouts' ‡; one training"}
TEST_WORD = {"octa500_3m": "OCTA-500", "rose1_svc": "ROSE-1 superficial", "giarratano": "Giarratano"}


def f4(x) -> str:
    return "–" if x is None else f"{x:+.4f}"


def rd(r: str) -> str:
    return {"differ": "the two trainings differ", "up": "up", "down": "down"}.get(r, r)


def cellword(d: dict) -> str:
    if not d or d.get("n", 0) < 3:
        return "not run"
    return f"{f4(d['mean'])} ± {d['sd']:.4f} → {d['reading']}" + (f", {d['mark']}" if d["mark"] else "") + (" †" if d.get("dagger") else "")


def set_numbers(kd: dict, s: dict, col: str) -> str:
    parts = []
    for n, m in enumerate(s["trainings"], 1):
        d = kd["vs_scratch"][m][col]
        if d.get("n", 0) < 3:
            return "not run"
        lo, hi = d["without_one_image"]
        parts.append((f"training {n}: " if len(s["trainings"]) == 2 else "") + f"{f4(d['mean'])} ± {d['sd']:.4f}, per draw {' / '.join(f4(x) for x in d['per_draw'])}, without one image {f4(lo)} to {f4(hi)}, {d['reading']}"
                     + (f", {d['mark']}" if d["mark"] else ""))
    return "; ".join(parts)


def set_sentence(test: str, k: str, sname: str, kd: dict) -> str:
    s = kd["sets"][sname]
    st = s["statement"]
    one = " (ONE TRAINING)" if s["one_training"] else ""
    nums = f"Both at 0.002: {set_numbers(kd, s, 'fast')}. Both at 0.0003: {set_numbers(kd, s, 'slow')}."
    apart = ""
    if "apart" in s and all(s["apart"][r]["n"] == 3 for r in RATE):
        apart = f" The two trainings lie apart by {f4(s['apart']['fast']['mean'])} at 0.002 and {f4(s['apart']['slow']['mean'])} at 0.0003 (training 1 minus training 2)."
    if st == "incomplete":
        have = [r for r in RATE if s[r] != "incomplete"]
        if not have:
            return f"k = {k}: not run."
        r = have[0]
        return f"k = {k}: only the arms at {RATE[r]} were run here: {set_numbers(kd, s, r)}{one}. No statement over the two rates is made from this experiment's records."
    head = {"helps": f"**helps**{one}: above training from scratch at the same rate, at both rates" + ("" if s["one_training"] else " and for both trainings"),
            "costs": f"**costs**{one}: below training from scratch at the same rate, at both rates" + ("" if s["one_training"] else " and for both trainings"),
            "no difference shown": f"**no difference shown**{one} to training from scratch at the same rate, at either rate",
            "it depends on the rate": f"**it depends on the rate**{one}: at 0.002 the reading is {rd(s['fast'])}, at 0.0003 it is {rd(s['slow'])}",
            "it depends on the training": f"**it depends on the training**: at 0.002 the reading is {rd(s['fast'])}, at 0.0003 it is {rd(s['slow'])}"}[st]
    tail = f" {s['labels_or_time'][0].upper() + s['labels_or_time'][1:]}." if "labels_or_time" in s else ""
    if st in ("it depends on the rate", "it depends on the training"):
        tail += f" Chosen on the k images (not an equal-rate comparison): {rd(s['chosen'])} ({' ; '.join(f4(x) for x in s['chosen_means'])})."
    first = kd["vs_scratch"][s["trainings"][0]].get("first_test_unequal")
    if first and first.get("n") == 3:
        tail += f" The first test's unequal difference, made again here (start at 0.0003 minus scratch at 0.002): {f4(first['mean'])} ± {first['sd']:.4f}, {first['reading']}."
        if first["reading"] == "up":
            if st == "helps":
                tail += " The gain that the first test read at this k HOLDS AT EQUAL RATES."
            elif st == "it depends on the rate" and "up" in (s["fast"], s["slow"]):
                tail += f" The gain that the first test read at this k holds at one rate only ({RATE['fast' if s['fast'] == 'up' else 'slow']})."
            elif st == "it depends on the training":
                tail += " Whether the gain that the first test read at this k holds at equal rates is not settled: the two trainings read differently."
            else:
                tail += " The gain that the first test read at this k is not found at equal rates."
    return f"k = {k}: {head}. {nums}{apart}{tail}"


def pair_sentence(k: str, p: dict) -> str:
    def side(r: str) -> str:
        ps = [x for x in p["pairings"][r] if x["n"] == 3]
        if not ps:
            return "not run"
        return f"{rd(p[r]) if p[r] != 'differ' else 'the trainings differ'} (" + " ; ".join(f4(x["mean"]) + ("" if x["reading"] == "nothing" else f" {x['reading']}") + (f" {x['mark']}" if x["mark"] else "") for x in ps) + ")"
    if p["statement"] == "incomplete":
        have = [r for r in RATE if p[r] != "incomplete"]
        return f"k = {k}: " + (f"only at {RATE[have[0]]}: {side(have[0])}" if have else "not run")
    return f"k = {k}: **{p['statement']}** (one draw of each set); at 0.002 {side('fast')}; at 0.0003 {side('slow')}"


def rate_by_k(t: dict, arm: str) -> str:
    rs = {k: t["k"][k]["rate_effect"].get(arm) for k in t["k"]}
    rs = {k: d for k, d in rs.items() if d and d.get("n") == 3}
    if not rs:
        return ""
    words = [d["reading"] for d in rs.values()]
    line = "; ".join(f"k = {k}: {cellword(d)}" for k, d in rs.items())
    if len(rs) == 1:  # second builder, 14:10 UTC: a test of which one k was run whole (group d) has its rate effect read too (addendum 4.2); nothing can be said over k
        return line + ". No other k was run at both rates on this test"
    differs = ("up" in words and "down" in words) or ("nothing" in words and len(set(words)) > 1)
    return line + (". FOR THIS ARM THE BETTER RATE DIFFERS BY k (addendum 4.8): no statement 'at its best rate' is made" if differs else ". The same reading at every k that was run")


def group_d_words(test: str, t: dict, plan: dict) -> str:
    """Second builder, 14:10 UTC. The last item of section 5 of the addendum, for a test of group d: whether what the second experiment's check wrote from two experiments has a
    counterpart at the k that this experiment ran whole there. A fixed form of words, filled from results.json: the statements of the sets are counted, nothing is chosen."""
    if test not in plan["not_clean_for_the_projects_pictures"]:
        return ""
    out = []
    for k, kd in t["k"].items():
        sets = kd["sets"]
        if any(s["statement"] == "incomplete" for s in sets.values()):
            continue
        by: dict[str, list[str]] = {}
        for sname, s in sets.items():
            by.setdefault(s["statement"], []).append(f"`{sname}`" + (" ‡" if sname in plan["project_sets"][test] else ""))
        counts = "; ".join(f"**{st}**: {', '.join(names)}" for st, names in by.items())
        fast = [x for s in sets.values() for x in s["fast_means"]]
        slow = [x for s in sets.values() for x in s["slow_means"]]
        rate = {i: kd["rate_effect"][i]["reading"] for i in kd["rate_effect"] if kd["rate_effect"][i]["n"] == 3}
        starts = ", ".join(f"`{i}`" + (" ‡" if i in plan["project_sets"][test] else "") + f" {f4(kd['rate_effect'][i]['mean'])} {r}" for i, r in rate.items() if i != "scratch")
        out.append(f"**What the second experiment's check wrote from two experiments, held against k = {k} here** (addendum 5; ONE TRAINING per set; ‡ a set of the project, for whose pictures this validation part is not clean). "
                   f"(i) 'At equal rates no start differs from scratch by a point at twenty labels': at k = {k} the statements are {counts}. The mean differences to scratch run from {f4(min(fast))} to {f4(max(fast))} "
                   f"with both arms at 0.002 and from {f4(min(slow))} to {f4(max(slow))} with both at 0.0003. "
                   f"(ii) 'On Giarratano with one label the low rate protects what a pre-trained network knows': at k = {k} on this test the rate effect (an arm at 0.002 minus the same arm at 0.0003) reads "
                   f"{rate.get('scratch', 'not run')} for training from scratch ({f4(kd['rate_effect']['scratch']['mean']) if 'scratch' in rate else '–'}) and, for the starts: {starts}. "
                   "A start is read as protected by the low rate only where its rate effect reads down.")
    return "\n\n".join(out)


def ks_with_a_start(t: dict) -> list[str]:
    """Second builder, 14:28 UTC: the k of a test at which this experiment ran at least one start at one rate with three draws (a k at which it ran training from scratch alone has no difference to word)."""
    return [k for k, kd in t["k"].items() if any(s[r] != "incomplete" for s in kd["sets"].values() for r in RATE)]


def scratch_alone_words(t: dict) -> list[str]:
    """Second builder, 14:28 UTC: a k at which this experiment ran training from scratch and no start: one fixed sentence, from results.json."""
    out = []
    for k, kd in t["k"].items():
        if k in ks_with_a_start(t):
            continue
        for r, a in kd["arms"].get("scratch", {}).items():
            if a["n"] == 3:
                out.append(f"**k = {k}: training from scratch at {RATE[r]} is the one arm that was run here** (the block of the starts at k = {k} was cut by the budget rule): Dice {a['mean']:.4f} ± {a['sd']:.4f} "
                           f"({' / '.join(f'{x:.4f}' for x in a['per_draw'])}). No start was run at k = {k} in this experiment, so no difference is formed inside it and nothing is read. The tables set this mean beside the "
                           "records of the two earlier experiments; every difference formed that way is marked † and is a description (addendum 4.11; section 6).")
    return out


def reading(doc: dict, plan: dict) -> str:
    L = []
    for test, t in doc["tests"].items():
        if not t["k"]:
            continue
        clean = test not in plan["not_clean_for_the_projects_pictures"]
        L += [f"### {TEST_WORD[test]}" + (" (the validation part is clean for the project's pictures)" if clean else " (‡: the validation part is NOT clean for the project's pictures; one training per set)"), ""]
        if t["identity"]:
            same = sum(x["identical"] for x in t["identity"])
            L += [f"**The copy.** {same} of {len(t['identity'])} cells that the first test also holds are the first test's records again, field for field." + ("" if same == len(t["identity"]) else " THIS COPY DOES NOT GIVE THE FIRST TEST'S NUMBERS IN THE OTHERS: " + "; ".join(f"k = {x['k']}, draw {x['draw']}, {x['init']} ({x['dice_here']:.6f} against {x['dice_first_test']:.6f})" for x in t["identity"] if not x["identical"])), ""]
        line = rate_by_k(t, "scratch")
        if line:
            L += [f"**The rate by itself** (training from scratch at 0.002 minus at 0.0003; mean ± SD over the draws → reading). {line}.", ""]
            ups = [k for k in t["k"] if (d := t["k"][k]["rate_effect"].get("scratch")) and d.get("n") == 3 and d["reading"] == "up"]
            if ups:  # second builder, 14:10 UTC: the sentence that section 5 of the addendum fixes for this outcome ('The rate.')
                L += [f"By section 5 of the addendum: at k = {', '.join(ups)}, where training from scratch at 0.0003 reads below training from scratch at 0.002, the first test's unequal difference "
                      "(a start at 0.0003 minus scratch at 0.002) holds a rate effect of that size. The tables print its two parts: start minus scratch with both at 0.0003, and scratch at 0.0003 minus scratch at 0.002.", ""]
        L += ["**Each set against training from scratch at the same rate** (addendum 4.3, 4.4, 5). Every start is ONE DRAW of its simulated set: the size of a difference to scratch may hang on that draw, "
              "which this experiment does not measure (note of the coordinator, 11:22 UTC).", ""]
        for sname in plan["sets"][test]:
            L.append(f"- `{sname}` ({WHO[sname]}).")
            for k in ks_with_a_start(t):
                L.append(f"  - {set_sentence(test, k, sname, t['k'][k])}")
            o = t["over_k"]["sets"][sname]
            if o["carried"] != "incomplete":
                L.append(f"  - Over k: {o['carried']}. The readings at 0.002 alone: {o['carried_at_0.002']}; at 0.0003 alone: {o['carried_at_0.0003']}.")
        group_d = group_d_words(test, t, plan)
        if group_d:
            L += ["", group_d]
        alone = scratch_alone_words(t)
        if alone:
            L += [""] + alone
        where = ("on this validation part of OCTA-500" if clean else "on the validation part of OCTA-500 and by 0.076 to 0.082 of cl-F1 on that of ROSE-1 deep; for this test nothing of the kind was measured")
        L += ["", "**One set against another at the same rate** (addendum 4.5; in brackets the mean of every pairing of trainings, with its reading where it has one). ONE DRAW OF EACH SET: every sentence below "
              "compares one draw of one simulated set with one draw of another, and NO RANKING OF THE STARTS is drawn from it (note of the coordinator, 11:22 UTC: in the check of another experiment, drawing a "
              f"simulated set again moved its score before any label by 0.003 to 0.004 of Dice {where}; passed on, not verified here; the two trainings of a set do not show it).", ""]
        for n, (a, b) in enumerate(plan["set_pairs"][test]):
            if all(t["k"][k]["pairs"][n]["fast"] == "incomplete" and t["k"][k]["pairs"][n]["slow"] == "incomplete" for k in t["k"]):
                continue
            L.append(f"- `{a}` minus `{b}`.")
            for k in ks_with_a_start(t):
                L.append(f"  - {pair_sentence(k, t['k'][k]['pairs'][n])}")
            o = t["over_k"]["pairs"][f"{a} minus {b}"]
            if o["carried"] != "incomplete":
                L.append(f"  - Over k: {o['carried']}. At 0.002 alone: {o['carried_at_0.002']}; at 0.0003 alone: {o['carried_at_0.0003']}.")
        lines = [(name, rate_by_k(t, name)) for name in plan["starts"][test]]
        lines = [(n_, x) for n_, x in lines if x]
        if lines:
            L += ["", "**The rate, arm by arm** (0.002 minus 0.0003 for one training of a start; addendum 4.8):", ""] + [f"- `{n_}`: {x}." for n_, x in lines]
        L.append("")
    return "\n".join(L)


def mark_of(plan: dict, test: str, sname: str) -> str:
    """Second builder, 14:29 UTC: the double dagger of a set of the project on a test whose validation part is not clean for its pictures."""
    return " ‡" if test in plan["not_clean_for_the_projects_pictures"] and sname in plan["project_sets"][test] else ""


def overview(doc: dict, plan: dict, test: str) -> str:
    t = doc["tests"][test]
    ks = ks_with_a_start(t)
    if not ks:
        return f"(nothing of {TEST_WORD[test]} was run)"
    L = ["| set | " + " | ".join(f"k = {k}" for k in ks) + " | over k |", "|---|" + "---|" * (len(ks) + 1)]
    for sname in plan["sets"][test]:
        cells = []
        for k in ks:
            s = t["k"][k]["sets"][sname]
            if s["statement"] == "incomplete":
                have = [r for r in RATE if s[r] != "incomplete"]
                cells.append("not run" if not have else f"only at {RATE[have[0]]}: {' ; '.join(f4(x) for x in s[have[0] + '_means'])} {rd(s[have[0]])}")
                continue
            cells.append(f"**{s['statement']}** (0.002: {' ; '.join(f4(x) for x in s['fast_means'])} {rd(s['fast'])}; 0.0003: {' ; '.join(f4(x) for x in s['slow_means'])} {rd(s['slow'])})")
        over = t["over_k"]["sets"][sname]["carried"]
        L.append(f"| `{sname}`{mark_of(plan, test, sname)} | " + " | ".join(cells) + f" | {'one k was run whole' if over == 'incomplete' and len(ks) == 1 else over} |")
    return "\n".join(L)


def by_rate(doc: dict, plan: dict, test: str, k: str) -> str:
    kd = doc["tests"][test]["k"][k]
    inits = [i for i in plan["inits"][test] if i in kd["arms"]]
    short = lambda i: "from scratch" if i == "scratch" else f"`{plan['starts'][test][i]['set']}`" + (f" t{plan['starts'][test][i]['training']}" if len(plan["sets"][test][plan["starts"][test][i]["set"]]) == 2 else "")  # noqa: E731
    L = ["| | " + " | ".join(short(i) for i in inits) + " |", "|---|" + "---|" * len(inits)]
    for r in ("slow", "fast"):
        L.append(f"| validation Dice at {RATE[r]} | " + " | ".join(f"{kd['arms'][i][r]['mean']:.4f}" if r in kd["arms"][i] else "–" for i in inits) + " |")
    L.append("| what the higher rate gives | " + " | ".join(f"{f4(kd['rate_effect'][i].get('mean'))} {kd['rate_effect'][i]['reading']}" if i in kd["rate_effect"] and kd["rate_effect"][i]["n"] == 3 else "–" for i in inits) + " |")

    def beyond(i: str) -> str:  # second builder, 14:10 UTC: the row of the second check's table F6.3; a description, no reading is made of it
        if i == "scratch" or kd["vs_scratch"][i]["fast"]["n"] != 3 or kd["vs_scratch"][i]["slow"]["n"] != 3:
            return ""
        d = [a - b for a, b in zip(kd["vs_scratch"][i]["fast"]["per_draw"], kd["vs_scratch"][i]["slow"]["per_draw"])]
        return f"{f4(sum(d) / 3)} ({' / '.join(f4(x) for x in d)})"

    L.append("| more than it gives scratch (per draw; a description) | " + " | ".join(beyond(i) for i in inits) + " |")
    for r in ("slow", "fast"):
        L.append(f"| start minus scratch, both at {RATE[r]} | " + " | ".join("" if i == "scratch" else (f"{f4(kd['vs_scratch'][i][r].get('mean'))} {kd['vs_scratch'][i][r]['reading']}" if kd["vs_scratch"][i][r]["n"] == 3 else "–") for i in inits) + " |")
    L.append("| the first test's difference (start at 0.0003, scratch at 0.002) | " + " | ".join("" if i == "scratch" else (f"{f4(kd['vs_scratch'][i]['first_test_unequal'].get('mean'))} {kd['vs_scratch'][i]['first_test_unequal']['reading']}"
                                                                                                    if "first_test_unequal" in kd["vs_scratch"][i] and kd["vs_scratch"][i]["first_test_unequal"]["n"] == 3 else "–") for i in inits) + " |")
    L.append("| chosen on the k images | " + " | ".join("" if i == "scratch" else (f"{f4(kd['vs_scratch'][i]['chosen'].get('mean'))} {kd['vs_scratch'][i]['chosen']['reading']}" if kd["vs_scratch"][i]["chosen"]["n"] == 3 else "–") for i in inits) + " |")
    return "\n".join(L)


def describe(doc: dict, plan: dict, test: str) -> str:
    """A DESCRIPTION (no reading): the mean over the trainings of a set of its difference to scratch, and the mean over the pairings of two sets, per k and rate; in points (0.01 of Dice)."""
    t = doc["tests"][test]
    ks = ks_with_a_start(t)
    pt = lambda xs: "–" if not xs or any(x is None for x in xs) else f"{100 * sum(xs) / len(xs):+.1f}"  # noqa: E731
    L = ["| in points of Dice, mean over the trainings (a description) | " + " | ".join(f"k = {k}: both at 0.002 / both at 0.0003" for k in ks) + " |", "|---|" + "---|" * len(ks)]
    for sname in plan["sets"][test]:
        L.append(f"| `{sname}`{mark_of(plan, test, sname)} minus scratch | " + " | ".join(f"{pt(t['k'][k]['sets'][sname]['fast_means'])} / {pt(t['k'][k]['sets'][sname]['slow_means'])}" for k in ks) + " |")
    L.append("| scratch at 0.002 minus scratch at 0.0003 | " + " | ".join(pt([t["k"][k]["rate_effect"].get("scratch", {}).get("mean") if t["k"][k]["rate_effect"].get("scratch", {}).get("n") == 3 else None]) for k in ks) + " |")
    for n, (a, b) in enumerate(plan["set_pairs"][test]):
        cells = []
        for k in ks:
            p = t["k"][k]["pairs"][n]
            both = []
            for r in ("fast", "slow"):
                ms = [x.get("mean") if x["n"] == 3 else None for x in p["pairings"][r]]
                both.append(pt(ms) + ("" if "–" == pt(ms) or len(ms) == 1 else f" ({100 * min(ms):+.1f} to {100 * max(ms):+.1f})"))
            cells.append(" / ".join(both))
        L.append(f"| `{a}` minus `{b}` (one draw of each set; range over the pairings of trainings) | " + " | ".join(cells) + " |")
    return "\n".join(L)


def block(md: str, test: str, heading: str) -> str:
    """The block of results.md under the test's title that starts with '### heading' (to the next heading)."""
    title = next((x for x in md.split("\n") if x.startswith("## ") and TEST_WORD[test].split()[0] in x), None)
    if title is None:
        return f"(nothing of {TEST_WORD[test]} was run)"
    part = md.split(title, 1)[1]
    part = part.split("\n## ", 1)[0]
    m = re.search(r"^### " + re.escape(heading) + r".*?$", part, flags=re.M)
    if not m:
        return f"(not run: {TEST_WORD[test]}, {heading})"
    rest = part[m.end():]
    return rest.split("\n### ", 1)[0].strip("\n")


def queue_words() -> str:
    rows = [json.loads(x) for x in (fd_paths.LOGS / "queue_jobs.jsonl").read_text().splitlines()]
    jobs = [r for r in rows if r.get("kind") in ("few", "zero", "tests")]
    ok = [r for r in jobs if r.get("ok")]
    few = [r for r in ok if r["kind"] == "few"]
    gave = [r for r in rows if r.get("kind") == "gave_way"]
    by_k = {k: [r["wall_s"] for r in few if r["k"] == k] for k in (1, 5, 20)}
    spent = sum(r.get("wall_s", 0.0) for r in rows if r.get("kind") not in ("tables", "compare"))
    return (f"{len(few)} trainings, {sum(r['kind'] == 'zero' for r in ok)} jobs of readings and the planted tests with PyTorch: {spent / 60.0:.1f} minutes of jobs in all (the budget was 180); "
            f"{sum(not r.get('ok') for r in jobs)} failed; {len(gave)} were ended in their first seconds because another process with PyTorch had started in the same moment, and run again. "
            "A training took " + ", ".join(f"{min(v):.0f} to {max(v):.0f} s at k = {k}" for k, v in by_k.items() if v) + f". The largest process: {max(r['peak_rss_mb'] for r in jobs):.0f} MB. "
            f"First job ended {min(r['ended'] for r in jobs)} UTC, last {max(r['ended'] for r in jobs)} UTC.")


def cut_words(plan: dict) -> str:
    missing: dict[str, int] = {}
    for j in fd_plan.jobs(plan):
        if not all((fd_paths.RUNS / f"{n}.json").exists() for n in j["records"]):
            missing[j["block"]] = missing.get(j["block"], 0) + 1
    ends = [x for x in (fd_paths.LOGS / "queue.log").read_text().splitlines() if "queue ended (" in x]
    spent = sum(json.loads(x).get("wall_s", 0.0) for x in (fd_paths.LOGS / "queue_jobs.jsonl").read_text().splitlines() if json.loads(x).get("kind") not in ("tables", "compare")) / 60.0
    if not missing:
        return f"Nothing: every block of the plan was run ({spent:.1f} minutes of jobs of the {plan['budget_minutes']} of the budget)."
    why = ends[-1].split("queue ended (", 1)[1].split("): ", 1)[0] if ends else "the queue has not ended"
    return ("NOT RUN: " + "; ".join(f"the block '{b}' ({n} jobs)" for b, n in missing.items()) + f". The queue's own words at its end: \"{why}\". The jobs took longer than the plan assumed "
            "(the planned seconds were the first test's; the machine was busier), so the minutes ran out before the plan did. Nothing was run in another order to mend it, and nothing is said about what was not run.")


def check_words() -> str:
    c = json.loads((fd_paths.REAL_ROOT / "check.json").read_text())
    a = c["audit"]
    return (f"- The second computation (`code/fe_check.py`, code of its own: it imports nothing of the table maker or of the first test's rule): {sum(c['agree'].values())} values agree with `results.json` "
            f"({', '.join(f'{v} {k}' for k, v in c['agree'].items())}); {len(c['differ'])} differ.\n"
            f"- Its audit of the records: {a['files']} files, {a['trainings']} trainings and {a['readings']} readings, each a cell of the plan with the plan's images, steps, rate, seed and saved network; "
            f"{a['versions_of_the_code']} version(s) of the code; faults: {len(a['faults'])}; records that overlap in time: {len(a['records_that_overlap_in_time'])}; "
            f"the first record started {a['first_record_started_s_after_the_addendum']} s after the addendum was fixed; files under build/ that could hold a network, an array or a picture: "
            f"{len(a['files_that_could_hold_a_network_or_an_array'])} of {a['files_under_build']}. The first test's cells made again, by this code: "
            + "; ".join(f"{TEST_WORD[t]} {v}" for t, v in a["first_test_cells_made_again"].items()) + ".")


def arm_words(doc: dict, plan: dict, test: str, k: str, init: str, rate: str) -> str:
    """Second builder, 14:29 UTC: one arm of one cell as a table row, from results.json (for a k at which one arm was run)."""
    a = doc["tests"][test]["k"][k]["arms"][init][rate]
    head = "| arm | Dice on the validation part (mean ± SD; draw 0 / 1 / 2) | thresholds | score on the k trained images | end loss | marked share |"
    row = (f"| {'from scratch' if init == 'scratch' else init} at {RATE[rate]} | {a['mean']:.4f} ± {a['sd']:.4f} ({' / '.join(f'{x:.4f}' for x in a['per_draw'])}) | "
           f"{' / '.join(str(x) for x in a['thresholds'])} | {a['fit']:.4f} | {a['end_loss']:.4f} | {a['marked']:.3f} |")
    return "\n".join([head, "|---|---|---|---|---|---|", row])


def second_words() -> str:
    """Second builder, 14:15 UTC: what its own computation (code/fe_second.py -> second.json) found, in a fixed form of words."""
    s = json.loads((fd_paths.REAL_ROOT / "second.json").read_text())
    a, c = s["A"], s["C"]
    blocks = c["records_by_block"]
    whole = sum(v.split(" of ")[0] == v.split(" of ")[1] for v in blocks.values())
    return (f"- The second builder's computation (`code/fe_second.py`, code of its own: it imports nothing of the table maker, of the first test's rule or of `fe_check.py`; written after numbers were seen). "
            f"Part A, the tables 'start by rate' of ROSE-1 superficial and Giarratano, in which this experiment's means stand beside the two earlier experiments' and which `fe_check.py` does not cover: "
            f"{a['agree']} values agree with `results.json` (the means and the experiment each comes from, what the higher rate gives, a start against scratch at each rate, the first test's unequal difference, "
            f"the readings, the marks and the daggers); {len(a['differ'])} differ. Part B, the ranges, counts and means that sections 0, 6 and 9 state: computed from the records and held against the text by eye, sentence by sentence. "
            f"Part C: {c['trainings_with_a_record']} of the {c['trainings_planned']} planned trainings and {s['readings']} readings have a record; {whole} of the {len(blocks)} blocks are whole and the others have none "
            f"({', '.join(k.split(':')[0] for k, v in blocks.items() if v.split(' of ')[0] == '0')}); records that are no cell of the plan: {len(c['records_that_are_no_cell_of_the_plan'])}; "
            f"records that overlap in time: {len(c['records_that_overlap_in_time'])}; versions of the code among the records: {c['versions_of_the_code']}; first record started {c['first_and_last_record'][0]} UTC, last ended {c['first_and_last_record'][1]} UTC.")


def main() -> int:
    plan, sha = fd_plan.load()
    doc = json.loads(fd_paths.RESULTS_JSON.read_text())
    if sys.argv[1:] == ["reading"]:
        print(reading(doc, plan))
        return 0
    md = fd_paths.RESULTS_MD.read_text()
    text = (fd_paths.REAL_ROOT / "answer_src.md").read_text()
    for part in ("SECTION0", "RAN", "AFTER"):  # the three parts of the text that were written after the numbers: answer_section0.md, answer_ran.md, answer_after.md
        text = text.replace(f"<<{part}>>", (fd_paths.REAL_ROOT / f"answer_{part.lower()}.md").read_text().strip("\n"))
    text = text.replace("<<READING>>", reading(doc, plan)).replace("<<CHECK>>", check_words()).replace("<<QUEUE>>", queue_words()).replace("<<CUT>>", cut_words(plan)).replace("<<SHA>>", sha)
    text = text.replace("<<SECOND-CHECK>>", second_words())
    text = re.sub(r"<<BLOCK (\w+) \| ([^>]+)>>", lambda m: block(md, m.group(1), m.group(2)), text)
    text = re.sub(r"<<BYRATE (\w+) (\d+)>>", lambda m: by_rate(doc, plan, m.group(1), m.group(2)), text)
    text = re.sub(r"<<OVERVIEW (\w+)>>", lambda m: overview(doc, plan, m.group(1)), text)
    text = re.sub(r"<<DESCRIBE (\w+)>>", lambda m: describe(doc, plan, m.group(1)), text)
    text = re.sub(r"<<ARM (\w+) (\d+) (\w+) (\w+)>>", lambda m: arm_words(doc, plan, m.group(1), m.group(2), m.group(3), m.group(4)), text)
    left = re.findall(r"<<[^>]+>>", text)
    (fd_paths.REAL_ROOT / "answer.md").write_text(text)
    print(f"answer.md written ({len(text)} characters); placeholders left: {left}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

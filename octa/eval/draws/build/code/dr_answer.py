"""Builds ../answer.md: the tables and the reading by code from ../results.json, the sentences by hand from ../answer_src.md. No PyTorch.

    python -I -B dr_answer.py

answer_src.md holds the hand-written parts between lines `<!-- PART name -->`; a line `@@NAME@@` in it is replaced by
a block that is computed here (TABLES, READING, RUN, ROWS). The section called the reading is made here from the
words of results.json and the sentences that the addendum (section 5) fixed for each outcome: nothing in it is
written after the fact.
"""
from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fd_paths  # noqa: E402
import fd_plan  # noqa: E402

TEST = "octa500_3m"
KS = (1, 5, 20)
RATES = (("fast", 0.002), ("slow", 0.0003))


def f(x: float | None) -> str:
    return "-" if x is None else f"{x:+.4f}"


def fl(xs: list[float]) -> str:
    return ", ".join(f(x) for x in xs)


def rng(pair: list[float]) -> str:
    return f"{pair[0]:+.4f} to {pair[1]:+.4f}"


def labels(k: int) -> str:
    return f"{k} label{'s' if k > 1 else ''}"


def tables(doc: dict, plan: dict) -> str:
    L: list[str] = []
    add = L.append
    z = doc["zero_label"]
    add("**Table 1. Null minus U, beside what two trainings of one draw lie apart and beside the floor.** Dice, ten validation eyes of OCTA-500 3 mm; D is the mean over the trainings of each set and over the three draws of the k labelled images.")
    add("")
    add("| k | rate | D = null minus U | the three draws of the labelled images | D without one validation image | W: largest difference between two trainings of one draw | floor | by the rule | marks |")
    add("|---|---|---|---|---|---|---|---|---|")
    if z:
        d = z["null_minus_U"]
        add(f"| no label | - | {f(d['mean'])} | - | {rng(d['range_without_one_image'])} | {z['W_0']:.4f} | 0.010 | no word (no draws of labelled images) | |")
    for k in KS:
        for v, lr in RATES:
            r = doc["cells"][f"{v}|{k}"].get("reading")
            if not r:
                add(f"| {k} | {lr} | not run | | | | | no reading | |")
                continue
            add(f"| {k} | {lr} | **{f(r['mean'])}** | {fl(r['per_draw'])} | {rng(r['range_without_one_image'])} | {r['W']:.4f} | 0.010 | **{r['word']}** | {', '.join(r['marks'])} |")
    add("")
    add("| k | both rates |")
    add("|---|---|")
    for k in KS:
        add(f"| {k} | **{doc['after_k'][str(k)]['word']}** |")
    add("")
    add("**Table 2. Every single value: a training of the null set minus a training of U** (mean over the three draws of the labelled images).")
    add("")
    for k in KS:
        for v, lr in RATES:
            r = doc["cells"][f"{v}|{k}"].get("reading")
            if not r:
                continue
            add(f"k = {k}, {lr}: " + "; ".join(f"{key.replace(' minus ', ' - ')} {f(x['mean'])}" for key, x in r["singles"].items()) + ".")
            add("")
    add("**Table 3. What the trainings of ONE draw lie apart** (mean over the three draws of the labelled images; W is the largest of them).")
    add("")
    add("| k | rate | U: s0 - s1, s0 - s2, s1 - s2 | null: s0 - s1, s0 - s2, s1 - s2 | W |")
    add("|---|---|---|---|---|")
    if z:
        w = z["within"]
        add("| no label | - | " + ", ".join(f(w[x]) for x in w if x.startswith("U")) + " | " + ", ".join(f(w[x]) for x in w if x.startswith("null")) + f" | {z['W_0']:.4f} |")
    for k in KS:
        for v, lr in RATES:
            r = doc["cells"][f"{v}|{k}"].get("reading")
            if r:
                add(f"| {k} | {lr} | " + ", ".join(f(x["mean"]) for x in r["within"] if x["set"] == "U") + " | " + ", ".join(f(x["mean"]) for x in r["within"] if x["set"] == "null") + f" | {r['W']:.4f} |")
    add("")
    add("**Table 4. Each set against training from scratch at the same rate** (the mean gain of the set; in brackets the first test's rule for each of its trainings: up, down or nothing), "
        "so that the size of a draw can be held against the size of a gain. G(null) minus G(U) is D of table 1.")
    add("")
    add("| k | rate | scratch (Dice) | U minus scratch | null minus scratch | earlier minus scratch | the same word for U and null? |")
    add("|---|---|---|---|---|---|---|")
    for k in KS:
        for v, lr in RATES:
            c = doc["cells"][f"{v}|{k}"]
            sa = c.get("set_against_scratch")
            if not sa:
                continue
            cell = lambda s: "not run" if s not in sa else f"{f(sa[s]['gain'])} [{', '.join(sa[s]['readings'].values())}]: {sa[s]['reading']}"  # noqa: E731
            hang = c.get("reading_against_scratch_hangs_on_the_draw")
            add(f"| {k} | {lr} | {c['scores']['scratch']['mean']:.4f} | {cell('U')} | {cell('null')} | {cell('earlier')} | {'-' if hang is None else 'NO: it hangs on the draw' if hang else 'yes'} |")
    add("")
    add("**Table 5. The earlier set of other eyes beside the two (a description; no word is formed).**")
    add("")
    add("| k | rate | earlier minus U (the three draws of the labelled images; without one validation image) | earlier minus null | its two trainings apart |")
    add("|---|---|---|---|---|")
    if z:
        add(f"| no label | - | {f(z['earlier_minus_U']['mean'])} ({rng(z['earlier_minus_U']['range_without_one_image'])}) | {f(z['earlier_minus_null']['mean'])} ({rng(z['earlier_minus_null']['range_without_one_image'])}) | {f(z['earlier_within'])} |")
    for k in KS:
        for v, lr in RATES:
            e = doc["cells"][f"{v}|{k}"].get("earlier")
            if e:
                add(f"| {k} | {lr} | {f(e['minus_U']['mean'])} ({fl(e['minus_U']['per_draw'])}; {rng(e['minus_U']['range_without_one_image'])}) | "
                    f"{f(e['minus_null']['mean'])} ({fl(e['minus_null']['per_draw'])}; {rng(e['minus_null']['range_without_one_image'])}) | {f(e['within'][0]['mean'])} |")
    add("")
    add("**Table 6. The yardsticks that were known before** (the first test, OCTA-500, every start trained further at 0.0003; mean over its three draws of the labelled images), beside |D| at 0.0003.")
    add("")
    first = plan["known_before"]["first_test_octa500_3m"]
    names = [n for n in first["1"]["pairs"]]
    add("| | k = 1 | k = 5 | k = 20 |")
    add("|---|---|---|---|")
    add("| **this experiment: null minus U at 0.0003** | " + " | ".join(f(doc["cells"][f"slow|{k}"]["reading"]["mean"]) if doc["cells"][f"slow|{k}"].get("reading") else "not run" for k in KS) + " |")
    add("| this experiment: null minus U at 0.002 | " + " | ".join(f(doc["cells"][f"fast|{k}"]["reading"]["mean"]) if doc["cells"][f"fast|{k}"].get("reading") else "not run" for k in KS) + " |")
    for n in names:
        add(f"| first test: {n}{' (unequal rates)' if 'scratch' in n else ''} | " + " | ".join(f"{first[str(k)]['pairs'][n]['mean']:+.4f}" for k in KS) + " |")
    add("| the floor of the few-label tables | 0.010 | 0.010 | 0.010 |")
    add("")
    add("**Table 7. Descriptions fixed in the addendum (4.7); none makes a word.**")
    add("")
    add("| k | rate | seed by seed (null s i minus U s i; their mean) | share of the difference with no label that is left | Welch test of the per-training means | rough count of draws per set for a difference of 0.010 |")
    add("|---|---|---|---|---|---|")
    for k in KS:
        for v, lr in RATES:
            c = doc["cells"][f"{v}|{k}"]
            if not c.get("reading"):
                continue
            w = c.get("welch")
            add(f"| {k} | {lr} | " + ", ".join(f(x["mean"]) for x in c["seed_by_seed"]["pairs"].values()) + f"; {f(c['seed_by_seed']['mean'])} | {c.get('share_of_the_difference_with_no_label', float('nan')):+.2f} | "
                + (f"t = {w['t']:+.2f}, {w['df']:.1f} df, p = {w['p_two_sided']:.3f}" if w else "not given (two trainings each)") + f" | {c['rough_count_of_draws_for_the_floor']} |")
    return "\n".join(L)


def reading(doc: dict) -> str:
    L: list[str] = []
    add = L.append
    for k in KS:
        a = doc["after_k"][str(k)]
        parts = []
        for v, lr in RATES:
            r = doc["cells"][f"{v}|{k}"].get("reading")
            if not r:
                parts.append(f"At {lr}: not run or incomplete; no reading.")
                continue
            parts.append(f"At {lr}: null minus U is {f(r['mean'])} (the three draws of the labelled images: {fl(r['per_draw'])}; without one validation image {rng(r['range_without_one_image'])}; "
                         f"{r['trainings_each']} trainings of each draw). The largest difference between two trainings of one draw is {r['W']:.4f} ({r['W_pair']}); the floor is 0.010. "
                         f"By the rule: **{r['word']}**" + (f" ({r['why']})" if r["why"] else "") + ("; marked " + ", ".join(r["marks"]) if r["marks"] else "") + ".")
        add(f"- **k = {k}.** " + " ".join(parts) + f" Over both rates: **{a['word']}**.")
        w = a["word"]
        if w.startswith("no difference"):
            add(f"  What the addendum (section 5) fixed for this outcome: this pair of draws shows, with {labels(k)}, no difference above what two trainings of one draw lie apart and above the floor, at either rate. "
                f"At this k the pair gives no reason against reading, from one draw each, a difference between two simulated starts that passes the first test's rule (one sign, mean above spread, 0.010 or more); "
                "a difference under the floor stays unread, as before. It does not say that draws do not differ after labels.")
        elif w.startswith("the draws differ"):
            add(f"  What the addendum (section 5) fixed for this outcome: with {labels(k)} the score still hangs on which draw of the simulated set the network was pre-trained on. At this k simulated starts cannot be ranked from one draw each; "
                "a later comparison at this k needs several draws of every set (at least three) and its floor from the scatter between them.")
        elif w == "it depends on the rate":
            add("  What the addendum (section 5) fixed for this outcome: at the rate at which the draws differ no ranking of simulated starts from one draw each; at the other rate as for 'no difference that can be read'.")
    hang = [(k, lr) for k in KS for v, lr in RATES if doc["cells"][f"{v}|{k}"].get("reading_against_scratch_hangs_on_the_draw")]
    read = [(k, lr) for k in KS for v, lr in RATES if "reading_against_scratch_hangs_on_the_draw" in doc["cells"][f"{v}|{k}"]]
    if read:
        add("- **'Start minus training from scratch'** (addendum 4.6): the reading of the set U against scratch and that of the null set are "
            + ("the same word at every k and rate that was run: in this pair the first test's kind of reading did not hang on the draw of the start." if not hang else
               "two different words at " + "; ".join(f"k = {k}, {lr}" for k, lr in hang) + f" ({len(hang)} of {len(read)} cells): there the first test's kind of reading hangs on the draw of the start."))
    z = doc["zero_label"]
    if z:
        d = z["null_minus_U"]
        add(f"- **With no label** (no word; addendum 4.3): null minus U is {f(d['mean'])} (without one validation image {rng(d['range_without_one_image'])}); the largest difference between two trainings of one draw is {z['W_0']:.4f}; "
            f"it is {'larger' if d['larger_than_W_0'] else 'not larger'} than that and {'not under' if d['not_under_the_floor'] else 'under'} the floor of 0.010.")
    return "\n".join(L)


def run_facts(doc: dict) -> str:
    rows = [json.loads(x) for x in (fd_paths.LOGS / "queue_jobs.jsonl").read_text().splitlines()]
    jobs = [r for r in rows if r.get("kind") in ("few", "zero", "tests")]
    few = [r for r in jobs if r["kind"] == "few" and r.get("ok")]
    spent = sum(r["wall_s"] for r in rows if r.get("kind") not in ("tables", "compare"))
    by_k = {k: [r["wall_s"] for r in few if r["k"] == k] for k in KS}
    ends = sorted(r["ended"] for r in jobs)
    gave = sum(1 for r in rows if r.get("kind") == "gave_way")
    beside = [r["id"] for r in rows if r.get("other_pytorch_processes_seen_beside_it") and r.get("kind") != "gave_way"]
    failed = [r["id"] for r in rows if r.get("kind") in ("few", "zero", "tests", "compare") and not r.get("ok")]
    return (f"{len(few)} trainings have a record ({doc['trainings_with_a_record']} of {doc['trainings_planned']} planned), each one process, one at a time, at nice 5 with one thread; "
            + ", ".join(f"k = {k}: {len(ws)} of {statistics.median(ws):.0f} s (median; {min(ws):.0f} to {max(ws):.0f})" for k, ws in by_k.items() if ws)
            + f". The queue spent {spent / 60.0:.1f} minutes of jobs (budget 150); its jobs ended between {ends[0][11:]} and {ends[-1][11:]} UTC on 4 December. "
            + f"Jobs that failed: {failed or 'none'}. Jobs that gave way in their first seconds to another process with PyTorch: {gave}. Jobs beside which another process with PyTorch was seen later: {beside or 'none'}. "
            + "Blocks: " + "; ".join(f"{name.split(':')[0]} {b['with_a_record']} of {b['planned']}" for name, b in doc["blocks"].items()) + ".")


def main() -> int:
    plan, sha = fd_plan.load()
    doc = json.loads(fd_paths.RESULTS_JSON.read_text())
    assert doc["addendum_sha256"] == sha
    src = (fd_paths.ROOT / "answer_src.md").read_text()
    blocks = {"TABLES": tables(doc, plan), "READING": reading(doc), "RUN": run_facts(doc), "SHA": sha,
              "CHECK": (lambda c: f"{c['trainings_with_a_record']} trainings; differences to results.json: {len(c['differences_to_results_json'])}")(json.loads((fd_paths.ROOT / "check.json").read_text()))}
    out = src
    for name, text in blocks.items():
        out = out.replace(f"@@{name}@@", text)
    if "@@" in out:
        left = sorted({x.split("@@")[0] for x in out.split("@@")[1::2]})
        print(f"NOT WRITTEN: places that were not filled: {left}")
        return 1
    (fd_paths.ROOT / "answer.md").write_text(out)
    print(f"wrote {fd_paths.ROOT / 'answer.md'}: {len(out)} characters")
    return 0


if __name__ == "__main__":
    sys.exit(main())

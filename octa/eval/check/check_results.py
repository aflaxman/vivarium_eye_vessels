"""Audit: results.json recomputed from the run records with the audit's own lines.

    python -I check_results.py

Every row of results.json is looked up in runs/, its means and standard deviations are computed
again from the per-image values (single runs) or the per-draw means (few labels), and the
few-label gains and the paired differences are made again. Also: the rows of the builder's
summary (logs/answer_rows_with_notes.json) against results.json.
"""
from __future__ import annotations

import json
import re
import statistics as st
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent.parent
doc = json.loads((EVAL / "results.json").read_text())
runs = EVAL / "runs"
bad: list[str] = []
n_values = 0


def close(a: float, b: float, tol: float = 1e-9) -> bool:
    return abs(a - b) <= tol


def per_image(rec: dict, key: str) -> list[float]:
    return [r[key] for r in rec["per_image"] if key in r]


for group in ("main", "octa500"):
    for test, block in doc[group].items():
        if (group == "octa500") != test.startswith("octa500"):
            bad.append(f"{test} is in block {group}")
        for row in block["rows"] + block.get("extra_rows", []):
            rec = json.loads((runs / f"{row['run']}.json").read_text())
            if rec["test_set"] != test:
                bad.append(f"{row['run']}: record of another test set")
            for key, ms in row["scores"].items():
                v = per_image(rec, key)
                n_values += 2
                if not (close(ms["mean"], st.fmean(v)) and close(ms["sd"], st.stdev(v)) and ms["n"] == len(v)):
                    bad.append(f"{test} / {row['method']} / {key}: {ms} against mean {st.fmean(v)} sd {st.stdev(v)} n {len(v)}")
        for row in block["few_labels"]:
            recs = [json.loads((runs / f"few__{test}__{row['net']}__k{row['k']}__d{d}__{row['init']}.json").read_text()) for d in row["draws"]]
            for key, ms in row["scores"].items():
                means = [st.fmean(per_image(r, key)) for r in recs]
                n_values += 2
                if not (close(ms["mean"], st.fmean(means)) and close(ms["sd"], st.stdev(means)) and ms["n"] == len(means)):
                    bad.append(f"{test} / {row['method']} / {key}")
        for g in block["few_label_gains"]:
            for key, gs in g["gain"].items():
                d = []
                for draw in range(g["n"]):
                    a = json.loads((runs / f"few__{test}__{g['net']}__k{g['k']}__d{draw}__{g['init']}.json").read_text())
                    b = json.loads((runs / f"few__{test}__{g['net']}__k{g['k']}__d{draw}__scratch.json").read_text())
                    d.append(st.fmean(per_image(a, key)) - st.fmean(per_image(b, key)))
                n_values += 2
                if not (close(gs["mean"], st.fmean(d)) and close(gs["sd"], st.stdev(d))):
                    bad.append(f"{test} / gain k={g['k']} / {key}")
        # paired differences, made again: which rows are meant is read from the names
        primary = block["primary"]
        rows = block["rows"]
        filters = [r for r in rows if r["stage"] == "filter"]
        best_f = max(filters, key=lambda r: r["scores"][primary]["mean"])
        for pd in block["paired_differences"]:
            net = pd["a"].split(",")[0]
            pick = {"earlier simulator only": lambda: next(r for r in rows if r["stage"] == "simulated" and r["net"] == net and "'kreitner'" in r["method"]),
                    "all real labels": lambda: next(r for r in rows if r["stage"] == "supervised" and r["net"] == net)}
            a = pick[pd["a"].split(", ")[1]]()
            b = best_f if pd["b"].startswith("best filter") else pick["all real labels"]()
            ra, rb = (json.loads((runs / f"{r['run']}.json").read_text()) for r in (a, b))
            da = {x["sid"]: x[primary] for x in ra["per_image"]}
            db = {x["sid"]: x[primary] for x in rb["per_image"]}
            d = [da[s] - db[s] for s in sorted(da)]
            n_values += 3
            if not (close(pd["primary"]["mean"], st.fmean(d)) and close(pd["primary"]["sd"], st.stdev(d)) and pd["primary"]["a_better_on"] == sum(x > 0 for x in d)):
                bad.append(f"{test} / paired {pd['a']} - {pd['b']}")
print(f"results.json: {n_values} means, standard deviations and counts recomputed from the records; {len(bad)} differ")
for b in bad[:20]:
    print("   DIFFERS", b)

# the builder's summary rows against results.json
rows_file = EVAL / "logs" / "answer_rows_with_notes.json"
ans = json.loads(rows_file.read_text())
ans = ans["results"] if isinstance(ans, dict) else ans
n_ok = n_bad = 0
for r in ans:
    test = r["test_set"]
    block = doc["octa500" if test.startswith("octa500") else "main"][test]
    m = re.match(r"unet, (\d+) real images?: from scratch \| after", r["method"])
    if m:
        k = int(m.group(1))
        sc = next(x for x in block["few_labels"] if x["k"] == k and x["init"] == "scratch")
        pr = next(x for x in block["few_labels"] if x["k"] == k and x["init"] == "kreitner")
        want = " | ".join(f"{x['scores']['dice']['mean']:.3f} +- {x['scores']['dice']['sd']:.3f}" for x in (sc, pr))
        want_c = " | ".join(f"{x['scores']['cldice']['mean']:.3f} +- {x['scores']['cldice']['sd']:.3f}" for x in (sc, pr))
    else:
        row = next((x for x in block["rows"] + block.get("extra_rows", []) if x["method"] == r["method"]), None)
        if row is None:
            n_bad += 1
            print("   summary row without a row in results.json:", test, r["method"])
            continue
        want = f"{row['scores']['dice']['mean']:.3f} +- {row['scores']['dice']['sd']:.3f}"
        want_c = f"{row['scores']['cldice']['mean']:.3f} +- {row['scores']['cldice']['sd']:.3f}"
    if r["dice"] == want and r["cldice"] == want_c:
        n_ok += 1
    else:
        n_bad += 1
        print("   summary row differs:", test, r["method"], r["dice"], "against", want, "|", r["cldice"], "against", want_c)
print(f"builder's summary ({rows_file.name}): {n_ok} rows agree with results.json in Dice and clDice, {n_bad} do not")
sys.exit(1 if bad or n_bad else 0)

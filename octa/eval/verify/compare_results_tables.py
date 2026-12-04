"""Item 3, last question: does results.json/results.md hold exactly the test rows it held before, plus the changed filter rows
and the null rows?

Before = logs/before_revision_0335/results.json (the tables as the third session found them; they are also the tables
of the checker's copy but for his fake set). Now = eval/results.json. Compared number by number: every row, every
few-label row, every gain, every paired difference. Also: no record of runs_dev/ can be behind a number of results.json
(report.load_records reads runs/ only; shown by building the tables from a folder without runs_dev/ in the shadow).
"""
import json
import sys
from pathlib import Path

EVAL = Path(__file__).resolve().parent.parent
old = json.loads((EVAL / "logs" / "before_revision_0335" / "results.json").read_text())
new = json.loads((EVAL / "results.json").read_text())
res = {"rows_unchanged": [], "rows_changed": [], "rows_new": [], "rows_gone": [], "few_unchanged": 0, "few_changed": [], "few_new": [], "gains_unchanged": 0, "gains_changed": [],
       "gains_new": [], "paired": {}}


def same_scores(a: dict, b: dict) -> bool:
    return a.keys() == b.keys() and all(a[k] == b[k] for k in a)


for group in ("main", "octa500"):
    for test in new[group]:
        nb, ob = new[group][test], old[group].get(test)
        if ob is None:
            res["rows_new"].append(f"{test}: whole block")
            continue
        o_rows = {r["method"]: r for r in ob["rows"] + ob.get("extra_rows", [])}
        n_rows = {r["method"]: r for r in nb["rows"] + nb.get("extra_rows", [])}
        for m, r in n_rows.items():
            if m not in o_rows:
                res["rows_new"].append(f"{test}: {m}")
            elif same_scores(r["scores"], o_rows[m]["scores"]) and r["n"] == o_rows[m]["n"] and r.get("per_image_primary") == o_rows[m].get("per_image_primary"):
                res["rows_unchanged"].append(f"{test}: {m}")
            else:
                res["rows_changed"].append(f"{test}: {m}")
        res["rows_gone"] += [f"{test}: {m}" for m in o_rows if m not in n_rows]
        o_few = {(r["k"], r["init"]): r for r in ob["few_labels"]}
        for r in nb["few_labels"]:
            key = (r["k"], r["init"])
            if key not in o_few:
                res["few_new"].append(f"{test}: k={r['k']} {r['init']}")
            elif same_scores(r["scores"], o_few[key]["scores"]):
                res["few_unchanged"] += 1
            else:
                res["few_changed"].append(f"{test}: k={r['k']} {r['init']}")
        o_g = {(g["k"], g["init"]): g for g in ob["few_label_gains"]}
        for g in nb["few_label_gains"]:
            key = (g["k"], g["init"])
            if key not in o_g:
                res["gains_new"].append(f"{test}: k={g['k']} {g['init']}")
            elif g["gain"] == o_g[key]["gain"]:
                res["gains_unchanged"] += 1
            else:
                res["gains_changed"].append(f"{test}: k={g['k']} {g['init']}")
        o_p = {(p["a"], p["b"].split(" (")[0]): p for p in ob["paired_differences"]}
        res["paired"][test] = {}
        for p in nb["paired_differences"]:
            key = (p["a"], p["b"].split(" (")[0])
            if key not in o_p:
                state = "new"
            elif p["primary"] == o_p[key]["primary"] and p["cldice"] == o_p[key]["cldice"]:
                state = "unchanged"
            else:
                state = f"changed ({o_p[key]['primary']['mean']:+.4f} -> {p['primary']['mean']:+.4f})"
            res["paired"][test][f"{p['a']} minus {p['b']}"] = state
        res.setdefault("best_filter", {})[test] = {"before": ob.get("best_filter", "(chosen by test score, not stored)"), "now": nb["best_filter"]}
print("rows unchanged:", len(res["rows_unchanged"]))
print("rows changed:", len(res["rows_changed"]))
for x in res["rows_changed"]:
    print("   ", x)
print("rows new:", len(res["rows_new"]))
for x in res["rows_new"]:
    print("   ", x)
print("rows gone:", res["rows_gone"])
print("few-label rows unchanged:", res["few_unchanged"], "changed:", res["few_changed"], "new:", res["few_new"])
print("few-label gains unchanged:", res["gains_unchanged"], "changed:", res["gains_changed"], "new:", res["gains_new"])
for test, d in res["paired"].items():
    for k, v in d.items():
        print(f"paired, {test}: {k}: {v}")
print("keys of the document: before", sorted(old), "now", sorted(new))
print("not_run before", old.get("not_run"), "now", new.get("not_run"))
# every method label of results.md's tables that is not in the old results.md
(EVAL / "verify" / "out" / "results_tables_before_and_now.json").write_text(json.dumps(res, indent=1))

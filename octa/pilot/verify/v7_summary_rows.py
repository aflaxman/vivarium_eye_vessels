"""The 16 rows of the colleague's structured summary (runs_work/logs/structured_rows.json) against the records.

    python -I v7_summary_rows.py

Every number of every string of every row (score, fractions, the three comparisons with their validation parts) is
made again from the run records with the functions of v1_tables_from_records.py (own code) and compared at its
printed precision. Output: out/v7_summary_rows.json.
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("v1", HERE / "v1_tables_from_records.py")
v1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v1)

NUM = re.compile(r"[-+]?\d+\.\d+|[-+]?\d+")
TEST = {"OCTA-500": "octa500_3m", "ROSE-1 superficial": "rose1_svc", "Giarratano": "giarratano", "ROSE-1 deep": "rose1_dvc"}


def main() -> int:
    rows = json.loads((v1.OCTA / "pilot" / "runs_work" / "logs" / "structured_rows.json").read_text())
    checks = []

    def cell(where: str, printed: str, expected: list[float]) -> None:
        clean = printed.replace("cl-F1@3", "").replace("cl-rec@1", "")
        raw = NUM.findall(clean)
        got = [float(x) for x in raw]
        dec = [len(x.split(".")[1]) if "." in x else 0 for x in raw]
        ok = len(got) == len(expected) and all(abs(g - e) <= 0.5 * 10 ** (-d) + 1e-9 for g, e, d in zip(got, expected, dec))
        checks.append({"where": where, "printed": printed, "computed": expected, "ok": bool(ok)})

    for row in rows:
        test = next(v for k, v in TEST.items() if row["test"].startswith(k))
        prim = v1.PRIMARY[test]
        recs = v1.sim_records(f"pilot_{row['set']}", test)
        rs = list(recs.values())
        filt = v1.best_filter(test)
        ids_all, ids_val = v1.part_ids(filt, "all"), v1.part_ids(filt, "val")
        per = [v1.mean_on(r, prim) for r in rs]
        val = float(np.mean([v1.mean_on(r, prim, "val") for r in rs]))
        if len(rs) > 1:
            exp = [float(np.mean(per))] + [float(s) for s in recs] + per + [100 * (max(per) - min(per)), val]
        else:
            v = v1.per_image(rs[0], prim)
            exp = [per[0], 0.0, float(np.std([v[i] for i in ids_all], ddof=1)), val]
        cell(f"{row['set']} / {test} / score", row["score"], exp)
        m = lambda key: float(np.mean([v1.mean_on(r, key) for r in rs]))  # noqa: E731
        exp = [m("pred_fraction"), m("label_fraction"), float(np.mean([r["sim_label_fraction"] for r in rs]))]
        if test == "rose1_dvc":
            exp += [m("zone_pred_fraction"), m("cl_recall_t1")]
        cell(f"{row['set']} / {test} / fractions", row["predicted_against_labelled_fraction"], exp)
        a = v1.seed_mean_per_image(recs, prim)
        null, earl = v1.sim_records("nullcurves", test), v1.sim_records("kreitner", test)
        for key, b, bar_means, n_seeds in (
                ("against_filter", v1.per_image(filt, prim), [v1.mean_on(filt, prim), v1.mean_on(filt, prim, "val")], None),
                ("against_null", v1.seed_mean_per_image(null, prim), [float(np.mean([v1.mean_on(r, prim, p) for r in null.values()])) for p in ("all", "val")], len(null)),
                ("against_earlier_simulator", v1.seed_mean_per_image(earl, prim), [float(np.mean([v1.mean_on(r, prim, p) for r in earl.values()])) for p in ("all", "val")], len(earl))):
            d, dv = v1.diff(a, b, ids_all), v1.diff(a, b, ids_val)
            exp = [d["mean"], d["sd"], float(d["better"]), float(d["n"]), dv["mean"], float(dv["better"]), float(dv["n"])] + ([float(n_seeds)] if n_seeds else []) + bar_means
            if key == "against_earlier_simulator" and test == "octa500_3m":
                st = v1.sim_records("kreitnerstroke", test)
                exp += [v1.mean_on(st[0], prim), v1.diff(a, v1.per_image(st[0], prim), ids_all)["mean"]]
            cell(f"{row['set']} / {test} / {key}", row[key], exp)
    ok = sum(c["ok"] for c in checks)
    print(f"structured rows: {len(rows)}; strings checked: {len(checks)}; agree: {ok}; numbers: {sum(len(c['computed']) for c in checks)}")
    for c in checks:
        if not c["ok"]:
            print("  DIFFERS:", c["where"], "|", c["printed"], "| computed:", [round(x, 4) for x in c["computed"]])
    (v1.OUT / "v7_summary_rows.json").write_text(json.dumps(checks, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

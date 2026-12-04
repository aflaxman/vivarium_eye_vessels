"""Step 5: the two tables of the reverse test (section 7 of the report) against my own application of the weights.

    python -I v5b_compare.py

My numbers: out/v5/ (v5_reverse_apply.py). A cell agrees when every number of it is within 1.5 units of its last
printed digit. Output: out/v5b_tables.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

V5 = vlib.OUT / "v5"
NUM = re.compile(r"[-+]?\d+\.\d+|[-+]?\d+")


def tables(text: str) -> list[dict]:
    out, cur, h3 = [], None, ""
    for line in text.splitlines():
        if line.startswith("#"):
            h3 = line.lstrip("# ").strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = {"h": h3, "header": cells, "rows": []}
            elif not set("".join(cells)) <= set("-: "):
                cur["rows"].append(cells)
        elif cur is not None:
            out.append(cur)
            cur = None
    return out


def main() -> int:
    checks = []

    def cell(where: str, printed: str, expected: list[float]) -> None:
        raw = NUM.findall(printed)
        got = [float(x) for x in raw]
        dec = [len(x.split(".")[1]) if "." in x else 0 for x in raw]
        ok = len(got) == len(expected)
        worst = 0.0
        if ok:
            for g, e, d in zip(got, expected, dec):
                err = abs(g - e) * 10 ** d
                worst = max(worst, err)
                if err > 1.5:
                    ok = False
        checks.append({"where": where, "printed": printed, "computed": expected, "ok": bool(ok), "deviation_in_last_digits": worst})

    m = lambda s, k: s[k]["mean"]  # noqa: E731
    tabs = tables((vlib.OCTA / "pilot" / "results.md").read_text())
    t1 = next(t for t in tabs if t["h"].startswith("7.1"))
    t2 = next(t for t in tabs if t["h"].startswith("7.2"))
    for row in t1["rows"]:
        if row[0].startswith("REAL"):
            s = json.loads((V5 / "real__octa500_3m.json").read_text())["summary"]
            exp = [[10.0], [m(s, "dice")], [m(s, "cldice")], [m(s, "cl_precision")], [m(s, "cl_recall")], [m(s, "pred_fraction"), m(s, "label_fraction")]]
            for c, e, h in zip(row[1:], exp, t1["header"][1:]):
                cell(f"7.1 / real validation part / {h[:40]}", c, e)
            continue
        d = json.loads((V5 / f"octa500_3m__{row[0]}.json").read_text())
        s = d["summary"]
        exp = [[float(d["n"])], [m(s, "dice"), s["dice"]["sd"]], [m(s, "cldice")], [m(s, "cl_precision")], [m(s, "cl_recall")], [m(s, "pred_fraction"), m(s, "label_fraction")],
               [m(s, "pred_in_large"), m(s, "pred_in_thick_not_large"), m(s, "pred_in_all_only"), m(s, "pred_in_nothing")], [m(s, "large_found")], [m(s, "far_line_share")],
               [m(s, "far_on_thick"), m(s, "far_on_all_only"), m(s, "far_on_nothing")]]
        for c, e, h in zip(row[1:], exp, t1["header"][1:]):
            cell(f"7.1 / {row[0]} / {h[:40]}", c, e)
    for row in t2["rows"]:
        if row[0].startswith("REAL"):
            d = json.loads((V5 / "real__giarratano.json").read_text())
            s, z, b = d["summary"], d["with_the_zone"], d["beside_it"]
            exp = [[9.0], [m(s, "dice")], [m(z, "dice"), float(z["dice"]["n"])], [m(b, "dice"), float(b["dice"]["n"])], [m(s, "cldice")], [m(s, "cl_f1_t1")], [m(s, "pred_fraction"), m(s, "label_fraction")]]
            for c, e, h in zip(row[1:], exp, t2["header"][1:]):
                cell(f"7.2 / real validation part / {h[:40]}", c, e)
            continue
        d = json.loads((V5 / f"giarratano__{row[0]}.json").read_text())
        a, c_, b, w = d["tiles"]["all"], d["tiles"]["centre"], d["tiles"]["beside"], d["whole"]["summary"]
        exp = [[float(d["tiles"]["n"])], [m(a, "dice")], [m(c_, "dice")], [m(b, "dice")], [m(a, "cldice")], [m(a, "cl_f1_t1")], [m(a, "pred_fraction"), m(a, "label_fraction")], [m(a, "precision")],
               [m(a, "recall"), m(a, "recall_wide"), m(a, "recall_capillary")], [m(a, "extra_within_2px_diamond")], [m(a, "grey_capillary_found"), m(a, "grey_capillary_missed")],
               [m(w, "dice"), m(w, "pred_fraction"), m(w, "label_fraction")]]
        for c, e, h in zip(row[1:], exp, t2["header"][1:]):
            cell(f"7.2 / {row[0]} / {h[:40]}", c, e)
        checks[-2]["note"] = f"with a square of 5 x 5 instead of two steps of the 4-neighbourhood: {m(a, 'extra_within_2px_square'):.3f}"
    ok = sum(c["ok"] for c in checks)
    print(f"section 7: {ok} of {len(checks)} cells agree; numbers: {sum(len(c['computed']) for c in checks)}; largest deviation {max(c['deviation_in_last_digits'] for c in checks):.2f} units of the last printed digit")
    for c in checks:
        if not c["ok"]:
            print("  DIFFERS:", c["where"], "| printed:", c["printed"], "| mine:", [round(x, 4) for x in c["computed"]], c.get("note", ""))
    # the sentences of section 7 that carry numbers of their own
    for name in ("trees_export_svc", "trees_physics_svc"):
        c_ = json.loads((V5 / f"giarratano__{name}.json").read_text())["tiles"]["centre"]
        print(f"{name}: tile at the fovea: marked {m(c_, 'pred_fraction'):.3f}, labelled {m(c_, 'label_fraction'):.3f} (report: 0.150 / 0.034 and 0.069 / 0.029)")
    for name in ("units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"):
        s = json.loads((V5 / f"octa500_3m__{name}.json").read_text())["summary"]
        print(f"{name}: OCTA-500 network marks {m(s, 'pred_fraction') / m(s, 'label_fraction'):.2f} times the large label; Dice {m(s, 'dice'):.3f}; real validation minus this "
              f"{json.loads((V5 / 'real__octa500_3m.json').read_text())['summary']['dice']['mean'] - m(s, 'dice'):.3f}")
    (vlib.OUT / "v5b_tables.json").write_text(json.dumps(checks, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

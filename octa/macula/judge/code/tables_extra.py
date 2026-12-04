"""Small tables of eye 6001 for the answer (plain Python): the two forms, the probes, another overlap constant.

    python3 code/tables_extra.py        -> out/tables_extra.md
"""
import json
from pathlib import Path

J = Path(__file__).resolve().parents[1]
real = json.loads((J / "harness" / "real_reference.json").read_text())
CIRCLES = ("0.60", "0.80", "1.00", "1.20")
ROWS = [("closed share at the cut that leaves 15 mm/mm2 of line", 3), ("share of the line in links at 14 mm/mm2", 3), ("largest piece, share of the line, at 15 mm/mm2", 3), ("alignment between strands (300 um blocks, 0.3 W)", 3),
        ("the cut that leaves 15 mm/mm2 of line (W)", 3), ("length of line at 0.5 W (mm/mm2)", 1), ("rater's closed share (picture enlarged twice, cut 0.4 W)", 3)]


def load(name):
    p = J / "out" / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def shots(r, device, form):
    try:
        return r["pictures"]["devices"][device][form]
    except (KeyError, TypeError):
        return []


def cells(names, device, form, getter, digits):
    out = []
    for n in names:
        s = shots(load(n), device, form)
        v = mean([getter(x) for x in s]) if s else None
        out.append("-" if v is None else f"{v:.{digits}f}")
    return out


def circ(names, device, form, getter):
    out = []
    for n in names:
        s = shots(load(n), device, form)
        out.append(" / ".join(f"{mean([getter(x, c) for x in s]):.1f}" for c in CIRCLES) if s else "-")
    return out


def table(title, names, heads, device, form):
    lines = ["", f"**{title}**", "", "| quantity | real | " + " | ".join(heads) + " |", "|---|---|" + "---|" * len(heads)]
    for row, digits in ROWS:
        r = real["pictures"][device]["rows"][row]
        lines.append(f"| {row} | {r['median']:.{digits}f} ({r['sd']:.{digits}f}) | " + " | ".join(cells(names, device, form, lambda x: x["rows"].get(row), digits)) + " |")
    for label, getter, block in (("spokes on 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py)", lambda x, c: x["spokes"]["spokes"][c], real["spokes"][device]["spokes"]),
                                 ("straight radial lines (mycount.py)", lambda x, c: x["mycount"]["spokes"][c], real["mycount"][device]["spokes"]),
                                 ("vessels that stand out (spokes.py)", lambda x, c: x["spokes"]["stand_out"][c], real["spokes"][device]["stand_out"]),
                                 ("bright lines at 0.60 of the plateau (mycount.py)", lambda x, c: x["mycount"]["T 0.60"][c], real["mycount"][device]["T 0.60"])):
        lines.append(f"| {label} | " + " / ".join(f"{block[c]['mean']:.1f}" for c in CIRCLES) + " | " + " | ".join(circ(names, device, form, getter)) + " |")
    return lines


out = []
designs = ("spec", "dissolve", "branches")
heads = ["as specified", "dissolve", "branches"]
for device, dn in (("angiovue_3mm", "AngioVue"), ("triton_3mm", "Triton")):
    for form in ("VL", "VLB"):
        out += table(f"Eye 6001, {dn}, form {form}, mean of two acquisitions", [f"{d}_6001" for d in designs], heads, device, form)
out += table("Eye 6001, AngioVue, form VL, drawn without the bed of the nerve fibre layer (probe no_nfl; two acquisitions)", [f"{d}_6001__probe_no_nfl" for d in designs], heads, "angiovue_3mm", "VL")
out += table("Eye 6001, AngioVue, form VL: only the drawn rows of 23.5 um and more and the three beds (probe kept23+no_nfl; two acquisitions)", [f"{d}_6001__probe_kept23+no_nfl" for d in designs], heads, "angiovue_3mm", "VL")
out += table("Eye 6001, AngioVue, form VL: each candidate with and without its own pieces drawn (probe no_own; two acquisitions)", ["dissolve_6001", "dissolve_6001__probe_no_own", "branches_6001", "branches_6001__probe_no_own"], ["dissolve", "dissolve without its stems", "branches", "branches without its branches"], "angiovue_3mm", "VL")
for b in ("0.24", "0.40"):
    out += table(f"Eye 6001, AngioVue, form VL, overlap constant {b} in the place of 0.32 (two acquisitions)", [f"{d}_6001__overlap_{b}" for d in designs], heads, "angiovue_3mm", "VL")
(J / "out" / "tables_extra.md").write_text("\n".join(out) + "\n")
print("\n".join(out))

"""Step 1, the tables of the report that come from the saved weights (sections 6 and 8) against my own numbers.

    python -I v4c_compare_tables.py

The tables are parsed from pilot/results.md; my numbers are those of v4_rescore.py (own readers, own scores, the
weights files of the records). A network loaded from its file differs from the network scored after training by
single pixels at the threshold (v4b_memory_format.py), so a cell agrees here when every number of it is within
1.5 units of its last printed digit; the largest deviation is printed. Also: the summary of what v4 found on
thresholds and on the scores of the records. Output: out/v4c_tables.json.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib  # noqa: E402

V4 = vlib.OUT / "v4"
NUM = re.compile(r"[-+]?\d+\.\d+|[-+]?\d+")
TESTS = {"OCTA-500": "octa500_3m", "ROSE-1 superficial": "rose1_svc", "Giarratano": "giarratano", "ROSE-1 deep": "rose1_dvc"}
TAGS = {"NULL SET": "nullcurves", "earlier simulator": "kreitner", "earlier simulator's pictures, stroke label": "kreitnerstroke"}


def tables(text: str) -> list[dict]:
    out, cur, h2, h3 = [], None, "", ""
    for line in text.splitlines():
        if line.startswith("## "):
            h2, h3 = line[3:].strip(), ""
        elif line.startswith("### "):
            h3 = line[4:].strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = {"h2": h2, "h3": h3, "header": cells, "rows": []}
            elif not set("".join(cells)) <= set("-: "):
                cur["rows"].append(cells)
        elif cur is not None:
            out.append(cur)
            cur = None
    return out


def main() -> int:
    docs = {}
    for p in sorted(V4.glob("dev__sim__*.json")):
        d = json.loads(p.read_text())
        docs[(d["tag"], d["test"], d["seed"])] = d
    checks = []

    def cell(where: str, printed: str, expected: list[float]) -> None:
        raw = NUM.findall(printed)
        got = [float(x) for x in raw]
        dec = [len(x.split(".")[1]) if "." in x else 0 for x in raw]
        ok = len(got) == len(expected) and all(e is not None for e in expected)
        worst = 0.0
        if ok:
            for g, e, d in zip(got, expected, dec):
                err = abs(g - e) * 10 ** d  # in units of the last printed digit
                worst = max(worst, err)
                if err > 1.5:
                    ok = False
        checks.append({"where": where, "printed": printed, "computed": expected, "ok": bool(ok), "deviation_in_last_digits": worst})

    for t in tables((vlib.OCTA / "pilot" / "results.md").read_text()):
        sec = t["h2"].split(".")[0]
        test = next((v for k, v in TESTS.items() if t["h3"].startswith(k)), None)
        if sec not in ("6", "8") or test is None or t["header"][0] != "trained on":
            continue
        for row in t["rows"]:
            name = row[0].strip("*")
            tag = TAGS.get(name, f"pilot_{name}")
            d = docs.get((tag, test, int(row[1])))
            where = f"{sec} {test} / {name} s{row[1]}"
            if d is None:
                checks.append({"where": where, "printed": row[0], "computed": None, "ok": False, "deviation_in_last_digits": None})
                continue
            s = d["summary"]
            if sec == "6":
                best = d["best_of_the_grid"]
                exp = [[d["set_label_fraction"]["mine"]], [s["pred_fraction"]], [s["label_fraction"]], [d["reproduce"]["primary_mean_mine"], d["threshold_of_the_record"]],
                       [best["mean"], best["threshold"]], [s["break_even_dice"]], [s["ceiling"]], [s["line_marked_not_labelled"]], [s["line_labelled_missed"]]]
            else:
                exp = [[s["surplus_share_of_marks"]], [s["surplus_within_2px_of_label"]], [s["missing_share_of_label"]], [s["missing_within_2px_of_mark"]], [s["extra_lines_hanging"]],
                       [s["grey_line_marked_and_labelled"], s["grey_line_marked_not_labelled"], s["grey_line_labelled_missed"], s["grey_background"]]]
                if test == "rose1_svc":
                    exp += [[s["thick_found"]], [s["thin_only_found_1px"]], [s["marks_in_thick"], s["marks_on_thin_only"], s["marks_elsewhere"]]]
                if test == "rose1_dvc":
                    exp += [[s["zone_share"]], [s["marks_inside_zone"]], [s["marked_inside_zone"], s["marked_outside_zone"]]]
            for c, e, h in zip(row[2:], exp, t["header"][2:]):
                cell(f"{where} / {h[:60]}", c.replace("cl-F1@3", ""), e)

    by: dict[str, list] = {}
    for c in checks:
        k = c["where"].split(" / ")[0]
        by.setdefault(k, [0, 0, 0.0])
        by[k][0] += c["ok"]
        by[k][1] += 1
        by[k][2] = max(by[k][2], c["deviation_in_last_digits"] or 0.0)
    for k, (a, b, w) in by.items():
        print(f"section {k:14s}: {a:3d} of {b:3d} cells agree; largest deviation {w:.2f} units of the last printed digit")
    print(f"ALL: {sum(c['ok'] for c in checks)} of {len(checks)} cells; numbers: {sum(len(c['computed'] or []) for c in checks)}")
    for c in checks:
        if not c["ok"]:
            print("  DIFFERS:", c["where"], "| printed:", c["printed"], "| mine:", [round(x, 4) if x is not None else None for x in (c["computed"] or [])])

    # what v4 found on thresholds and on the scores of the records
    pilot = {k: d for k, d in docs.items() if k[0].startswith("pilot_")}
    print(f"\nnetworks applied again: {len(docs)} ({len(pilot)} of the pilot, {len(docs) - len(pilot)} of the bar)")
    print("threshold chosen again on the simulated validation pictures equals the record's:", sum(d["threshold"]["same"] for d in docs.values()), "of", len(docs))
    print("largest difference of its score there (pilot):", f"{max(abs(d['threshold']['score_difference']) for d in pilot.values()):.2e}",
          "| records whose score there differs by more than 1e-4 (the harness would refuse the saved network):",
          [d["record"] for d in pilot.values() if abs(d["threshold"]["score_difference"]) > 1e-4])
    print("label fraction of the set's training target, mine against the record: largest difference", f"{max(abs(d['set_label_fraction']['mine'] - d['set_label_fraction']['record']) for d in docs.values()):.1e}")
    for keys, what in ((("dice", "pred_fraction", "label_fraction"), "Dice and the two fractions"), (None, "every score")):
        worst = max(max(v for k, v in d["reproduce"].items() if (keys is None and k not in ("largest", "primary_mean_mine", "primary_mean_record")) or (keys and k in keys)) for d in pilot.values())
        print(f"pilot records made again from the weights files (default memory format), {what}: largest difference of an image {worst:.1e}")
    print("mean primary score, mine minus record (pilot): largest", f"{max(abs(d['reproduce']['primary_mean_mine'] - d['reproduce']['primary_mean_record']) for d in pilot.values()):.1e}")
    print("bar records (scored from files by the harness too): largest difference of any score of any image", f"{max(d['reproduce']['largest'] for k, d in docs.items() if not k[0].startswith('pilot_')):.1e}")
    oracle = {(k[0], k[2]): d["best_of_the_grid"]["threshold"] for k, d in pilot.items() if k[1] == "octa500_3m"}
    print("OCTA-500: best threshold of the grid on the real images:", oracle)
    print("threshold of the record equals the best threshold on the real labels (it would if a real label had chosen it):",
          sum(d["best_of_the_grid"]["threshold"] == d["threshold_of_the_record"] for d in pilot.values()), "of", len(pilot),
          [d["record"] for d in pilot.values() if d["best_of_the_grid"]["threshold"] == d["threshold_of_the_record"]])
    (vlib.OUT / "v4c_tables.json").write_text(json.dumps(checks, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())

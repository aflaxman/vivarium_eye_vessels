"""Step 1 of the verification: every table of pilot/results.md that is made from run records, made again.

    python -I v1_tables_from_records.py

Own code throughout: the records under eval/runs_dev/ (and eval/runs/sup__* for the one number of the rows
"all real labels") are read as JSON; nothing of eval/code or of pilot/runs_work is imported, and results.json
is not read. Each table of the report is parsed from the markdown, each cell is taken apart into its numbers,
and each number is held against the one computed here (agreement: the printed number is the computed one at
the printed number of decimals). Tables covered: 3.1 to 3.4 (rows and differences), 4, 5, 9.1 and 12.
Tables 6, 7 and 8 need the saved weights and are made again by v3_rescore.py and v5_reverse.py.

Output: out/v1_tables.json (every computed number, every comparison) and a summary on the screen.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
RUNS_DEV = OCTA / "eval" / "runs_dev"
RUNS = OCTA / "eval" / "runs"
REPORT = OCTA / "pilot" / "results.md"
OUT = OCTA / "pilot" / "verify" / "out"

SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]
PRIMARY = {"octa500_3m": "dice", "rose1_svc": "dice", "giarratano": "dice", "rose1_dvc": "cl_f1"}
SETS_OF = {"octa500_3m": SVC6, "rose1_svc": SVC6, "giarratano": ["units_export_svc", "trees_export_svc"], "rose1_dvc": ["units_export_dvc", "units_physics_dvc"]}
NUM = re.compile(r"[-+]?\d+\.\d+|[-+]?\d+")


def rec(name: str) -> dict:
    return json.loads((RUNS_DEV / f"{name}.json").read_text())


def sim_records(tag: str, test: str) -> dict[int, dict]:
    out = {}
    for p in sorted(RUNS_DEV.glob(f"dev__sim__{tag}__{test}__unet__s*.json")):
        r = json.loads(p.read_text())
        assert r["sim_tag"] == tag and r["test_set"] == test and r["net"] == "unet"
        out[r["seed"]] = r
    return out


def per_image(r: dict, key: str) -> dict[str, float]:
    return {row["sid"]: row[key] for row in r["per_image"]}


def part_ids(r: dict, part: str) -> list[str]:
    if part == "all":
        return r["dev_parts"]["train"] + r["dev_parts"]["val"]
    return r["dev_parts"][part]


def mean_on(r: dict, key: str, part: str = "all") -> float:
    v = per_image(r, key)
    return float(np.mean([v[i] for i in part_ids(r, part)]))


def best_filter(test: str) -> dict:
    """Of the two filters the one whose search reached the higher score on the training images."""
    recs = [rec(f"dev__filter__{test}__{m}") for m in ("adaptive_threshold", "vesselness")]
    return max(recs, key=lambda r: r["train_score"])


def seed_mean_per_image(recs: dict[int, dict], key: str) -> dict[str, float]:
    """A row with several seeds enters a difference with its mean over the seeds, image by image."""
    ids = part_ids(next(iter(recs.values())), "all")
    return {i: float(np.mean([per_image(r, key)[i] for r in recs.values()])) for i in ids}


def diff(a: dict[str, float], b: dict[str, float], ids: list[str]) -> dict:
    d = np.array([a[i] - b[i] for i in ids])
    return {"mean": float(d.mean()), "sd": float(d.std(ddof=1)), "better": int((d > 0).sum()), "n": len(ids)}


# ---------------------------------------------------------------- the report's tables, parsed

def tables_of(text: str) -> list[dict]:
    """Every markdown table with the headings above it: {"section", "header", "rows"}."""
    out, cur, section = [], None, ""
    for line in text.splitlines():
        if line.startswith("#"):
            section = line.lstrip("# ").strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cur is None:
                cur = {"section": section, "header": cells, "rows": []}
            elif set("".join(cells)) <= set("-: "):
                continue
            else:
                cur["rows"].append(cells)
        elif cur is not None:
            out.append(cur)
            cur = None
    if cur is not None:
        out.append(cur)
    return out


def nums(cell: str) -> list[float]:
    return [float(x) for x in NUM.findall(cell.replace("cl-F1@3", "").replace("cl-prec@3", "").replace("cl-rec@3", ""))]


def decimals(cell: str) -> list[int]:
    return [len(x.split(".")[1]) if "." in x else 0 for x in NUM.findall(cell)]


class Check:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def cell(self, where: str, printed: str, expected: list[float], note: str = "") -> None:
        got = nums(printed)
        dec = decimals(printed)
        ok = len(got) == len(expected)
        worst = 0.0
        if ok:
            for g, e, d in zip(got, expected, dec):
                err = abs(g - e)
                worst = max(worst, err)
                if err > 0.5 * 10 ** (-d) + 1e-9:
                    ok = False
        self.rows.append({"where": where, "printed": printed, "computed": expected, "ok": bool(ok), "largest_difference": worst, "note": note})

    def summary(self) -> tuple[int, int]:
        return sum(r["ok"] for r in self.rows), len(self.rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    text = REPORT.read_text()
    tabs = tables_of(text)
    chk = Check()
    computed: dict = {"tests": {}}

    def find(section_starts: str, first_header: str, nth: int = 0) -> dict:
        got = [t for t in tabs if t["section"].startswith(section_starts) and t["header"][0].startswith(first_header)]
        return got[nth]

    # ------------------------------------------------------------ sections 3.1 to 3.4
    sec = {"octa500_3m": "3.1", "rose1_svc": "3.2", "giarratano": "3.3", "rose1_dvc": "3.4"}
    for test, sets in SETS_OF.items():
        prim = PRIMARY[test]
        filt = best_filter(test)
        null = sim_records("nullcurves", test)
        earlier = sim_records("kreitner", test)
        stroke = sim_records("kreitnerstroke", test) if test == "octa500_3m" else {}
        sup = json.loads((RUNS / f"sup__{test}__unet__s0.json").read_text())
        rows_tab = find(sec[test], "trained on")
        diff_tab = find(sec[test], "set (mean over its seeds)")
        doc: dict = {"best_filter": filt["method"], "rows": {}, "differences": {}}

        def row_numbers(recs: dict[int, dict] | None, single: dict | None = None) -> list[list[float]]:
            """The numbers of one row of the main table, cell by cell (after the label cell)."""
            rs = list(recs.values()) if recs is not None else [single]
            cells: list[list[float]] = []
            if recs is not None:
                cells.append([float(s) for s in recs])  # seeds
            else:
                cells.append([])
            for part in ("all", "train", "val"):
                per = [mean_on(r, prim, part) for r in rs]
                cells.append([float(np.mean(per))] + (per if len(rs) > 1 else []))
            m = lambda key: float(np.mean([mean_on(r, key) for r in rs]))  # noqa: E731
            if test == "rose1_dvc":
                for key in ("cl_recall", "cl_precision", "zone_cl_f1", "cl_recall_t1", "dice_rose_tol", "zone_pred_fraction"):
                    cells.append([m(key)])
            else:
                for key in ("cldice", "cl_f1", "cl_precision", "cl_recall"):
                    cells.append([m(key)])
            cells.append([m("pred_fraction"), m("label_fraction")])
            if recs is not None:
                cells.append([float(np.mean([r["sim_label_fraction"] for r in rs]))])
                cells.append([float(r["threshold"]) for r in rs])
            else:
                cells += [[], []]
            return cells

        wanted = {"best filter": row_numbers(None, filt), "NULL SET": row_numbers(null), "earlier simulator, U-Net": row_numbers(earlier)}
        if stroke:
            wanted["earlier simulator's pictures with a stroke label"] = row_numbers(stroke)
        for name in sets:
            wanted[f"**{name}**"] = row_numbers(sim_records(f"pilot_{name}", test))
        for row in rows_tab["rows"]:
            label = row[0]
            if label.startswith("all real training labels"):
                steps = nums(label)[-1]
                chk.cell(f"{sec[test]} rows / all real labels / steps", str(int(steps)), [float(sup["steps"])])
                chk.cell(f"{sec[test]} rows / all real labels / validation part", row[4], [sup["select_score"]])
                doc["rows"]["all real labels"] = {"validation": sup["select_score"], "steps": sup["steps"], "threshold": sup["threshold"]}
                continue
            key = next((k for k in wanted if label.startswith(k)), None)
            if key is None:
                chk.rows.append({"where": f"{sec[test]} rows / {label}", "printed": label, "computed": None, "ok": False, "largest_difference": None, "note": "row not expected"})
                continue
            doc["rows"][key.strip("*")] = wanted[key]
            for cell, exp, head in zip(row[1:], wanted[key], rows_tab["header"][1:]):
                if not exp:
                    if cell not in ("-", ""):
                        chk.cell(f"{sec[test]} rows / {key} / {head}", cell, [], "the cell should be empty")
                    continue
                chk.cell(f"{sec[test]} rows / {key} / {head}", cell, exp)
        seen = {next((k for k in wanted if r[0].startswith(k)), None) for r in rows_tab["rows"]}
        for k in wanted:
            if k not in seen:
                chk.rows.append({"where": f"{sec[test]} rows / {k}", "printed": None, "computed": None, "ok": False, "largest_difference": None, "note": "row missing in the report"})

        # differences on the same images
        ids_all = part_ids(filt, "all")
        ids_val = part_ids(filt, "val")
        f_pi = per_image(filt, prim)
        null_pi, earl_pi = seed_mean_per_image(null, prim), seed_mean_per_image(earlier, prim)
        stroke_pi = seed_mean_per_image(stroke, prim) if stroke else None
        for row in diff_tab["rows"]:
            name = row[0]
            a = seed_mean_per_image(sim_records(f"pilot_{name}", test), prim)
            pairs = [("filter, whole", diff(a, f_pi, ids_all)), ("filter, validation", diff(a, f_pi, ids_val)), ("null", diff(a, null_pi, ids_all)),
                     ("earlier", diff(a, earl_pi, ids_all))]
            if stroke_pi:
                pairs.append(("stroke", diff(a, stroke_pi, ids_all)))
            doc["differences"][name] = dict(pairs)
            for cell, (what, d) in zip(row[1:], pairs):
                chk.cell(f"{sec[test]} differences / {name} / {what}", cell, [d["mean"], d["sd"], float(d["better"]), float(d["n"])])
        computed["tests"][test] = doc

    # ------------------------------------------------------------ section 4: spread between seeds
    spread_tab = find("4.", "trained on")
    tags = {"units_export_svc": "pilot_units_export_svc", "trees_export_svc": "pilot_trees_export_svc", "NULL SET": "nullcurves", "earlier simulator": "kreitner"}
    computed["spread"] = []
    for row in spread_tab["rows"]:
        recs = sim_records(tags[row[0]], row[1])
        per = [mean_on(r, PRIMARY[row[1]]) for r in recs.values()]
        computed["spread"].append({"set": row[0], "test": row[1], "per_seed": per, "range": max(per) - min(per), "sd": float(np.std(per, ddof=1))})
        chk.cell(f"4 spread / {row[0]} / {row[1]} / per seed", row[2], per)
        chk.cell(f"4 spread / {row[0]} / {row[1]} / largest minus smallest", row[3], [max(per) - min(per)])
        chk.cell(f"4 spread / {row[0]} / {row[1]} / sd", row[4], [float(np.std(per, ddof=1))])
    # every row of the bar and of the pilot that has several seeds must be in the table
    have = {(r[0], r[1]) for r in spread_tab["rows"]}
    for test in PRIMARY:
        for label, tag in tags.items():
            if len(sim_records(tag, test)) > 1 and (label, test) not in have:
                chk.rows.append({"where": f"4 spread / {label} / {test}", "printed": None, "computed": None, "ok": False, "largest_difference": None, "note": "row missing"})

    # ------------------------------------------------------------ section 5: the factors
    fac_tab = find("5.", "factor")
    computed["factors"] = []
    for row in fac_tab["rows"]:
        a_name, b_name = [s.strip() for s in row[1].split(" minus ")]
        test = row[2]
        prim = PRIMARY[test]
        ra, rb = sim_records(f"pilot_{a_name}", test), sim_records(f"pilot_{b_name}", test)
        common = sorted(set(ra) & set(rb))
        ids_all, ids_val = part_ids(ra[common[0]], "all"), part_ids(ra[common[0]], "val")
        per_seed = [diff(per_image(ra[s], prim), per_image(rb[s], prim), ids_all) for s in common]
        val = float(np.mean([diff(per_image(ra[s], prim), per_image(rb[s], prim), ids_val)["mean"] for s in common]))
        # "a / b": the report prints the mean over ALL seeds of a set where both sets have the same seeds, else over the common seeds
        ab_common = [float(np.mean([mean_on(ra[s], prim) for s in common])), float(np.mean([mean_on(rb[s], prim) for s in common]))]
        marks = [float(np.mean([mean_on(ra[s], "pred_fraction") for s in common])), float(np.mean([mean_on(rb[s], "pred_fraction") for s in common]))]
        entry = {"factor": row[0], "a": a_name, "b": b_name, "test": test, "common_seeds": common, "a_b": ab_common, "per_seed": per_seed,
                 "mean_over_common_seeds": float(np.mean([d["mean"] for d in per_seed])), "validation": val, "marks": marks}
        computed["factors"].append(entry)
        chk.cell(f"5 factors / {row[1]} / {test} / a and b", row[3], ab_common)
        exp = []
        for s, d in zip(common, per_seed):
            exp += [float(s), d["mean"], d["sd"], float(d["better"]), float(d["n"])]
        chk.cell(f"5 factors / {row[1]} / {test} / seed by seed", row[4], exp)
        chk.cell(f"5 factors / {row[1]} / {test} / mean over the common seeds", row[5], [entry["mean_over_common_seeds"]])
        chk.cell(f"5 factors / {row[1]} / {test} / validation part", row[6], [val])
        chk.cell(f"5 factors / {row[1]} / {test} / marks", row[7], marks)

    # ------------------------------------------------------------ section 9.1: the short table
    t91 = find("9.1", "test")
    order = ["octa500_3m", "rose1_svc", "giarratano", "rose1_dvc"]
    for row, test in zip(t91["rows"], order):
        prim = PRIMARY[test]
        filt = best_filter(test)
        chk.cell(f"9.1 / {test} / filter", row[1], [mean_on(filt, prim), mean_on(filt, prim, "val")])
        chk.cell(f"9.1 / {test} / null", row[2], [float(np.mean([mean_on(r, prim) for r in sim_records('nullcurves', test).values()]))])
        exp = [float(np.mean([mean_on(r, prim) for r in sim_records("kreitner", test).values()]))]
        if test == "octa500_3m":
            exp.append(mean_on(sim_records("kreitnerstroke", test)[0], prim))
        chk.cell(f"9.1 / {test} / earlier simulator", row[3], exp)
        means = {n: float(np.mean([mean_on(r, prim) for r in sim_records(f"pilot_{n}", test).values()])) for n in SETS_OF[test]}
        exp = [min(means.values()), max(means.values())] if len(means) > 2 else list(means.values())
        chk.cell(f"9.1 / {test} / prototype sets", re.sub(r"\(.*?\)", "", row[4]), exp)

    # ------------------------------------------------------------ section 12: the jobs
    jobs = [json.loads(line) for line in (OCTA / "pilot" / "runs_work" / "logs" / "queue_jobs.jsonl").read_text().splitlines() if line.strip()]
    t12 = find("12.", "stage")
    for row, j in zip(t12["rows"], jobs):
        chk.cell(f"12 jobs / {j['id']} / started, wall, paused, cpu, memory, load", " | ".join(row[2:]),
                 [float(x) for x in j["started"].split(" ")[1].split(":")] + [j["wall_s"], j["paused_s"], j["cpu_user_s"] + j["cpu_sys_s"], j["peak_rss_mb"], j["load_at_start"]])
    computed["jobs"] = {"n": len(jobs), "cpu_min": sum(j["cpu_user_s"] + j["cpu_sys_s"] for j in jobs) / 60.0, "wall_min": sum(j["wall_s"] for j in jobs) / 60.0,
                        "paused_min": sum(j["paused_s"] for j in jobs) / 60.0, "peak_rss_mb": max(j["peak_rss_mb"] for j in jobs),
                        "sim_wall_s": [j["wall_s"] for j in jobs if j["kind"] == "simulated"], "sim_cpu_s": [j["cpu_user_s"] + j["cpu_sys_s"] for j in jobs if j["kind"] == "simulated"],
                        "all_exit_0": all(j["exit"] == 0 and j["record_written"] for j in jobs)}

    ok, n = chk.summary()
    computed["checks"] = chk.rows
    computed["cells_checked"] = n
    computed["cells_that_agree"] = ok
    (OUT / "v1_tables.json").write_text(json.dumps(computed, indent=1))
    by_section: dict[str, list[int]] = {}
    for r in chk.rows:
        s = r["where"].split(" / ")[0]
        by_section.setdefault(s, [0, 0])
        by_section[s][0] += r["ok"]
        by_section[s][1] += 1
    for s, (a, b) in by_section.items():
        print(f"{s:22s} {a:4d} of {b:4d} cells agree")
    print(f"ALL: {ok} of {n} cells agree; numbers compared: {sum(len(r['computed'] or []) for r in chk.rows)}")
    for r in chk.rows:
        if not r["ok"]:
            print("  DIFFERS:", r["where"], "| printed:", r["printed"], "| computed:", r["computed"], "|", r["note"])
    j = computed["jobs"]
    print(f"jobs: {j['n']}, cpu {j['cpu_min']:.1f} min, wall {j['wall_min']:.1f} min, paused {j['paused_min']:.1f} min, peak {j['peak_rss_mb']:.0f} MB; "
          f"simulated: wall {min(j['sim_wall_s']):.0f} to {max(j['sim_wall_s']):.0f} s (mean {np.mean(j['sim_wall_s']):.0f}), cpu {min(j['sim_cpu_s']):.0f} to {max(j['sim_cpu_s']):.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())

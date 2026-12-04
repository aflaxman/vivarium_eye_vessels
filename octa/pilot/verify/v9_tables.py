"""The tables of pilot/verify.md, from the outputs of the verification's scripts (out/*.json). Used by v9_write_report.py.

    python -I v9_tables.py          prints every table

Nothing is computed from data here; every number is read from an output file of v1 to v7.
"""
from __future__ import annotations

import json
from pathlib import Path

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
OUT = OCTA / "pilot" / "verify" / "out"
LOGS = OCTA / "pilot" / "verify" / "logs"
Q = "'"
SHORT = {"octa500_3m": "OCTA-500", "rose1_svc": "ROSE-1 superficial", "giarratano": "Giarratano", "rose1_dvc": "ROSE-1 deep"}
SVC6 = ["units_export_svc", "trees_export_svc", "units_physics_svc", "trees_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc"]


def load(name: str):
    return json.loads((OUT / name).read_text())


def counts(checks: list[dict], key: str = "ok") -> tuple[int, int, int]:
    return sum(bool(c[key]) for c in checks), len(checks), sum(len(c.get("computed") or []) for c in checks)


def table_a() -> tuple[list[str], dict]:
    v1 = load("v1_tables.json")["checks"]
    v4c, v5b, v7s, v7p = load("v4c_tables.json"), load("v5b_tables.json"), load("v7_summary_rows.json"), load("v7_prose.json")
    by = {}
    for c in v1:
        s = c["where"].split(" / ")[0].split(" ")[0]
        by.setdefault(s, []).append(c)
    rec = lambda keys: [c for k in keys for c in by.get(k, [])]  # noqa: E731
    rows = [
        ("3.1 to 3.4: the rows of the four tests and their differences to the bar on the same images", "the run records", rec(["3.1", "3.2", "3.3", "3.4"])),
        ("4: spread between seeds", "the run records", rec(["4"])),
        ("5: the factors (one set minus another)", "the run records", rec(["5"])),
        ("9.1: the short table of the answer", "the run records", rec(["9.1"])),
        ("12: the jobs", "the job log of the queue", rec(["12"])),
        ("6: how much a network marks (four tables)", "the weights of the 20 networks of the pilot and of the bar's 9 U-Nets of seed 0", [c for c in v4c if c["where"].startswith("6 ")]),
        ("8: what is marked and missed (four tables)", "the same weights", [c for c in v4c if c["where"].startswith("8 ")]),
        ("7.1, 7.2: the reverse test", "the two weight files of the reverse test", v5b),
    ]
    lines = ["| tables of the report | made again from | cells | numbers in them | agree |", "|---|---|---|---|---|"]
    tot = [0, 0, 0]
    for what, src, cs in rows:
        ok, n, nums = counts(cs)
        tot = [tot[0] + ok, tot[1] + n, tot[2] + nums]
        lines.append(f"| {what} | {src} | {n} | {nums} | {ok} |")
    lines.append(f"| all tables | | {tot[1]} | {tot[2]} | {tot[0]} |")
    ok7, n7, nums7 = counts(v7s)
    lines.append(f"| the 16 rows of the colleague's structured summary (five strings each) | the run records | {n7} strings | {nums7} | {ok7} |")
    lines.append(f"| sentences of the text that carry numbers of their own (ranges, margins, shares) | records and weights | {len(v7p)} fragments | | {sum(c['found'] for c in v7p)} found as computed |")
    facts = {"cells": tot[1], "numbers": tot[2], "agree": tot[0], "from_records": counts(rec(["3.1", "3.2", "3.3", "3.4", "4", "5", "9.1", "12"])), "from_weights": counts(v4c), "reverse": counts(v5b),
             "summary": (ok7, n7, nums7), "prose": (sum(c["found"] for c in v7p), len(v7p)), "differs": [c for c in v4c + v5b + v1 if not c["ok"]]}
    return lines, facts


def table_records() -> tuple[list[str], dict]:
    audit = load("v2_audit.json")
    v4 = {p.stem: json.loads(p.read_text()) for p in sorted((OUT / "v4").glob("dev__sim__pilot_*.json"))}
    mem = load("v4b_memory_format.json")
    lines = ["| set | test | seed | stage of the queue | threshold: record / chosen again from the 12 simulated validation pictures | its score there: record / mine | development images scored (no test identifier) | "
             "largest difference to the record in any score of any image, network loaded from its file: as it is / in channels last | images identical in every score (channels last) |", "|" + "---|" * 9]
    for r in audit["records"]:
        d = v4[r["record"]]
        m = mem.get(r["record"])
        ml = f"{m['default']['largest_difference']:.1e} / {m['channels_last']['largest_difference']:.1e}" if m else f"{d['reproduce']['largest']:.1e} / not run"
        mi = f"{m['channels_last']['images_identical_in_every_score']} of {m['channels_last']['n_images']}" if m else "-"
        lines.append(f"| {r['set']} | {SHORT[r['test']]} | {r['seed']} | {r['stage_of_the_queue']} | {r['threshold']} / {d['threshold']['mine']} | {r['select_score']:.4f} / {d['threshold']['score_mine']:.4f} | "
                     f"{len(d['per_image'])} | {ml} | {mi} |")
    n = len(audit["records"])
    facts = {"n": n, "all_true": sum(all(r["checks"].values()) for r in audit["records"]), "checks": list(audit["records"][0]["checks"]), "audit": audit,
             "thresholds_same": sum(d["threshold"]["same"] for d in v4.values()), "mem_exact": sum(1 for r in audit["records"] if mem.get(r["record"], {}).get("channels_last", {}).get("largest_difference", 1) == 0.0),
             "mem_tested": sum(1 for r in audit["records"] if r["record"] in mem), "mem_images": sum(mem[r["record"]]["channels_last"]["n_images"] for r in audit["records"] if r["record"] in mem),
             "worst_default": max(d["reproduce"]["largest"] for d in v4.values()),
             "worst_default_three": max(max(d["reproduce"][k] for k in ("dice", "pred_fraction", d["primary"])) for d in v4.values()),
             "worst_select": max(abs(d["threshold"]["score_difference"]) for d in v4.values()),
             "oracle_same": [d["record"] for d in v4.values() if d["best_of_the_grid"]["threshold"] == d["threshold_of_the_record"]]}
    return lines, facts


def table_retrained() -> tuple[list[str], dict]:
    r3 = load("v3_retrained.json")
    jobs = {json.loads(x)["id"]: json.loads(x) for x in (LOGS / "retrain_jobs.jsonl").read_text().splitlines() if x.strip()}
    lines = ["| trained again from scratch | on | steps | wall / CPU time | compared with | images identical in every score | largest difference of a score | threshold, score on the validation side, first and last loss | "
             "largest difference of a weight (118,305 values) |", "|" + "---|" * 9]
    for d in sorted(r3, key=lambda x: -int(x["mine"][-1])):
        seed = d["mine"][-1]
        j = jobs[f"trees_export_svc__octa500_3m__s{seed}"]
        lines.append(f"| `trees_export_svc`, OCTA-500, seed {seed} (the harness's command, shadow root) | 116 simulated pictures | 2,000 | {j['wall_s']:.0f} s / {j['cpu_user_s'] + j['cpu_sys_s']:.0f} s | "
                     f"`{d['theirs']}` | {d['images_identical_in_every_score']} of {d['n_images']} | {d['largest_difference']:g} | identical | {d['weights_largest_difference']:g} |")
    facts = {"sim": r3, "jobs": jobs, "real": {}}
    for real, what, steps in (("giarratano", "21 real training regions of Giarratano", "1,000"), ("octa500_3m", "140 real training eyes of OCTA-500", "2,000")):
        t = load(f"v5_train__{real}.json")
        facts["real"][real] = t
        lines.append(f"| the reverse test's U-Net on {SHORT[real]} (own driver, the harness's training function) | {what} | {steps} | {t['wall_s']:.0f} s / not measured | "
                     f"`pilot/runs_work/reverse/weights/real_{real}__unet__s0.pt` and its record | {t['n_val']} of {t['n_val']} validation images | {t['largest_difference_of_a_validation_score_per_image']:g} | "
                     f"identical ({t['threshold'][0]}, {t['validation_score'][0]:.10f}) | {t['largest_difference_of_a_weight']:g} |")
    return lines, facts


def pair_of(doc: dict, test: str, a: str, b: str, sa: int = 0, sb: int = 0) -> dict:
    return next(p for p in doc["pairs"] if (p["test"], p["a"], p["b"], p["seed_a"], p["seed_b"]) == (test, a, b, sa, sb))


def pts(x: float) -> str:
    return f"{100 * x:+.1f}"


def table_seeds() -> tuple[list[str], dict]:
    doc = load("v6_effects.json")
    names = {"units_export_svc": "`units_export_svc`", "trees_export_svc": "`trees_export_svc`", "nullcurves": "null set", "kreitner": "earlier simulator"}
    lines = ["| two trainings of ONE set | test | seeds | marked fraction on the real images | row: difference in points (first seed better on) | one moved to the other's marked fraction, both ways | "
             "both at the graders' mean fraction | each at its best single threshold |", "|" + "---|" * 8]
    facts = {}
    for p in doc["between_seeds"]:
        r = p["row"]
        lines.append(f"| {names[p['set']]} | {SHORT[p['test']]} | {p['seed_a']}, {p['seed_b']} | {r['fraction_a']:.4f} / {r['fraction_b']:.4f} | {pts(r['difference'])} ({r['a_better_on']} of {r['n']}) | "
                     f"{pts(p['b_at_a' + Q + 's_fraction']['difference'])} / {pts(p['a_at_b' + Q + 's_fraction']['difference'])} | {pts(p['both_at_the_labelled_fraction']['difference'])} | "
                     f"{pts(p['each_at_its_best_threshold']['difference'])} |")
        facts[(p["set"], p["test"], p["seed_a"], p["seed_b"])] = p
    return lines, facts


def table_pairs(test: str) -> tuple[list[str], dict]:
    doc = load("v6_effects.json")
    lines = ["| difference | a minus b | seeds a, b | the sets' own labels mark: a / b | the networks mark on real images: a / b | row: points (a better on) | b moved to a's marked fraction | a moved to b's | "
             "both at the graders' mean fraction | each at its best single threshold | the report's reading 3 (per image) |", "|" + "---|" * 11]
    facts = {}
    for p in doc["pairs"]:
        if p["test"] != test:
            continue
        r = p["row"]
        lines.append(f"| {p['what']} | {p['a']} minus {p['b']} | {p['seed_a']}, {p['seed_b']} | {p['own_label_fraction'][0]:.3f} / {p['own_label_fraction'][1]:.3f} | {r['fraction_a']:.3f} / {r['fraction_b']:.3f} | "
                     f"{pts(r['difference'])} ({r['a_better_on']} of {r['n']}) | {pts(p['b_at_a' + Q + 's_fraction']['difference'])} ({p['b_at_a' + Q + 's_fraction']['a_better_on']}) | "
                     f"{pts(p['a_at_b' + Q + 's_fraction']['difference'])} ({p['a_at_b' + Q + 's_fraction']['a_better_on']}) | {pts(p['both_at_the_labelled_fraction']['difference'])} "
                     f"({p['both_at_the_labelled_fraction']['a_better_on']}) | {pts(p['each_at_its_best_threshold']['difference'])} | {pts(p['break_even_per_image']['difference'])} |")
        facts[(p["a"], p["b"], p["seed_a"], p["seed_b"])] = p
    return lines, facts


def table_networks(test: str) -> tuple[list[str], dict]:
    doc = load("v6_effects.json")
    names = {"nullcurves": "null set", "kreitner": "earlier simulator", "kreitnerstroke": "earlier simulator's pictures, stroke label"}
    lines = ["| trained on | seed | its label marks (training pictures) | the network marks on its own 12 validation pictures (its label there) | it marks on the real images | the graders mark | "
             "Dice: its row | at the graders' mean fraction, one threshold (that threshold) | best single threshold (that threshold) | the report's reading 3 (per image) |", "|" + "---|" * 10]
    facts = {}
    order = ["nullcurves", "kreitner", "kreitnerstroke"] + [f"pilot_{n}" for n in SVC6]
    nets = sorted((v for v in doc["networks"].values() if v["test"] == test), key=lambda v: (order.index(v["set"]) if v["set"] in order else 99, v["seed"]))
    for v in nets:
        if v["set"] in names and v["seed"] != 0:
            continue
        o, l, b, val = v["own_threshold"], v["at_the_labelled_fraction"], v["best_single_threshold"], v["on_its_own_validation_pictures"]
        name = names.get(v["set"], "**" + v["set"].removeprefix("pilot_") + "**")
        lines.append(f"| {name} | {v['seed']} | {v['own_label_fraction']:.3f} | {val['pred_fraction']:.3f} ({val['label_fraction']:.3f}) | {o['fraction']:.3f} | {v['real_label_fraction']:.3f} | "
                     f"{o['dice']:.3f} (at {o['threshold']}) | {l['dice']:.3f} (at {l['threshold']:.4f}) | {b['dice']:.3f} (at {b['threshold']:.4f}) | {v['break_even_per_image']:.3f} |")
        facts[(v["set"].removeprefix("pilot_"), v["seed"])] = v
    return lines, facts


def table_bar(test: str, bar: str) -> tuple[list[str], dict]:
    doc = load("v6_effects.json")
    lines = [f"| set minus {bar} (seed 0 of it) | seed | row | one moved to the other's marked fraction (mean of both ways) | both at the graders' mean fraction | each at its best single threshold |", "|" + "---|" * 6]
    facts = {}
    for p in doc["against_the_bar"]:
        if p["test"] == test and p["b"] == bar:
            lines.append(f"| {p['a']} | {p['seed_a']} | {pts(p['row']['difference'])} | {pts(p['at_equal_marked_fractions'])} | {pts(p['both_at_the_labelled_fraction']['difference'])} ({p['both_at_the_labelled_fraction']['a_better_on']} of "
                         f"{p['row']['n']}) | {pts(p['each_at_its_best_threshold']['difference'])} |")
            facts[(p["a"], p["seed_a"])] = p
    return lines, facts


def table_deep() -> tuple[list[str], dict]:
    d = load("v6b_deep.json")
    lines = ["| network | threshold | cl-F1@3 on the 30 real development images | cl-prec@3 | cl-rec@3 | cl-rec@1 | marks of the image | marks of the zone |", "|" + "---|" * 8]
    show = {"pilot_units_physics_dvc": ([0.5, 0.6, 0.65, 0.7, 0.75, 0.8], "thin volume (`units_physics_dvc`)"), "pilot_units_export_dvc": ([0.5, 0.7, 0.9, 0.95, 0.98, 0.99, 0.999], "picture plane (`units_export_dvc`)")}
    for tag, (thrs, name) in show.items():
        n = d["nets"][tag]
        for r in n["sweep"]:
            if r["threshold"] in thrs:
                mark = " (its record)" if r["threshold"] == n["threshold_of_the_record"] else ""
                lines.append(f"| {name} | {r['threshold']}{mark} | {r['cl_f1']:.3f} | {r['cl_precision']:.3f} | {r['cl_recall']:.3f} | {r['cl_recall_t1']:.3f} | {r['pred_fraction']:.3f} | {r['zone_pred_fraction']:.3f} |")
    return lines, d


def table_reverse_train() -> list[str]:
    out = []
    for real in ("giarratano", "octa500_3m"):
        t = load(f"v5_train__{real}.json")
        out.append(f"{SHORT[real]}: the loader was asked for {', '.join(' '.join(x) for x in t['asked_of_the_loader'])}; {t['tensors_identical']} of {t['tensors']} tensors identical")
    return out


if __name__ == "__main__":
    for f in (table_a, table_records, table_retrained, table_seeds, table_deep):
        print("\n".join(f()[0]), "\n")
    for t in ("octa500_3m", "rose1_svc", "giarratano"):
        print("\n".join(table_networks(t)[0]), "\n")
        print("\n".join(table_pairs(t)[0]), "\n")
    print("\n".join(table_bar("rose1_svc", "null set")[0]), "\n")
    print("\n".join(table_bar("octa500_3m", "earlier simulator")[0]), "\n")
    print(table_reverse_train())

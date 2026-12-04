"""Writes pilot/verify.md from report_template.txt and the outputs of the verification's scripts.

    python -I v9_write_report.py [HH:MM]

Every table and every value in double angle brackets of the template is filled in from out/*.json (v9_tables.py
reads them; nothing is computed from data here). A place of the template without a value stops the script.
HH:MM is the time at which the work ended (default: now).
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v9_tables as T  # noqa: E402

HERE = Path(__file__).resolve().parent
TARGET = T.OCTA / "pilot" / "verify.md"


def main() -> int:
    v: dict[str, str] = {"END_TIME": sys.argv[1] if len(sys.argv) > 1 else time.strftime("%H:%M")}
    a_lines, a = T.table_a()
    r_lines, r = T.table_records()
    t_lines, t = T.table_retrained()
    s_lines, s = T.table_seeds()
    d_lines, deep = T.table_deep()
    v["TABLE_A"] = "\n".join(a_lines)
    v["TABLE_RECORDS"] = "\n".join(r_lines)
    v["TABLE_RETRAINED"] = "\n".join(t_lines)
    v["TABLE_SEEDS"] = "\n".join(s_lines)
    v["TABLE_DEEP"] = "\n".join(d_lines)
    nets, pairs = {}, {}
    for test in ("octa500_3m", "rose1_svc", "giarratano"):
        lines, nets[test] = T.table_networks(test)
        v[f"TABLE_NETS_{test}"] = "\n".join(lines)
        lines, pairs[test] = T.table_pairs(test)
        v[f"TABLE_PAIRS_{test}"] = "\n".join(lines)
    lines, null_rose = T.table_bar("rose1_svc", "null set")
    v["TABLE_NULL_ROSE"] = "\n".join(lines)
    lines, null_octa = T.table_bar("octa500_3m", "null set")
    lines2, earl_octa = T.table_bar("octa500_3m", "earlier simulator")
    v["TABLE_EARLIER_OCTA"] = "\n".join(lines2)

    # ---- single values
    v["cells"], v["numbers"], v["agree"] = f"{a['cells']:,}", f"{a['numbers']:,}", f"{a['agree']:,}"
    v["rec_cells"], v["rec_numbers"] = str(a["from_records"][1]), f"{a['from_records'][2]:,}"
    v["w_agree"], v["w_cells"] = str(a["from_weights"][0]), str(a["from_weights"][1])
    v["rev_cells"], v["rev_numbers"] = str(a["reverse"][1]), str(a["reverse"][2])
    v["sum_strings"], v["sum_numbers"] = str(a["summary"][1]), str(a["summary"][2])
    v["prose_found"], v["prose_n"] = str(a["prose"][0]), str(a["prose"][1])
    assert len(a["differs"]) == 1 and "units_physics_dvc" in a["differs"][0]["where"], a["differs"]
    v["differs_printed"], v["differs_mine"] = a["differs"][0]["printed"], f"{a['differs'][0]['computed'][0]:.3f}"
    v["n_records"], v["records_all_true"], v["n_checks"] = str(r["n"]), str(r["all_true"]), str(len(r["checks"]))
    v["thr_same"] = str(r["thresholds_same"])
    v["mem_exact"], v["mem_tested"], v["mem_images"] = str(r["mem_exact"]), str(r["mem_tested"]), f"{r['mem_images']:,}"
    v["worst_default"], v["worst_three"], v["worst_select"] = f"{r['worst_default']:.1e}", f"{r['worst_default_three']:.1e}", f"{r['worst_select']:.1e}"
    v["oracle_same_n"] = str(len(r["oracle_same"]))
    au = r["audit"]
    v["set_files"] = f"{au['sets']['files_now']:,}"
    v["runs_files"], v["runs_newest"] = str(au["test_mode"]["files_in_eval_runs"]), au["test_mode"]["newest_file_of_eval_runs"][0][11:16]
    v["pilot_named"] = str(len(au["test_mode"]["files_named_pilot__*"]))
    v["code_files"] = str(au["harness_code"]["files"])

    P = T.pts
    q = "'"
    o, rs, g = pairs["octa500_3m"], pairs["rose1_svc"], pairs["giarratano"]

    def both(p: dict) -> str:
        return f"{P(p['b_at_a' + q + 's_fraction']['difference'])} and {P(p['a_at_b' + q + 's_fraction']['difference'])}"

    def lab(p: dict) -> str:
        return P(p["both_at_the_labelled_fraction"]["difference"])

    def rng(ps: list[dict], f) -> str:
        vals = [f(p) for p in ps]
        return f"{100 * min(vals):+.1f} to {100 * max(vals):+.1f}"

    cap_e_o = [o[("units_export_svc", "trees_export_svc", i, j)] for i in (0, 1) for j in (0, 1)]
    cap_e_r = [rs[("units_export_svc", "trees_export_svc", i, j)] for i in (0, 1) for j in (0, 1)]
    eq = lambda p: [p["b_at_a" + q + "s_fraction"]["difference"], p["a_at_b" + q + "s_fraction"]["difference"]]  # noqa: E731
    for key, ps in (("cap_e_o", cap_e_o), ("cap_e_r", cap_e_r)):
        v[f"{key}_rows"] = rng(ps, lambda p: p["row"]["difference"])
        flat = [x for p in ps for x in eq(p)]
        v[f"{key}_eq"] = f"{100 * min(flat):+.1f} to {100 * max(flat):+.1f}"
        v[f"{key}_lab"] = rng(ps, lambda p: p["both_at_the_labelled_fraction"]["difference"])
    for key, tab, a_, b_ in (("cap_u", None, "units_physics_svc", "trees_physics_svc"), ("cap_m", None, "mesh_physics_svc", "trees_physics_svc"), ("twig", None, "mesh_physics_svc", "meshnotwigs_physics_svc"),
                             ("des", None, "units_physics_svc", "mesh_physics_svc"), ("ins_u", None, "units_export_svc", "units_physics_svc"), ("ins_t", None, "trees_export_svc", "trees_physics_svc")):
        for tname, tab in (("o", o), ("r", rs)):
            p = tab[(a_, b_, 0, 0)]
            v[f"{key}_{tname}_row"], v[f"{key}_{tname}_eq"], v[f"{key}_{tname}_lab"] = P(p["row"]["difference"]), both(p), lab(p)
            v[f"{key}_{tname}_n"] = f"{p['row']['a_better_on']} of {p['row']['n']}"
            v[f"{key}_{tname}_marks"] = f"{p['row']['fraction_a']:.3f} against {p['row']['fraction_b']:.3f}"
            v[f"{key}_{tname}_labels"] = f"{p['own_label_fraction'][0]:.3f} against {p['own_label_fraction'][1]:.3f}"
    p = o[("trees_export_svc", "trees_physics_svc", 1, 0)]
    v["ins_t_o_row_s1"], v["ins_t_o_eq_s1"], v["ins_t_o_lab_s1"] = P(p["row"]["difference"]), both(p), lab(p)
    p = rs[("trees_export_svc", "trees_physics_svc", 1, 0)]
    v["ins_t_r_row_s1"], v["ins_t_r_eq_s1"] = P(p["row"]["difference"]), both(p)
    p = rs[("units_export_svc", "units_physics_svc", 1, 0)]
    v["ins_u_r_row_s1"] = P(p["row"]["difference"])
    p = g[("units_export_svc", "trees_export_svc", 0, 0)]
    v["cap_g_row"], v["cap_g_eq"], v["cap_g_lab"] = P(p["row"]["difference"]), both(p), lab(p)
    v["cap_g_labels"] = f"{p['own_label_fraction'][0]:.3f} against {p['own_label_fraction'][1]:.3f}"
    for test, key in (("octa500_3m", "o"), ("rose1_svc", "r")):
        for name, k2 in (("trees_export_svc", "te"), ("units_export_svc", "ue")):
            p = s[(name, test, 0, 1)]
            v[f"seed_{k2}_{key}_row"], v[f"seed_{k2}_{key}_eq"], v[f"seed_{k2}_{key}_lab"] = P(p["row"]["difference"]), both(p), lab(p)
            v[f"seed_{k2}_{key}_n"] = f"{p['row']['a_better_on']} of {p['row']['n']}"
            v[f"seed_{k2}_{key}_marks"] = f"{p['row']['fraction_a']:.4f} and {p['row']['fraction_b']:.4f}"
    ab = lambda x: f"{100 * abs(x):.1f}"  # noqa: E731
    for key, test in (("o", "octa500_3m"), ("r", "rose1_svc")):
        p = s[("trees_export_svc", test, 0, 1)]
        v[f"seed_te_{key}_row_abs"], v[f"seed_te_{key}_lab_abs"] = ab(p["row"]["difference"]), ab(p["both_at_the_labelled_fraction"]["difference"])
        v[f"seed_te_{key}_eq_abs"] = f"{ab(p['b_at_a' + q + 's_fraction']['difference'])} and {ab(p['a_at_b' + q + 's_fraction']['difference'])}"
    v["seed_lab_max_o"] = ab(max(abs(p["both_at_the_labelled_fraction"]["difference"]) for k, p in s.items() if k[1] == "octa500_3m"))
    caps = cap_e_o + [o[("units_physics_svc", "trees_physics_svc", 0, 0)], o[("mesh_physics_svc", "trees_physics_svc", 0, 0)]]
    v["cap_lab_all"] = f"{100 * min(p['both_at_the_labelled_fraction']['difference'] for p in caps):+.1f} to {100 * max(p['both_at_the_labelled_fraction']['difference'] for p in caps):+.1f}"
    nulls = [abs(s[("nullcurves", "octa500_3m", i, j)]["row"]["difference"]) for i, j in ((0, 1), (0, 2), (1, 2))]
    nulls_lab = [abs(s[("nullcurves", "octa500_3m", i, j)]["both_at_the_labelled_fraction"]["difference"]) for i, j in ((0, 1), (0, 2), (1, 2))]
    v["null_o_rows"], v["null_o_lab"] = f"{100 * max(nulls):.1f}", f"{100 * max(nulls_lab):.1f}"
    p = s[("nullcurves", "octa500_3m", 1, 2)]
    v["null_o_12_n"] = f"{max(p['row']['a_better_on'], p['row']['n'] - p['row']['a_better_on'])} of {p['row']['n']} eyes"
    p = s[("nullcurves", "rose1_svc", 0, 1)]
    v["null_r_row"], v["null_r_lab"] = f"{100 * abs(p['row']['difference']):.1f}", f"{100 * abs(p['both_at_the_labelled_fraction']['difference']):.1f}"
    kr = [abs(s[("kreitner", "octa500_3m", i, j)]["both_at_the_labelled_fraction"]["difference"]) for i, j in ((0, 1), (0, 2), (1, 2))]
    v["kreitner_o_lab"] = f"{100 * max(kr):.1f}"

    no = nets["octa500_3m"]
    six = [no[(n, 0)] for n in T.SVC6] + [no[("units_export_svc", 1)], no[("trees_export_svc", 1)]]
    v["own_val_marks"] = f"{min(x['on_its_own_validation_pictures']['pred_fraction'] for x in six):.3f} to {max(x['on_its_own_validation_pictures']['pred_fraction'] for x in six):.3f}"
    v["own_val_label"] = f"{min(x['on_its_own_validation_pictures']['label_fraction'] for x in six):.3f} to {max(x['on_its_own_validation_pictures']['label_fraction'] for x in six):.3f}"
    v["own_val_dice"] = f"{min(x['on_its_own_validation_pictures']['dice'] for x in six):.2f} to {max(x['on_its_own_validation_pictures']['dice'] for x in six):.2f}"
    v["real_marks"] = f"{min(x['own_threshold']['fraction'] for x in six):.3f} to {max(x['own_threshold']['fraction'] for x in six):.3f}"
    loss = lambda x: 1.0 - x["own_threshold"]["fraction"] / x["on_its_own_validation_pictures"]["pred_fraction"]  # noqa: E731
    v["pilot_loss"] = f"{100 * min(loss(x) for x in six):.0f} to {100 * max(loss(x) for x in six):.0f} %"
    v["kr_loss"] = f"{100 * loss(no[('kreitner', 0)]):.0f} and {100 * loss(no[('kreitnerstroke', 0)]):.0f} %"
    v["null_loss"] = f"{100 * loss(no[('nullcurves', 0)]):.0f} %"
    low = [x["at_the_labelled_fraction"]["threshold"] for x in six if x["set"] != "pilot_trees_physics_svc"]
    v["thr_needed"] = f"{min(low):.4f} to {max(low):.4f}"
    missed = json.loads((T.OUT / "v6c_missed.json").read_text())
    pm = [x["of_it_output_under_0.01"] for x in missed.values() if x["tag"].startswith("pilot_")]
    km = [x["of_it_output_under_0.01"] for x in missed.values() if x["tag"].startswith("kreitner")]
    v["missed_under_001"] = f"{100 * min(pm):.0f} to {100 * max(pm):.0f} %"
    v["missed_under_001_kr"] = f"{100 * min(km):.0f} to {100 * max(km):.0f} %"
    v["thr_needed_tp"] = f"{no[('trees_physics_svc', 0)]['at_the_labelled_fraction']['threshold']:.3f}"
    ks = no[("kreitnerstroke", 0)]
    v["ks_own"], v["ks_own_label"], v["ks_real"], v["ks_row"] = (f"{ks['on_its_own_validation_pictures']['pred_fraction']:.3f}", f"{ks['on_its_own_validation_pictures']['label_fraction']:.3f}",
                                                                   f"{ks['own_threshold']['fraction']:.3f}", f"{ks['own_threshold']['dice']:.3f}")
    v["ks_lab"] = f"{ks['at_the_labelled_fraction']['dice']:.3f}"
    cap4 = [no[(n, 0)] for n in ("units_export_svc", "units_physics_svc", "mesh_physics_svc", "meshnotwigs_physics_svc")]
    v["cap4_lab"] = f"{min(x['at_the_labelled_fraction']['dice'] for x in cap4):.3f} to {max(x['at_the_labelled_fraction']['dice'] for x in cap4):.3f}"
    v["cap4_be"] = f"{min(x['break_even_per_image'] for x in cap4):.3f} to {max(x['break_even_per_image'] for x in cap4):.3f}"
    v["kr_lab"], v["kr_be"] = f"{no[('kreitner', 0)]['at_the_labelled_fraction']['dice']:.3f}", f"{no[('kreitner', 0)]['break_even_per_image']:.3f}"
    v["null_lab"] = f"{no[('nullcurves', 0)]['at_the_labelled_fraction']['dice']:.3f}"
    v["trees_lab"] = f"{no[('trees_export_svc', 0)]['at_the_labelled_fraction']['dice']:.3f}, {no[('trees_export_svc', 1)]['at_the_labelled_fraction']['dice']:.3f} and {no[('trees_physics_svc', 0)]['at_the_labelled_fraction']['dice']:.3f}"
    worst_gap = max(abs(x["at_the_labelled_fraction"]["dice"] - x["break_even_per_image"]) for x in no.values())
    v["be_gap"] = f"{100 * worst_gap:.1f}"
    v["null_rose_rows"] = f"{100 * min(p['row']['difference'] for p in null_rose.values()):+.1f} to {100 * max(p['row']['difference'] for p in null_rose.values()):+.1f}"
    v["null_rose_eq"] = f"{100 * min(p['at_equal_marked_fractions'] for p in null_rose.values()):+.1f} to {100 * max(p['at_equal_marked_fractions'] for p in null_rose.values()):+.1f}"
    v["null_rose_lab"] = f"{100 * min(p['both_at_the_labelled_fraction']['difference'] for p in null_rose.values()):+.1f} to {100 * max(p['both_at_the_labelled_fraction']['difference'] for p in null_rose.values()):+.1f}"
    v["null_octa_rows"] = f"{100 * min(p['row']['difference'] for p in null_octa.values()):+.1f} to {100 * max(p['row']['difference'] for p in null_octa.values()):+.1f}"
    v["null_octa_lab"] = f"{100 * min(p['both_at_the_labelled_fraction']['difference'] for p in null_octa.values()):+.1f} to {100 * max(p['both_at_the_labelled_fraction']['difference'] for p in null_octa.values()):+.1f}"
    _, earl_rose = T.table_bar("rose1_svc", "earlier simulator")
    ue = [earl_rose[("units_export_svc", 0)], earl_rose[("units_export_svc", 1)]]
    v["ue_kr_rose_rows"] = " and ".join(P(x["row"]["difference"]) for x in ue)
    v["ue_kr_rose_eq"] = " and ".join(P(x["at_equal_marked_fractions"]) for x in ue)
    nr = nets["rose1_svc"]
    v["null_rose_marks"] = f"{nr[('nullcurves', 0)]['own_threshold']['fraction']:.3f}"
    v["null_rose_own"] = f"{nr[('nullcurves', 0)]['on_its_own_validation_pictures']['pred_fraction']:.3f}"
    v["ue_rose_own"], v["ue_rose_real"] = f"{nr[('units_export_svc', 0)]['on_its_own_validation_pictures']['pred_fraction']:.3f}", f"{nr[('units_export_svc', 0)]['own_threshold']['fraction']:.3f}"
    ng = nets["giarratano"]
    v["ue_g_lab"], v["ue_g_row"] = f"{ng[('units_export_svc', 0)]['at_the_labelled_fraction']['dice']:.3f}", f"{ng[('units_export_svc', 0)]['own_threshold']['dice']:.3f}"
    v["null_g_lab"], v["kr_g_lab"] = f"{ng[('nullcurves', 0)]['at_the_labelled_fraction']['dice']:.3f}", f"{ng[('kreitner', 0)]['at_the_labelled_fraction']['dice']:.3f}"

    tiles = [json.loads((T.OUT / "v5" / f"giarratano__{n}.json").read_text())["tiles"]["all"] for n in T.SVC6]
    v["within2_square"] = ", ".join(f"{x['extra_within_2px_square']['mean']:.2f}" for x in tiles)
    v["within2_diamond"] = ", ".join(f"{x['extra_within_2px_diamond']['mean']:.2f}" for x in tiles)
    dp, de = deep["nets"]["pilot_units_physics_dvc"], deep["nets"]["pilot_units_export_dvc"]
    at = lambda n, thr, k="cl_f1": next(x for x in n["sweep"] if x["threshold"] == thr)[k]  # noqa: E731
    v["deep_p_70"], v["deep_p_75"] = f"{at(dp, 0.7):.3f}", f"{at(dp, 0.75):.3f}"
    v["deep_e_best"], v["deep_e_best_thr"], v["deep_e_row"] = f"{de['best_of_all_thresholds_tried']['cl_f1']:.3f}", str(de["best_of_all_thresholds_tried"]["threshold"]), f"{de['at_its_threshold']['cl_f1']:.3f}"
    pr = deep["pair"]
    m1, m2 = pr["thin volume moved to the picture plane's marked fraction"], pr["picture plane moved to the thin volume's marked fraction"]
    v["deep_eq"] = f"{100 * abs(m2['difference']):.1f} and {100 * abs(m1['difference']):.1f}"
    v["deep_p_732"], v["deep_p_732_thr"] = f"{m1['b']:.3f}", f"{m1['threshold_b']:.3f}"
    hist = json.loads((T.OUT / "v4" / "dev__sim__pilot_units_physics_dvc__rose1_dvc__unet__s0.json").read_text())
    grid = hist["threshold"]["scores_over_the_grid"]
    v["deep_p_own_70"], v["deep_p_own_75"] = f"{grid[13]:.3f}", f"{grid[14]:.3f}"
    jobs = t["jobs"]
    v["retrain_cpu"] = f"{sum(j['cpu_user_s'] + j['cpu_sys_s'] for j in jobs.values()) / 60:.0f}"
    v["retrain_peak"] = f"{max(j['peak_rss_mb'] for j in jobs.values()):.0f}"
    v["real_train_s"] = f"{t['real']['giarratano']['train_time_s']:.0f} s and {t['real']['octa500_3m']['train_time_s']:.0f} s"

    text = (HERE / "report_template.txt").read_text()
    missing = sorted(set(re.findall(r"<<([A-Za-z0-9_]+)>>", text)) - set(v))
    for k, val in v.items():
        text = text.replace(f"<<{k}>>", val)
    if missing:
        print("places of the template without a value:", missing)
        return 1
    TARGET.write_text(text)
    print(f"wrote {TARGET} ({len(text.splitlines())} lines, {len(text):,} characters); values filled: {len(v)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

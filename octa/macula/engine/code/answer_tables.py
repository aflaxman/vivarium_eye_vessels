"""The two tables of section 2 of the answer, written from work/scan/NAME.json (no number typed by hand).

    py.sh code/answer_tables.py   -> tables/table_2_1.md, tables/table_2_2.md, tables/table_2_2_costs.md
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def s(name):
    return json.loads((HERE / "work" / "scan" / f"{name}.json").read_text())["summary"]


def circles(d, suffix=""):
    return " / ".join(f"{d[f'rows_on_{r}{suffix}']:.1f}" for r in ("0.6", "0.8", "1.0", "1.2"))


T1 = [
    ("base", "none"),
    ("q0_3", "`q0` 3 (everywhere)"),
    ("pam4", "`plastic_age_macula` 4"),
    ("wave0", "`macula_wave` 0"),
    ("h_mac14", "`h_macula` 0.14 (less demand)"),
    ("fg0", "`foveal_gain` 0"),
    ("fg0_pam4", "`foveal_gain` 0 and `plastic_age_macula` 4"),
    ("fgneg", "`foveal_gain` -0.45"),
    ("geo_slack", "geometry only: `straighten_diameters` 2, `straighten_min` 0.02"),
]
lines = ["| variant | change | supplying vessels | side branches per mm | Strahler drop | rows across 0.6 / 0.8 / 1.0 / 1.2 mm | of 15 um and more on 1.2 mm | of 20 um and more on 1.2 mm | straight rows aimed at the fovea on 1.2 mm | rows of 15 to 20 um off a line (um rms) | arterial flow across 1.2 mm (mm2) | days of development |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for name, change in T1:
    d = s(name)
    lines.append(f"| `{name}` | {change} | {d['supplying_n']:.1f} | {d['side_branches_per_mm']:.2f} | {d['orders_dropped']:.2f} | {circles(d)} | {d['rows_on_1.2_ge15']:.1f} | {d['rows_on_1.2_ge20']:.1f} | {d['straight_radial_on_1.2']:.1f} | {d['rms_um_15to20_median']:.1f} | {d['artery_flow_in_1.2']:.1f} | {d['steps']:.0f} |")
lines.append("| real | | 14 to 18 described | about 8 (ten generations per 1.2 mm) | 3.5 (one reading) | stand out: 4.5-5.3 / 8.9-10.1 / 11.9-12.6 / 13.7-15.5 | | | spokes: 4.0 | lines that look 20 to 26 um: 4.4 to 5.7 | | |")
(HERE / "tables" / "table_2_1.md").write_text("\n".join(lines) + "\n")

T2 = [
    ("base", "none"),
    ("tthin0", "1 with share 0"),
    ("tthinneg", "1 with share -1"),
    ("fine3", "2 (gain 3) while developing"),
    ("fine3_tthin0", "1 (share 0) and 2 (gain 3) while developing"),
    ("tthinneg_f15", "1 and 2 (gain 1.5) while developing"),
    ("fine3_tthinneg", "1 and 2 (gain 3) while developing"),
    ("ref40_f15_tm1_nt", "3 (gain 1.5)"),
    ("ref40_f3_tm1_nt", "3 (gain 3)"),
    ("ref40_f15_tm1_nt_hold", "3 (gain 1.5), every vessel of 0.485 mm2 held"),
    ("ref40_f15_tm1_nt_hold_b03", "3 (gain 1.5), every vessel of 0.3 mm2 held"),
    ("ref40_f15_tm1_nt_hold_tq25", "3 (gain 1.5), held, the whole template from 0.25 mm2"),
    ("ref40_f15_tm1_nt_b03", "3 (gain 1.5), limit 0.3 mm2, not held"),
    ("ref40_f3_tm1", "3 (gain 3) with the touch penalty"),
    ("ref40_f0_tm1_nt", "3 without the fine law"),
    ("tthinneg_ref40", "1 while developing, and 3 (gain 3)"),
]
head = "| variant | rules | supplying vessels | lumen at entry / after 1.2 mm (um) | side branches per mm | Strahler drop | rows across 0.6 / 0.8 / 1.0 / 1.2 mm | of 15 um and more on the four circles | of 20 um and more | of 25 um and more on 1.2 mm | straight rows aimed at the fovea on 1.2 mm |"
lines = [head, "|---|" + "---|" * 10]
costs = ["| variant | rows off a line, um rms: under 15 / 15 to 20 / 20 to 25 / 25 um and more | rows of 20 um and more on 0.8 to 1.2 mm: within 20 degrees of the radius / straight over 200 um | kept length at the 15 um cut (mm/mm2) / artery-vein crossings | the same at a 20 um cut | rows of 25 um and more on 0.45 mm | vessel of 20 um and more within 0.8 mm (mm per eye) / of it round the fovea | the same at 0.8 to 1.5 mm | nearest vessel of 30 um (mm) |", "|---|" + "---|" * 8]
for name, rules in T2:
    path = HERE / "work" / "scan" / f"{name}.json"
    if not path.exists():
        continue
    d = s(name)
    lines.append(f"| `{name}` | {rules} | {d['supplying_n']:.1f} | {d['supplying_lumen_start_median']:.1f} / {d['supplying_lumen_after_1.2mm_median']:.1f} | {d['side_branches_per_mm']:.2f} | {d['orders_dropped']:.2f} | {circles(d)} | {circles(d, '_ge15')} | {circles(d, '_ge20')} | {d['rows_on_1.2_ge25']:.1f} | {d['straight_radial_on_1.2']:.1f} |")
    if "wide_radial_share" in d:
        costs.append(f"| `{name}` | {d['rms_um_lt15_median']:.1f} / {d['rms_um_15to20_median']:.1f} / {d['rms_um_20to25_median']:.1f} / {d['rms_um_ge25_median']:.1f} | {d['wide_radial_share']:.2f} / {d['wide_straight_share']:.2f} | {d['kept_mm_per_mm2_cut15']:.2f} / {d['av_crossings_cut15']:.1f} | {d['kept_mm_per_mm2_cut20']:.2f} / {d['av_crossings_cut20']:.1f} | {d['rows_on_0.45_ge25']:.1f} | {d['all_mm_within_0.8_ge20']:.2f} / {d['round_mm_within_0.8_ge20']:.2f} | {d['all_mm_0.8_to_1.5_ge20']:.2f} / {d['round_mm_0.8_to_1.5_ge20']:.2f} | {d['nearest_ge30_mm']:.2f} |")
lines.append("| real | | 14 to 18 described | | about 8 | 3.5 (one reading) | stand out: 4.5-5.3 / 8.9-10.1 / 11.9-12.6 / 13.7-15.5 | | | 9.6 look 26 um or wider | spokes: 4.0 |")
costs.append("| real | under 15 um: none; lines that look 20 to 26 um wide: 4.4 to 5.7; vessels that stand out: 5.3 | 0.38 to 0.40 / 0.52 (of those that stand out) | 4.4 marked thick (ROSE); 2.8 large vessel (OCTA-500) / 17.2 +- 8.4 | | 0.47 look 26 um or wider | | | |")
(HERE / "tables" / "table_2_2.md").write_text("\n".join(lines) + "\n")
(HERE / "tables" / "table_2_2_costs.md").write_text("\n".join(costs) + "\n")
print(open(HERE / "tables" / "table_2_1.md").read())
print(open(HERE / "tables" / "table_2_2.md").read())
print(open(HERE / "tables" / "table_2_2_costs.md").read())

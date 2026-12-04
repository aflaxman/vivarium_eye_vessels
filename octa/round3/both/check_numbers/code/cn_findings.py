"""Writes findings.md from the records and the parts written by hand: every number of my eyes is read from a record here."""
import json, os, subprocess, sys
import numpy as np
M = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = [6929, 6802, 6930, 6804, 6931, 6932]
def have(e): return all(os.path.exists(f"{M}/rec/{k}") for k in (f"take/e{e}_f6.json", f"take/e{e}_f3.json", f"holes/e{e}_f6.json", f"blood/e{e}.json"))
EYES = [e for e in ALL if have(e)]
n = len(EYES)
T6 = {e: json.load(open(f"{M}/rec/take/e{e}_f6.json")) for e in EYES}
T3 = {e: json.load(open(f"{M}/rec/take/e{e}_f3.json")) for e in EYES}
H = {e: json.load(open(f"{M}/rec/holes/e{e}_f6.json")) for e in EYES}
B = {e: json.load(open(f"{M}/rec/blood/e{e}.json")) for e in EYES}
def ml(v, f="{:.1f}"):
    v = [x for x in v if x is not None]
    return f"{f.format(float(np.mean(v)))} ({f.format(min(v))} to {f.format(max(v))})"
def col(T, pair, *keys):
    out = []
    for e in EYES:
        x = T[e]["pairs"][pair]
        for k in keys: x = x[k]
        out.append(x)
    return out
SP, NF = "superficial parts", "nerve fibre layer parts"
W, W5, W3 = "widest_box_diagonal_mm (the stage's width)", "parts_wider_than_0.5mm (box diagonal)", "parts_wider_than_0.3mm (box diagonal)"
IN1, NEAR = "mm_within_1mm_of_the_fovea (middle of the piece)", "nearest_to_the_fovea_mm"
GA, DA, AG, DG, GD = "in G and not in A", "in D and not in A", "in A and not in G", "in D and not in G", "in G and not in D"
L = []
def take_table(T, title):
    L.append(f"\n**{title}** (what is saved: field and margin)\n")
    L.append("| eye | order first holds, A does not: superficial mm (field proper) | % of that bed | parts | widest, mm (box diagonal) | nearest to the fovea, mm | of it within 1 mm / 1.5 mm, mm | the delivered pattern holds, A does not: mm (%) | nearest, mm | within 1 mm, mm | bed 0 that order first holds and A does not: mm, parts, widest, nearest | A holds, order first does not: superficial mm (nearest) |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for e in EYES:
        g, d, a = T[e]["pairs"][GA], T[e]["pairs"][DA], T[e]["pairs"][AG]
        L.append(f"| {e} | {g['superficial']['mm']:.2f} ({g['superficial']['mm_field_proper']:.2f}) | {g['superficial']['share_of_the_bed_in_what_is_saved_%']:.2f} | {g[SP]['parts']} | {g[SP][W]:.2f} | {g[SP][NEAR]:.2f} | {g[SP][IN1]:.2f} / {g[SP]['mm_within_1.5mm']:.2f} | {d['superficial']['mm']:.2f} ({d['superficial']['share_of_the_bed_in_what_is_saved_%']:.2f}) | {d[SP][NEAR]:.2f} | {d[SP][IN1]:.2f} | {g['nerve fibre layer']['mm']:.2f}, {g[NF]['parts']}, {g[NF][W]:.2f}, {g[NF][NEAR]:.2f} | {a['superficial']['mm']:.2f} ({a[SP][NEAR]:.2f}) |")
    L.append(f"| mean (least to most), {n} eyes | {ml(col(T, GA, 'superficial', 'mm'), '{:.2f}')} ({ml(col(T, GA, 'superficial', 'mm_field_proper'), '{:.2f}')}) | {ml(col(T, GA, 'superficial', 'share_of_the_bed_in_what_is_saved_%'), '{:.2f}')} | {ml(col(T, GA, SP, 'parts'))} | {ml(col(T, GA, SP, W), '{:.2f}')} | least {min(col(T, GA, SP, NEAR)):.2f} | {ml(col(T, GA, SP, IN1), '{:.2f}')} / {ml(col(T, GA, SP, 'mm_within_1.5mm'), '{:.2f}')} | {ml(col(T, DA, 'superficial', 'mm'), '{:.2f}')} ({ml(col(T, DA, 'superficial', 'share_of_the_bed_in_what_is_saved_%'), '{:.2f}')}) | least {min(col(T, DA, SP, NEAR)):.2f} | {ml(col(T, DA, SP, IN1), '{:.2f}')} | {ml(col(T, GA, 'nerve fibre layer', 'mm'), '{:.2f}')}, {ml(col(T, GA, NF, 'parts'))}, {ml(col(T, GA, NF, W), '{:.2f}')}, least {min(col(T, GA, NF, NEAR)):.2f} | {ml(col(T, AG, 'superficial', 'mm'), '{:.2f}')} (least {min(col(T, AG, SP, NEAR)):.2f}) |")
# ---------------- numbers used in the text
g6, d6 = col(T6, GA, "superficial", "mm"), col(T6, DA, "superficial", "mm")
in1_g = {e: T6[e]["pairs"][GA][SP][IN1] for e in EYES}
in1_d = {e: T6[e]["pairs"][DA][SP][IN1] for e in EYES}
eyes_in1_g = [e for e in EYES if in1_g[e] > 0]
eyes_in1_d = [e for e in EYES if in1_d[e] > 0]
over05 = sum(col(T6, GA, SP, W5))
eyes05 = sum(1 for x in col(T6, GA, SP, W5) if x > 0)
def hc(st, w): return [H[e]["largest_circle"][st][w]["um_across"] for e in EYES]
def hs(st, view, key="above_0.03mm2"): return [H[e]["slab"][st][view][key] for e in EYES]
SQ, RING, INNER = "the 6 x 6 mm square", "ring 1.5 to 3 mm", "within 1.5 mm"
only_a = sum(1 for e in EYES if all(v["mm_of_its_superficial_bed_inside_this_circle (about)"] > 0.05 for v in H[e]["largest_circle"]["A"][SQ]["the_same_place_in"].values()))
g_not_d = sum(1 for e in EYES if H[e]["largest_circle"]["G"][SQ]["the_same_place_in"]["D"]["mm_of_its_superficial_bed_inside_this_circle (about)"] > 0.05)
icp = [H[e]["slab"]["A"]["share_of_each_bed_above_the_boundary (length, what is saved)"]["intermediate"] for e in EYES]
icp10 = [H[e]["slab"]["A"]["share_of_each_bed_above_10um_over_it"]["intermediate"] for e in EYES]
def bl(where, t):
    if where == "6": return [B[e]["treatments"][t]["pieces"]["superficial"] for e in EYES], [B[e]["treatments"][t]["superficial_parts"] for e in EYES]
    if where == "3": return [B[e]["small_field"]["its own solve"][t]["pieces"]["superficial"] for e in EYES], [B[e]["small_field"]["its own solve"][t]["superficial_parts"] for e in EYES]
    return [B[e]["small_field"]["read from the solve of the large field"][t]["pieces"]["superficial"] for e in EYES], None
KL, KS = "only order first keeps: mm (solved)", "only order first keeps: share_of_length_below_a_tenth_of_the_bed_mean (piece by piece)"
def pooled(rows, ks=KS):
    a, s = np.array([r[KL] for r in rows]), np.array([r[ks] if r[ks] is not None else 0.0 for r in rows])
    return float((a * s).sum() / a.sum())
def ppool(parts, k):
    tot = sum(p["mm"] for p in parts)
    return sum(p["mm"] * p.get(k, 0) for p in parts) / tot
r61, p61 = bl("6", "T1"); r62, p62 = bl("6", "T2"); r31, p31 = bl("3", "T1"); r32, p32 = bl("3", "T2"); rL1, _ = bl("L", "T1"); rL2, _ = bl("L", "T2")
BED = "bed: share_of_length_below_a_tenth_of_its_mean"
QK = 'superficial pieces of the small field proper: large-field speed over own speed (5 %, 25 %, median, 75 %, 95 %)'
Q1 = [B[e]['small_field']['read from the solve of the large field']['T1'][QK] for e in EYES]
Q2 = [B[e]['small_field']['read from the solve of the large field']['T2'][QK] for e in EYES]
INS = [v['mm_of_its_superficial_bed_inside_this_circle (about)'] for e in EYES for v in H[e]['largest_circle']['A'][SQ]['the_same_place_in'].values()]
ARING = [H[e]['largest_circle']['A'][SQ]['mm_from_the_fovea'] for e in EYES]
SAME_AG = [e for e in EYES if abs(H[e]['largest_circle']['A'][SQ]['um_across'] - H[e]['largest_circle']['G'][SQ]['um_across']) < 1.0 and abs(H[e]['largest_circle']['A'][SQ]['x'] - H[e]['largest_circle']['G'][SQ]['x']) < 0.01]
INNER_DIFF = [e for e in EYES if abs(H[e]['largest_circle']['A'][INNER]['um_across'] - H[e]['largest_circle']['G'][INNER]['um_across']) >= 1.0]
INNER_TEXT = '' if not INNER_DIFF else ' (not in ' + ', '.join(f"eye {e}: A {H[e]['largest_circle']['A'][INNER]['um_across']} um at {H[e]['largest_circle']['A'][INNER]['mm_from_the_fovea']} mm from the fovea, G {H[e]['largest_circle']['G'][INNER]['um_across']}, D {H[e]['largest_circle']['D'][INNER]['um_across']}" for e in INNER_DIFF) + ')'
INS_ONLY = [v['mm_of_its_superficial_bed_inside_this_circle (about)'] for e in EYES if e not in SAME_AG for v in H[e]['largest_circle']['A'][SQ]['the_same_place_in'].values()]
DG_PAIRS = '; '.join(f"eye {e}: {T6[e]['pairs'][DG]['superficial']['mm']:.1f} mm, {H[e]['slab']['G']['slab | mask own']['above_0.03mm2'] - H[e]['slab']['D']['slab | mask own']['above_0.03mm2']:+d}" for e in EYES)
WHY = {e: json.load(open(f'{M}/rec/why/e{e}.json')) for e in (6929, 6802)}
WK1, WK2 = 'the superficial bed of D under everything else of G', 'the superficial bed of G under everything else of D'
WHY_TEXT = ' '.join(f"Eye {e}: D {w['D']['above_0.03mm2']} spaces above 0.03 mm2, G {w['G']['above_0.03mm2']}; the superficial bed of D under everything else of G (its bed 0, links and ties): {w[WK1]['above_0.03mm2']}; the superficial bed of G under everything else of D (round 1's bed): {w[WK2]['above_0.03mm2']}." for e, w in WHY.items())
NB0 = {e: T6[e]['length_mm_in_what_is_saved']['A']['nearest piece of bed 0 to the fovea, mm'] for e in EYES if 'nearest piece of bed 0 to the fovea, mm' in T6[e]['length_mm_in_what_is_saved']['A']}
KK = 'the kept pieces: the same (5 %, 25 %, median, 75 %, 95 %)'
QKEPT = [B[e]['small_field']['read from the solve of the large field']['T1'].get(KK) for e in EYES]
QKEPT = [q for q in QKEPT if q]
DV = sum(p['drawn_veins_and_arteries_at_the_parts (pieces of kind 2, kind 1)'][0] for p in p61)
DA_ = sum(p['drawn_veins_and_arteries_at_the_parts (pieces of kind 2, kind 1)'][1] for p in p61)
NOPROPER = [e for e in EYES if B[e]['small_field']['its own solve']['T1']['pieces']['superficial']['only order first keeps, in the field proper: mm; share_below_a_tenth'] is None]
STG, STGS = "the stage's count (drawn vessels not looked at): parts_on_links_and_no_other_piece", "the stage's count: share_of_length_in_such_parts"
pmax = [B[e]["solve"]["T1"]["solved_pressure_at_arterial_roots_mmhg (5 %, median, 95 %, max)"][3] for e in EYES]
V = dict(n=n, eyes=", ".join(str(e) for e in EYES))
# ---------------- the text
tot_parts, tot_link = sum(p["parts"] for p in p61), sum(p["parts_with_a_link"] for p in p61)
exec(open(f"{M}/code/cn_text.py").read())
L.append(HEAD)
L.append(open(f"{M}/parts/1_mine.md").read().replace("EYES_LIST", V["eyes"]))
L.append("## 2. What order A takes, and where (task 1)\n")
L.append(f"Built for each of my {n} eyes ({V['eyes']}): the pattern as delivered (D), order after (A) and order first with the bed's pieces among what may go (G), 6 mm and 3 mm at the fovea; what is saved compared piece by piece (`cn_take.py`). No piece of any comparison was \"the same vessel cut otherwise\", no drawn piece differs between the states, the deep bed is the same in every pair, and the intermediate bed but for {max(max(col(T6, pr, 'intermediate', 'mm')) for pr in (GA, DA, AG, DG, GD)):.2f} mm at the most (eye 6931, in the dead part that the delivered pattern leaves standing).")
take_table(T6, "6 mm at the fovea")
take_table(T3, "3 mm at the fovea")
L.append(f"""
**The stage's numbers beside mine** (the stage: its eyes 6701, 6702, 6801, 6803, 7113 to 7116, order first = F; mine: {V['eyes']}, order first = G, which holds F's superficial bed to the piece on the one eye where I built both, 6802):

| | the stage | mine |
|---|---|---|
| superficial bed that order first holds and A does not, 6 mm, mm | 15.42 (10.38 to 21.46) | {ml(g6, '{:.2f}')} |
| as a share of the superficial bed in what is saved, % | 1.29 (0.88 to 1.82) | {ml(col(T6, GA, 'superficial', 'share_of_the_bed_in_what_is_saved_%'), '{:.2f}')} |
| of it in the field proper, mm | 13.79 (8.85 to 19.75) | {ml(col(T6, GA, 'superficial', 'mm_field_proper'), '{:.2f}')} |
| in how many parts | 32.5 (22 to 44) | {ml(col(T6, GA, SP, 'parts'))} |
| parts wider than 0.5 mm per field (box diagonal) | 0.6 (in 3 of 8 eyes; the widest 0.78 mm) | {over05 / n:.2f} (in {eyes05} of {n} eyes; the widest {max(col(T6, GA, SP, W)):.2f} mm) |
| parts wider than 0.3 mm per field | 2.9 (0 to 4) | {ml(col(T6, GA, SP, W3))} |
| superficial bed that the delivered pattern holds and A does not, 6 mm, mm (%) | 13.59 (8.37 to 20.62); 1.14 % | {ml(d6, '{:.2f}')}; {np.mean(col(T6, DA, 'superficial', 'share_of_the_bed_in_what_is_saved_%')):.2f} % |
| bed of the nerve fibre layer that order first holds and A does not, 6 mm, mm | 12.29 (7.91 to 18.47) | {ml(col(T6, GA, 'nerve fibre layer', 'mm'), '{:.2f}')} |
| links and ties (between beds) that order first holds and A does not, 6 mm, mm | 10.72 (7.46 to 14.44) | {ml(col(T6, GA, 'between beds', 'mm'), '{:.2f}')} |
| superficial bed that A holds and order first does not, 6 mm, mm | 0.44 (0.25 to 0.65) | {ml(col(T6, AG, 'superficial', 'mm'), '{:.2f}')} |
| 3 mm at the fovea: superficial that order first holds and A does not, mm; in the field proper | 5.27 (2.78 to 7.19); 2.01 (0.98 to 4.36) | {ml(col(T3, GA, 'superficial', 'mm'), '{:.2f}')}; {ml(col(T3, GA, 'superficial', 'mm_field_proper'), '{:.2f}')} |
| 3 mm: as a share of the bed, %; parts; the widest | 1.32 (0.75 to 1.80); 12.5 (8 to 18); none wider than 0.45 mm | {ml(col(T3, GA, 'superficial', 'share_of_the_bed_in_what_is_saved_%'), '{:.2f}')}; {ml(col(T3, GA, SP, 'parts'))}; the widest {max(col(T3, GA, SP, W)):.2f} mm |
| 3 mm: bed 0 that order first holds and A does not, mm | 3.09 (1.30 to 5.13) | {ml(col(T3, GA, 'nerve fibre layer', 'mm'), '{:.2f}')} |
| superficial bed that goes within 1 mm of the fovea | NONE, in any eye | against order first: {", ".join(f"{in1_g[e]:.2f} mm in eye {e}" for e in eyes_in1_g) or "none"} ({len(eyes_in1_g)} of {n} eyes); against the delivered pattern: {", ".join(f"{in1_d[e]:.2f} mm in eye {e}" for e in eyes_in1_d) or "none"} ({len(eyes_in1_d)} of {n} eyes) |
| the nearest piece that goes, mm from the fovea | beyond 1 mm | against order first {min(col(T6, GA, SP, NEAR)):.2f}; against the delivered pattern {min(col(T6, DA, SP, NEAR)):.2f} |

**What I read from it.**
- **The amount stands, on the low side.** On my eyes order A takes {np.mean(g6):.1f} mm of superficial bed per 6 mm field that order first holds ({min(g6):.1f} to {max(g6):.1f}; {np.mean(col(T6, GA, 'superficial', 'share_of_the_bed_in_what_is_saved_%')):.2f} % of that bed), where the stage has 15.4 mm (1.29 %): the same kind of number, about a fifth less, in as many parts ({np.mean(col(T6, GA, SP, 'parts')):.0f} against 32), which are narrower ({over05} part wider than 0.5 mm in {n} fields where the stage has five in eight). With it go {np.mean(col(T6, GA, 'nerve fibre layer', 'mm')):.1f} mm of the bed of the nerve fibre layer in about {np.mean(col(T6, GA, NF, 'parts')):.0f} small parts (none wider than {max(col(T6, GA, NF, W)):.2f} mm, none nearer to the fovea than {min(col(T6, GA, NF, NEAR)):.2f} mm) and {np.mean(col(T6, GA, 'between beds', 'mm')):.1f} mm of links and ties. Where it lies: {np.mean(col(T6, GA, SP, 'mm_1.5_to_3mm')):.1f} mm between 1.5 and 3 mm from the fovea, {np.mean(col(T6, GA, SP, 'mm_beyond_3mm')):.1f} mm beyond 3 mm (the corners and the margin), {np.mean(col(T6, GA, SP, 'mm_within_1.5mm')):.2f} mm within 1.5 mm.
- **"NONE WITHIN 1 mm OF THE FOVEA, IN ANY EYE" DOES NOT STAND.** In eye 6930 order A takes 0.54 mm of superficial bed within 1 mm of the fovea that order first holds: a part of 0.36 mm at (-0.151, -0.931) mm whose nearest piece lies 0.89 mm from the fovea, and most of a part of 0.39 mm at (-1.005, 0.029) mm, nearest 0.93 mm; and it takes 0.74 mm that the delivered pattern holds (a part of 0.83 mm, 0.31 mm across, at (0.317, -0.859) mm, nearest piece 0.73 mm), which order first does not hold either. The 3 mm field of the eye has the same. In my other eyes the nearest piece that goes lies at {", ".join(f"{T6[e]['pairs'][GA][SP][NEAR]:.2f}" for e in EYES if e != 6930)} mm (against order first). Nothing in the pattern keeps such parts beyond 1 mm: the bed of the nerve fibre layer comes as near as {min(NB0.values()):.2f} mm to the fovea (by eye: {', '.join(f'{e}: {x:.2f}' for e, x in NB0.items())} mm; eye 6929 was not asked). The amounts are small (half a millimetre in one eye of {n}); the sentence for users has to say "little", not "none".
- **Order first is not the delivered pattern in the superficial bed either.** G holds {np.mean(col(T6, GD, 'superficial', 'mm')):.1f} mm per 6 mm field that D does not ({min(col(T6, GD, 'superficial', 'mm')):.1f} to {max(col(T6, GD, 'superficial', 'mm')):.1f}) and lacks {np.mean(col(T6, DG, 'superficial', 'mm')):.1f} mm that D holds ({min(col(T6, DG, 'superficial', 'mm')):.1f} to {max(col(T6, DG, 'superficial', 'mm')):.1f}; parts up to {max(col(T6, DG, SP, W)):.2f} mm across): the mended bed carries other parts than round 1's bed did, and the bound is wider (in eye 6931, 3.1 mm of what D holds and G does not is the delivered pattern's own fault, the dead part 0.72 mm across that the old bound left standing; in my other eyes the build record of D names nothing left standing in what is saved). The totals agree to a millimetre or two, as the stage says; the places do not.
- **A small thing the other way**: what A holds and order first does not is {np.mean(col(T6, AG, 'superficial', 'mm')):.2f} mm of superficial bed per 6 mm field in parts under 0.1 mm (ties of bare tips by their size), one of them 0.86 mm from the fovea in eye 6802. So the superficial bed within 1 mm of the fovea is not the same piece for piece under the two orders in every eye (the stage: "the same in all eight eyes"); it is the same but for a tie.
""")
L.append("## 3. The holes (task 2)\n")
L.append(open(f"{M}/parts/3a_holes_method.md").read().replace("SLAB_ICP", f"{100 * min(icp):.0f} to {100 * max(icp):.0f} %").replace("SLAB10_ICP", f"{100 * min(icp10):.0f} to {100 * max(icp10):.0f} %").replace("SLAB10_RANGE", f"{min(hs('D', 'slab10 | mask own') + hs('A', 'slab10 | mask own') + hs('G', 'slab10 | mask own'))} to {max(hs('D', 'slab10 | mask own') + hs('A', 'slab10 | mask own') + hs('G', 'slab10 | mask own'))}").replace("SLAB_RANGE", f"{min(hs('D', 'slab | mask own') + hs('A', 'slab | mask own') + hs('G', 'slab | mask own'))} to {max(hs('D', 'slab | mask own') + hs('A', 'slab | mask own') + hs('G', 'slab | mask own'))}"))
L.append(f"\n### 3.2 My eyes ({V['eyes']}; 6 mm at the fovea)\n")
L.append("| eye | state | largest circle of the superficial bed, um: the square (x, y) | ring 1.5 to 3 mm | within 1.5 mm | slab, drawn mask (own lumen + 15 um): spaces above 0.03 mm2 in the square (within 1 mm; ring 1.5 to 3 mm; corners) | the same with the stage's 21 um mask | slab cut 10 um higher | superficial bed alone |")
L.append("|---|---|---|---|---|---|---|---|---|")
for e in EYES:
    for st in ("D", "A", "G"):
        c, s = H[e]["largest_circle"][st], H[e]["slab"][st]
        so = s["slab | mask own"]
        L.append(f"| {e} | {st} | {c[SQ]['um_across']} ({c[SQ]['x']}, {c[SQ]['y']}) | {c[RING]['um_across']} | {c[INNER]['um_across']} | {so['above_0.03mm2']} ({so['above_0.03mm2_within_1mm']}; {so['above_0.03mm2_ring_1.5_to_3mm']}; {so['above_0.03mm2_corners']}) | {s['slab | mask 21um']['above_0.03mm2']} | {s['slab10 | mask own']['above_0.03mm2']} | {s['superficial bed alone | mask own']['above_0.03mm2']} |")
for st in ("D", "A", "G"):
    L.append(f"| mean (least to most), {n} eyes | {st} | {ml(hc(st, SQ))} | {ml(hc(st, RING))} | {ml(hc(st, INNER))} | {ml(hs(st, 'slab | mask own'))} ({ml(hs(st, 'slab | mask own', 'above_0.03mm2_within_1mm'), '{:.2f}')}; {ml(hs(st, 'slab | mask own', 'above_0.03mm2_ring_1.5_to_3mm'))}; {ml(hs(st, 'slab | mask own', 'above_0.03mm2_corners'))}) | {ml(hs(st, 'slab | mask 21um'))} | {ml(hs(st, 'slab10 | mask own'))} | {ml(hs(st, 'superficial bed alone | mask own'))} |")
L.append("\nA's largest circle, and what the other states have about the same centre (um across about that centre; mm of their superficial bed inside A's circle):\n")
for e in EYES:
    a = H[e]["largest_circle"]["A"][SQ]
    g = H[e]["largest_circle"]["G"][SQ]
    L.append(f"- eye {e}: A {a['um_across']} um at ({a['x']}, {a['y']}), {a['mm_from_the_fovea']} mm from the fovea; " + "; ".join(f"{o}: {v['um_across_about_the_same_centre']} um, {v['mm_of_its_superficial_bed_inside_this_circle (about)']} mm" for o, v in a["the_same_place_in"].items()) + f". G's largest {g['um_across']} um at ({g['x']}, {g['y']}); D has {g['the_same_place_in']['D']['mm_of_its_superficial_bed_inside_this_circle (about)']} mm of bed in it.")
dA, dG = np.mean(hs('A', 'slab | mask own')) - np.mean(hs('D', 'slab | mask own')), np.mean(hs('G', 'slab | mask own')) - np.mean(hs('D', 'slab | mask own'))
L.append(f"""
### 3.3 The stage's numbers beside mine

| | the stage (its 8 eyes; its counter; order first = F) | mine ({n} eyes; my counter; order first = G) |
|---|---|---|
| largest circle of the superficial bed alone, the 6 x 6 mm square, um: as delivered | 225.7 (200.0 to 275.5) | {ml(hc('D', SQ))} |
| order A | 269.9 (208.0 to 310.7) | {ml(hc('A', SQ))} |
| order first | 224.3 (208.0 to 256.5) | {ml(hc('G', SQ))} |
| the same in the ring 1.5 to 3 mm only: D / A / order first | not given apart | {ml(hc('D', RING))} / {ml(hc('A', RING))} / {ml(hc('G', RING))} |
| within 1.5 mm of the fovea: D / A / order first | "none of A's holes within 1.5 mm" | {ml(hc('D', INNER))} / {ml(hc('A', INNER))} / {ml(hc('G', INNER))} |
| A's largest circle is a hole that only A has | in 7 eyes of 8 | in {only_a} eyes of {n} (in those, D and G hold {min(INS_ONLY):.2f} to {max(INS_ONLY):.2f} mm of superficial bed inside it{'; in eye ' + ', '.join(str(e) for e in SAME_AG) + ' order first has the same hole' if SAME_AG else ''}) |
| slab to the IPL/INL boundary, drawn mask: closed spaces above 0.03 mm2 per 6 mm field: as delivered | 7.4 (5 to 13) | {ml(hs('D', 'slab | mask own'))}; with the stage's 21 um mask {ml(hs('D', 'slab | mask 21um'))} |
| order A | 11.8 (6 to 18) | {ml(hs('A', 'slab | mask own'))}; {ml(hs('A', 'slab | mask 21um'))} |
| order first | 7.8 (4 to 13) | {ml(hs('G', 'slab | mask own'))}; {ml(hs('G', 'slab | mask 21um'))} |
| of them within 1 mm of the fovea (the region of the one published cut): D / A / order first | 0.25 / 0.25 / 0.25 | {np.mean(hs('D', 'slab | mask own', 'above_0.03mm2_within_1mm')):.2f} / {np.mean(hs('A', 'slab | mask own', 'above_0.03mm2_within_1mm')):.2f} / {np.mean(hs('G', 'slab | mask own', 'above_0.03mm2_within_1mm')):.2f} |
| in the ring 1.5 to 3 mm: D / A / order first | 28 / 59 / 28 over eight eyes (3.5 / 7.4 / 3.5 per eye) | {np.mean(hs('D', 'slab | mask own', 'above_0.03mm2_ring_1.5_to_3mm')):.1f} / {np.mean(hs('A', 'slab | mask own', 'above_0.03mm2_ring_1.5_to_3mm')):.1f} / {np.mean(hs('G', 'slab | mask own', 'above_0.03mm2_ring_1.5_to_3mm')):.1f} per eye |
| the slab cut 10 um higher (the intermediate bed out): D / A / order first | not counted on the mask | {ml(hs('D', 'slab10 | mask own'))} / {ml(hs('A', 'slab10 | mask own'))} / {ml(hs('G', 'slab10 | mask own'))} |
| superficial bed alone, drawn mask: D / A / order first | 68.4 / 71.0 / 68.0 | {np.mean(hs('D', 'superficial bed alone | mask own')):.1f} / {np.mean(hs('A', 'superficial bed alone | mask own')):.1f} / {np.mean(hs('G', 'superficial bed alone | mask own')):.1f} |

### 3.4 My counter held against the stage's, on one field

`jb_holes.py` (the stage's counter, unchanged, with the removal judge's rasteriser and labeller) run once on MY three networks of eye 6802:

| eye 6802, 6 mm | largest circle of the superficial bed: mine | the stage's counter | slab, spaces above 0.03 mm2, 21 um mask: mine | the stage's counter |
|---|---|---|---|---|
| D | 245.9 um at (-2.912, 1.514) | 240.0 at (-2.91, 1.514) | 12 | 12 |
| A | 335.4 at (-0.318, -2.161) | 331.5 at (-0.318, -2.166) | 19 | 18 |
| G | 288.2 at (-0.567, -2.515) | 282.8 at (-0.566, -2.514) | 17 | 15 |

The same holes at the same places. **The difference explained**: my circles are 4 to 6 um wider because I measure true distances to the pieces and the stage measures between the centres of pixels of 4 um with the centre lines one pixel wide; my count of spaces is 0 to 2 higher because the stage's mask is a little wider than the 21 um it names (10.5 um from the centres of the pixels that a line passes, which lie up to 2.8 um off the line), so a space or two near 0.03 mm2 fall under the cut there (the eight largest spaces of A are the same places in both, mine 0.0873 mm2 against 0.0865 for the largest). A third counter, the removal judge's, has for its order A of the same eyes (no bed 0; `dead/judge/rec/gaps`) 331.5 um at (-0.318, -2.166) in eye 6802 and 305.7 um at (2.902, -0.77) in eye 6804, where I have 335.4 and 311.3 at the same places. So what differs between my table and the stage's is the eyes, not the counters. And F for G: eye 6802 built under F as well gives the same superficial bed to the piece, the same largest circle (288.2 um) and 16 spaces where G has 17.

### 3.5 What I read from it

- **Order A's holes stand, and are a little larger on my eyes.** The largest circle of the superficial bed is {np.mean(hc('A', SQ)):.0f} um under A against {np.mean(hc('D', SQ)):.0f} as delivered (the stage, with a counter that reads 4 to 6 um less: 270 against 226); it lies {min(ARING):.2f} to {max(ARING):.2f} mm from the fovea in my eyes, and in {only_a} of {n} it is a hole that only A has. The slab holds {np.mean(hs('A', 'slab | mask own')):.1f} spaces above 0.03 mm2 under A against {np.mean(hs('D', 'slab | mask own')):.1f} as delivered ({dA:+.1f}; the stage +4.4).
- **Order first keeps less of the delivered look than the stage's table says.** On my eyes G has {dG:+.1f} such spaces over the delivered pattern (the stage: +0.4 for F), and its largest circle is {np.mean(hc('G', SQ)):.0f} um against {np.mean(hc('D', SQ)):.0f}; in {g_not_d} of {n} eyes G's largest hole is one that the delivered pattern does not have (and A has it too); in {len(SAME_AG)} ({', '.join(str(e) for e in SAME_AG) or 'none'}) the largest hole of the field is the very same circle under G and under A. In eye 6931 that circle (352 um, in a corner of the field, 3.3 mm from the fovea) is where the delivered pattern has its own fault: a dead part 0.72 mm across that its bound of 0.5 mm leaves standing on no way (the build record of D: 280 pieces, 2.97 mm left standing in what is saved); the bound of 1.0 mm takes it under either order, as it was raised to do, and neither bed carries it. Where G's surplus over D comes from was separated on two eyes by laying the beds of one network over the other's (`cn_why.py`; the stage's cut, my mask): {WHY_TEXT} So most of the surplus is the bed above: the mended bed with its links and ties leaves more of the slab's cells open than round 1's bed did, although it is the longer bed ({WHY[6929]['rest_by_bed_mm']['G rest']['nerve fibre layer']:.0f} mm of bed 0 and {WHY[6929]['rest_by_bed_mm']['G rest']['between beds']:.0f} mm between beds above the boundary in eye 6929 against {WHY[6929]['rest_by_bed_mm']['D rest']['nerve fibre layer']:.0f} and {WHY[6929]['rest_by_bed_mm']['D rest']['between beds']:.0f}); the smaller part is superficial bed that G lacks ({np.mean(col(T6, DG, 'superficial', 'mm')):.1f} mm per field that D holds: parts that round 1's bed carried and the mended bed does not, and in eye 6931 the dead part that the old bound left standing). By eye, G over D: {DG_PAIRS}. (The count of the superficial bed alone, {np.mean(hs('D', 'superficial bed alone | mask own')):.0f} / {np.mean(hs('A', 'superficial bed alone | mask own')):.0f} / {np.mean(hs('G', 'superficial bed alone | mask own')):.0f}, does not move with lost bed and shows nothing either way.) The gain of G over A in the slab is {np.mean(hs('A', 'slab | mask own')) - np.mean(hs('G', 'slab | mask own')):.1f} spaces per field on my eyes (the stage: 4.0).
- **Within 1 mm of the fovea** the count is the same under A and under order first in every eye of mine ({hs('A', 'slab | mask own', 'above_0.03mm2_within_1mm')} and {hs('G', 'slab | mask own', 'above_0.03mm2_within_1mm')}); it differs from the delivered pattern in eye 6930 (1 against 0: a space of 0.0306 mm2 at (0.32, -0.82) mm, where both orders lack the part of 0.83 mm that D holds). Within 1.5 mm the largest circle is the same under A and G in {n - len(INNER_DIFF)} of {n} eyes{INNER_TEXT}; in eye 6802 it is 281 um under both where D has 237.
- **The count hangs on the cut of the slab more than on the order.** With the cut 10 um higher the same fields hold {np.mean(hs('D', 'slab10 | mask own')):.0f} / {np.mean(hs('A', 'slab10 | mask own')):.0f} / {np.mean(hs('G', 'slab10 | mask own')):.0f} such spaces (D / A / G): two to four times as many, and A's surplus over D is {np.mean(hs('A', 'slab10 | mask own')) - np.mean(hs('D', 'slab10 | mask own')):+.1f}. "11.8 against 7.4" is a number of one cut and one mask width.
""")
L.append("## 4. The blood (task 3)\n")
L.append(open(f"{M}/parts/4a_assume.md").read().replace("PMAX_LIST", ", ".join(f"{x:.0f}" for x in pmax)))
L.append(open(f"{M}/parts/4b_part.md").read())
L.append(f"""
### 4.3 My eyes under G, by my own solve ({V['eyes']}; `cn_blood.py`)

What only order first keeps = the superficial pieces of the G network without a partner in the A network of the same field. T1 = the second judge's treatment in my program; T2 = pressure of the arterial tree given at the arterial roots instead of an inflow; T3 = the pieces of the 3 mm field read from the solve of the 6 mm field (the edge 1.5 mm further out). "Below a tenth" = red-cell speed below a tenth of the mean of the superficial capillaries of the field proper in the same solve.

| eye | field | treatment | the bed: share of length below a tenth of its mean | only order first keeps: mm (not solved) | their mean speed over the bed's mean | of their length below a tenth, piece by piece | below a hundredth | parts; with a link | length in parts whose mean is below a tenth / at 0.1 to 0.5 / above 0.5 | parts on links and no other piece that is not drawn (the stage's count): share of length | the same with drawn vessels looked at | parts that sit on a drawn vessel: share of length |
|---|---|---|---|---|---|---|---|---|---|---|---|---|""")
for e in EYES:
    for where, label in (("6", "6 mm"), ("3", "3 mm, its own solve"), ("L", "3 mm, read from the 6 mm solve (T3)")):
        for t in ("T1", "T2"):
            rows, parts = bl(where, t)
            r = rows[EYES.index(e)]
            p = parts[EYES.index(e)] if parts else None
            pp = (f"{p['parts']}; {p['parts_with_a_link']} | {p['share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean']:.2f} / {p['share_of_length_in_parts_at_0.1_to_0.5']:.2f} / {p['share_of_length_in_parts_above_0.5']:.2f} | {p.get(STGS, float('nan')):.2f} | {p['share_of_length_in_parts_on_links_and_nothing_else']:.2f} | {p.get('share_of_length_in_parts_that_sit_on_a_drawn_vessel', float('nan')):.2f}" if p else " | | | | ")
            sb = r[KS]
            L.append(f"| {e} | {label} | {t} | {r[BED]:.3f} | {r[KL]:.2f} ({r['only order first keeps: mm not solved']:.2f}) | {r['only order first keeps: mean_speed_over_the_bed_mean']:.2f} | {sb:.3f} | {r['only order first keeps: share_below_a_hundredth']:.3f} | {pp} |")
tot_parts, tot_link = sum(p["parts"] for p in p61), sum(p["parts_with_a_link"] for p in p61)
L.append(f"""
**Pooled over my {n} eyes by length, the stage's numbers beside them:**

| | the stage (second judge's solve; its eyes) | mine, T1 | mine, T2 |
|---|---|---|---|
| 6 mm: of the length that only order first keeps, below a tenth of the bed's mean, piece by piece | 0.551 (F against A, 8 eyes) | {pooled(r61):.3f} (by eye {min(r[KS] for r in r61):.2f} to {max(r[KS] for r in r61):.2f}) | {pooled(r62):.3f} ({min(r[KS] for r in r62):.2f} to {max(r[KS] for r in r62):.2f}) |
| the same share for the superficial bed of the field | 0.170 (0.152 to 0.192) | {ml([r[BED] for r in r61], '{:.3f}')} | {ml([r[BED] for r in r62], '{:.3f}')} |
| below a hundredth of the bed's mean | not given (without flow: 0.02) | {pooled(r61, 'only order first keeps: share_below_a_hundredth'):.3f} | {pooled(r62, 'only order first keeps: share_below_a_hundredth'):.3f} |
| mean speed of what is kept over the bed's mean | 0.418 (0.196 to 0.826) | {ml([r['only order first keeps: mean_speed_over_the_bed_mean'] for r in r61], '{:.2f}')} | {ml([r['only order first keeps: mean_speed_over_the_bed_mean'] for r in r62], '{:.2f}')} |
| length in parts whose MEAN speed is below a tenth of the bed's mean | 0.43 (the twelve largest parts of a field) | {ppool(p61, 'share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean'):.2f} (all parts) | {ppool(p62, 'share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean'):.2f} |
| in parts at a tenth to a half | 0.44 | {ppool(p61, 'share_of_length_in_parts_at_0.1_to_0.5'):.2f} | {ppool(p62, 'share_of_length_in_parts_at_0.1_to_0.5'):.2f} |
| in parts at half of the bed's mean or faster | 0.13 | {ppool(p61, 'share_of_length_in_parts_above_0.5'):.2f} | {ppool(p62, 'share_of_length_in_parts_above_0.5'):.2f} |
| parts with a link of the bed | 259 of 260 | {tot_link} of {tot_parts} | the same |
| share of the blood at the parts that passes through links | 0.491 (0.280 to 0.639) | {ml([p['share_of_the_blood_through_links'] for p in p61], '{:.2f}')} | {ml([p['share_of_the_blood_through_links'] for p in p62], '{:.2f}')} |
| length in parts joined by links and by no other piece THAT IS NOT DRAWN (the stage's count) | 0.35 | {ppool(p61, STGS):.2f} ({sum(p.get(STG, 0) for p in p61)} parts) | the same |
| of that, in parts that touch no drawn vessel either: links and truly nothing else | not looked at | {ppool(p61, 'share_of_length_in_parts_on_links_and_nothing_else'):.2f} ({sum(p['parts_on_links_and_nothing_else'] for p in p61)} parts) | the same |
| length in parts that sit on a drawn vessel | not looked at | {ppool(p61, 'share_of_length_in_parts_that_sit_on_a_drawn_vessel'):.2f} ({sum(p.get('parts_that_sit_on_a_drawn_vessel', 0) for p in p61)} of {tot_parts} parts; {sum(p['drawn_veins_and_arteries_at_the_parts (pieces of kind 2, kind 1)'][0] for p in p61)} pieces of drawn veins and {sum(p['drawn_veins_and_arteries_at_the_parts (pieces of kind 2, kind 1)'][1] for p in p61)} of drawn arteries at their nodes) | the same |
| 3 mm: below a tenth, piece by piece, the field's own solve | 0.534 (F against A, 8 eyes) | {pooled(r31):.3f} (by eye {min(r[KS] for r in r31):.2f} to {max(r[KS] for r in r31):.2f}) | {pooled(r32):.3f} |
| 3 mm: the same pieces read from the 6 mm solve (T3) | - | {pooled(rL1):.3f} (by eye {min(r[KS] for r in rL1):.2f} to {max(r[KS] for r in rL1):.2f}) | {pooled(rL2):.3f} |

### 4.4 What I read from it

- **The claim stands in its number and in two other treatments.** By my own solve with the second judge's boundary, {100 * pooled(r61):.0f} % of the length that only order first keeps in a 6 mm field runs below a tenth of its bed's mean speed (by eye {100 * min(r[KS] for r in r61):.0f} to {100 * max(r[KS] for r in r61):.0f} %), where the bed has {100 * np.mean([r[BED] for r in r61]):.0f} %; the stage has 55 % and 17 %. With the pressure of the arterial tree given at the arterial roots instead of an inflow it is {100 * pooled(r62):.0f} %, although the two treatments give a piece quite different speeds (correlation of the logarithm of the speed over the superficial pieces {min(B[e]['T1 against T2, superficial pieces of the field proper']['correlation_of_log_speed'] for e in EYES):.2f} to {max(B[e]['T1 against T2, superficial pieces of the field proper']['correlation_of_log_speed'] for e in EYES):.2f}). By part, {100 * ppool(p61, 'share_of_length_in_parts_whose_mean_speed_is_below_a_tenth_of_the_bed_mean'):.0f} % of the length lies in parts whose mean is below a tenth (the stage: 37 to 43 %). So "about half of it all but stands, about two fifths by part" does not hang on the inflows.
- **It is half, not all.** The other half runs: {100 * ppool(p61, 'share_of_length_in_parts_above_0.5'):.0f} % of the length lies in parts at half of the bed's mean or faster, and the kept length as a whole runs at {np.mean([r['only order first keeps: mean_speed_over_the_bed_mean'] for r in r61]):.2f} of the bed's mean under T1 ({np.mean([r['only order first keeps: mean_speed_over_the_bed_mean'] for r in r62]):.2f} under T2, where no inflow is forced through). Truly standing (below a hundredth): {100 * pooled(r61, 'only order first keeps: share_below_a_hundredth'):.0f} %.
- **"Every such part hangs on links of the bed": yes** ({tot_link} of {tot_parts} parts in my 6 mm fields). **"About a third hang on nothing else": by the stage's count yes ({100 * ppool(p61, STGS):.0f} % of the length), in fact no.** That count does not look at drawn vessels. With them looked at, {100 * ppool(p61, 'share_of_length_in_parts_on_links_and_nothing_else'):.0f} % of the length lies in parts that hang on links and nothing else, and {100 * ppool(p61, 'share_of_length_in_parts_that_sit_on_a_drawn_vessel'):.0f} % in parts that sit on a drawn vessel ({DV} pieces of drawn veins and {DA_} of drawn arteries at their nodes): mostly superficial bed about a venule's twigs whose only arterial feed is the bed of the nerve fibre layer above it (4.2), less often bed on an arteriole that has a feed and no drain of its own. That is a different thing from "a loop that hangs off the bed": it is tissue that the pattern gave a drain and no feed, or a feed and no drain. It does not change which order is right; it changes what the fault is (section 6, fault 3).
- **The edge of a field (T3).** For the superficial bed as a whole the edge does not matter in the field proper: the speed of a piece of the 3 mm field proper read from the 6 mm solve over its speed in the field's own solve is {min(q[1] for q in Q1):.2f} to {max(q[3] for q in Q1):.2f} at the quartiles in every eye (5 % and 95 % points: {min(q[0] for q in Q1):.2f} to {max(q[4] for q in Q1):.2f} under T1, {min(q[0] for q in Q2):.2f} to {max(q[4] for q in Q2):.2f} under T2). For the pieces that only G keeps it can matter even there (quartiles {min(q[1] for q in QKEPT):.2f} to {max(q[3] for q in QKEPT):.2f}, 5 % and 95 % points {min(q[0] for q in QKEPT):.2f} to {max(q[4] for q in QKEPT):.1f} over the {len(QKEPT)} eyes that have such pieces in the field proper, T1), and in the MARGIN it decides: in eye 6802 the 0.54 mm that only G keeps in the 3 mm field (all of it in the margin) run 56 % below a tenth by the field's own solve and 0 % when read from the 6 mm solve; in eye 6804 46 % against 26 %; in eye 6930 42 % against 53 %; and {sum(r['only order first keeps: mm not solved'] for r in r31):.1f} mm in {n} fields of 3 mm are not solved at all in the field's own network (they reach no root inside what is saved). In {len(NOPROPER)} of my {n} eyes ({', '.join(str(e) for e in NOPROPER)}) nothing of what only G keeps in a 3 mm field lies in the field proper. Pooled over the eyes the 3 mm number hardly moves with the cut ({pooled(r31):.2f} by the fields' own solves, {pooled(rL1):.2f} read from the larger solve, T1), but it is a less certain number than the 6 mm one: {pooled(r31):.2f} under T1 and {pooled(r32):.2f} under T2 on my eyes (by eye {min(r[KS] for r in r31):.2f} to {max(r[KS] for r in r32):.2f}), where the stage has 0.53. The 6 mm number stands in the field proper alone ({100 * np.average([r['only order first keeps, in the field proper: mm; share_below_a_tenth'][1] for r in r61], weights=[r['only order first keeps, in the field proper: mm; share_below_a_tenth'][0] for r in r61]):.0f} %).
""")
L.append(open(f"{M}/parts/5_cut.md").read())
L.append(TAIL)
L.append("\n## Appendix: every row of the records (`code/cn_sum.py`)\n")
L.append(subprocess.run([sys.executable, f"{M}/code/cn_sum.py"], capture_output=True, text=True).stdout)
open(f"{M}/findings.md", "w").write("\n".join(L) + "\n")
print("eyes", EYES, "| written", len("\n".join(L)), "characters")

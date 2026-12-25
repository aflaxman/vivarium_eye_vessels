import sys; sys.path.insert(0,"src")
from vivarium_eye_vessels.retina import bed_params
P=bed_params.PARAMS
F="tests/test_retina_bed_params.py"; t=open(F).read()
def ch(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:110]); t=t.replace(a,b)
# the numbers of item 430, written out here
ch("    line_tip_aside 2.0\n","    line_tip_aside 2.0\n    line_gap 0.0\n    line_gap_bow 0.004\n    line_gap_lumen 0.52\n    line_gap_lumen_sd 0.25\n")
ch("    middle_line_amount 1.7\n","    middle_line_amount 0.95\n")
ch("    middle_line_dive_every 0.0\n    middle_level_um 7.0\n    middle_level_lengths 0.15 0.45\n","    middle_line_dive_every 0.0\n    middle_line_gap 0.0\n    middle_line_run_on 0.0\n    middle_line_lumen 0.585\n    middle_level_um 7.0\n    middle_level_lengths 0.15 0.45\n    middle_patch_sd 0.85\n    middle_patch_lengths 0.4 1.6\n    middle_patch_lumens 0.22 1.5\n")
ch("    deep_line_left_out_most 0.0\n","    deep_line_left_out_most 0.0\n    deep_line_gap 0.7\n")
ch("    deep_line_edge_lumen_mm 0.16\n","    deep_line_edge_lumen_mm 0.085\n")
ch("    crown_arms 10 14\n    crown_fans 0.446\n","    crown_arms 6 9\n    crown_fans 0.9\n")
ch("    crown_unequal 0.1\n","    crown_unequal 0.5\n")
ch("    crown_bend_deg 18.0\n","    crown_bend_deg 45.0\n")
ch("    crown_fork_again 0.568\n    crown_lumen 0.92\n","    crown_fork_again 0.568\n    crown_widest 1.75\n    crown_lumen 0.92\n")
ch("    crown_venule 2.08\n","    crown_venule 2.08\n    pathway_lumen 0.6\n")
# order of line_run_on and deep_line_run_on as the module has it
names=list(P)
for new,after in (("line_run_on",names[names.index("line_run_on")-1]),("deep_line_run_on",names[names.index("deep_line_run_on")-1])):
    print(new,"after",after)
def line(n): v=P[n]; return f"    {n} "+" ".join(str(x) for x in (v if isinstance(v,tuple) else (v,)))+"\n"
a=names[names.index("line_run_on")-1]; ch(line(a),line(a)+"    line_run_on 0.0\n    line_run_on_lumen 0.8\n")
a=names[names.index("deep_line_run_on")-1]; ch(line(a),line(a)+"    deep_line_run_on 0.6\n")
ch("    middle_level_um middle_level_lengths middle_edge_farther deep_edge_farther deep_edge_wide\n    deep_edge_rough deep_edge_lengths deep_patch_sd deep_patch_lengths\n","    middle_level_um middle_level_lengths middle_patch_sd middle_patch_lengths\n    middle_patch_lumens middle_edge_farther deep_edge_farther deep_edge_wide deep_edge_rough\n    deep_edge_lengths deep_patch_sd deep_patch_lengths\n")
ch("    intermediate and the deep bed in lines differ from it, and those of the crowns. The\n    three rules know no parameters,","    intermediate and the deep bed in lines differ from it, those of the crowns, and the\n    share of their lumens that the vessels between the beds have. The three rules know no\n    parameters,")
ch('''    assert [name for name in names if name.startswith((*prefixes, "crown_"))] == part
''','''    prefixes += ("crown_", "pathway_lumen")
    assert [name for name in names if name.startswith(prefixes)] == part
''')
ch('''    apart |= {"crown_venule"}
''','''    apart |= {"crown_venule", "pathway_lumen"}
''')
ch('(lines.Rule(), "line_", 64)','(lines.Rule(), "line_", 70)'); ch('(crowns.Rule(), "crown_", 22)','(crowns.Rule(), "crown_", 23)')
ch("    assert len(part) == 1 + 22 + 6 + 79 + 64 + len(of_the_deeper_beds) + 22 + 1\n","    assert len(part) == 1 + 22 + 6 + 79 + 70 + len(of_the_deeper_beds) + 23 + 2\n")
ch("# edge and the lumens of the deep bed do; and the lumen of a venule that goes up from a crown.\n","# edge and the lumens of the deep bed do; and the lumen of a venule that goes up from a crown\n# and the share of their lumens that the vessels between the beds have.\n")
open(F,"w").write(t)
F="tests/test_retina_tissue.py"; t=open(F).read()
ch("    line_gap_way=52060,\n","    line_gap_way=52060,\n    line_on=52061,\n"); ch('    "line_gap_way",\n','    "line_gap_way",\n    "line_on",\n')
ch("*GIVEN_UP, 52061)","*GIVEN_UP, 52062)"); ch("The 20 uses of a\n    field with side trees","The 21 uses of a\n    field with side trees"); ch("len(set(numbers)) == 57","len(set(numbers)) == 58"); ch("range(52040, 52061)","range(52040, 52062)")
open(F,"w").write(t)

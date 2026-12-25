def ch(F,pairs):
    t=open(F,encoding="utf-8").read()
    for a,b in pairs:
        assert t.count(a)==1,(F,t.count(a),a[:120]); t=t.replace(a,b)
    open(F,"w",encoding="utf-8").write(t)
ch("README.rst",[("``retinal_vasculature.capillaries`` (405 parameters","``retinal_vasculature.capillaries`` (421 parameters"),("``bed_params`` (the 405 parameters","``bed_params`` (the 421 parameters")])
ch("docs/model.md",[("(405 parameters of the beds, section 12.5, 238 of them of","(421 parameters of the beds, section 12.5, 254 of them of"),("A specification can thus set 648 parameters","A specification can thus set 664 parameters"),("| the 405 parameters of the beds (12.5) |","| the 421 parameters of the beds (12.5) |"),("(`tests/reference/params.json`, 405, and","(`tests/reference/params.json`, 421, and")])
ch("tests/test_vasculature_component.py",[('len(defaults["capillaries"]) == 405','len(defaults["capillaries"]) == 421')])
ch("CHANGELOG.rst",[('''   - **Parameters.** The beds have 405 (520 numbers), 107 of them
     ``side_tree_*``, 64 ``line_*``, 44 of the two deeper beds in lines
     (``middle_*``, ``deep_line_*``, ``deep_edge_*``, ``deep_patch_*``)
     and 23 ``crown_*``, the layers 78, and a model specification can set
     648. ``tissue.STREAMS`` has 54 uses, seventeen of them of side trees,
     crowns, lines and the vessels drawn with them (52040 to 52057); 52020
     to 52024 and 52041 are not given out again.''','''   - **Parameters.** The beds have 421 (538 numbers), 107 of them
     ``side_tree_*``, 70 ``line_*``, 52 of the two deeper beds in lines
     (``middle_*``, ``deep_line_*``, ``deep_edge_*``, ``deep_patch_*``),
     24 ``crown_*`` and ``pathway_lumen``, the layers 78, and a model
     specification can set 664. ``tissue.STREAMS`` has 58 uses, twenty-one
     of them of side trees, crowns, lines and the vessels drawn with them
     (52040 to 52061); 52020 to 52024 and 52041 are not given out again.''')])

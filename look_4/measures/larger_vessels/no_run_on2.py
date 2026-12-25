exec(open("/dev/shm/look2/no_run_on.py").read().split('cut(S+"lines.py"')[0])
T="tests/test_retina_capillaries_side_trees.py"
edit(T,[
('''    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
    **dict(deep_line_run_on=0.25),
}
''','''    **dict(side_tree_pull_um=14.0, side_tree_pull_mm=0.1, line_lumen_along=0.1),
}
'''),
('''def test_with_the_numbers_that_switch_them_off_seven_rules_are_asked_nothing(
''','''def test_with_the_numbers_that_switch_them_off_six_rules_are_asked_nothing(
'''),
('''    """Seven rules have a number with which they are off: the eddies that turn the drawn
''','''    """Six rules have a number with which they are off: the eddies that turn the drawn
'''),
('''    have in common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper
    beds), the arms of the crowns that go on in the lines (``deep_line_run_on``) and the fine
    capillaries across gaps (``deep_line_gap``). With all of them so the little field is built
''','''    have in common (``line_lumen_along`` 0 and ``line_lumen_tie`` 1, and those of the deeper
    beds) and the fine capillaries across gaps (``deep_line_gap``). With all of them so the
    little field is built
'''),
('''        "side_tree_pull_um": 0.0,
        **dict.fromkeys(("deep_line_run_on", "deep_line_gap"), 0.0),
    }
''','''        **dict.fromkeys(("side_tree_pull_um", "deep_line_gap"), 0.0),
    }
'''),
('''            ("run_on", -0.01, "0 or more; got -0.01"),
            ("run_on", 1.01, "at most 1 mm; got 1.01"),
''',''),
('''        (
            {"line_run_on": 0.4},
            0.56,
            "a branch that lies up to 0.56 mm from it (1.4 times 'l",
        ),
        (
            {"deep_line_run_on": 0.35},
            0.63,
            "(1.4 times 'deep_line_run_on', 0.35 mm, and 'crown_longest', 0.14 mm)",
        ),
''',''),
('''    little_ones = {"crown_longest": 0.25, "deep_line_run_on": 0.35}
''','''    little_ones = {"crown_longest": 0.25}
'''),
])
edit("tests/test_retina_tissue.py",[
('''    line_gap_way=52060,
    line_on=52061,
)
''','''    line_gap_way=52060,
)
'''),
('''    "line_gap_way",
    "line_on",
)
''','''    "line_gap_way",
)
'''),
])
edit("tests/test_retina_bed_params.py",[
('''    line_run_on 0.0
    line_run_on_lumen 0.8
''',''),
('''    middle_line_run_on 0.0
''',''),
('''    deep_line_run_on 0.6
''',''),
])
import json,re
p=WT/"tests/reference/params.json"; s=p.read_text(); 
for l in (' "line_run_on": 0.0,\n',' "line_run_on_lumen": 0.8,\n',' "middle_line_run_on": 0.0,\n',' "deep_line_run_on": 0.6,\n'):
    assert s.count(l)==1,l; s=s.replace(l,"")
json.loads(s); p.write_text(s); print("params.json")
edit(T,[('''    lumens, in whichever bed, or below 1.4 times the way on which a line goes on as the branch
    of a vein, in the deep bed with the length of a crown more. It is refused by its own name,
    with the number that asks for more, and one that is just as wide is taken."""
''','''    lumens, in whichever bed. It is refused by its own name, with the number that asks for
    more, and one that is just as wide is taken."""
''')])

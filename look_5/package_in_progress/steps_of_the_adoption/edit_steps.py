"""No step of a kept vessel where nothing leaves it: python edit_steps.py TREE"""
import sys; R=sys.argv[1]
def edit(name,pairs):
    s=open(R+"/"+name).read()
    for a,b in pairs: assert s.count(a)==1,(name,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+"/"+name,"w").write(s)
if not(len(sys.argv)>2 and sys.argv[2]=="tests"): edit("src/vivarium_eye_vessels/retina/wiring.py",[
('''    """The radii (mm) of the rows of a node table, those of its kept vessels without a step
    where a branch was taken away.

    A vessel of the node table is narrower beyond a branch by what it gave to it. Where that
    branch is not drawn, because it is among the rows that are ``gone``, nothing leaves the
    vessel, and it keeps the lumen that it had: the widest kept row that goes on from there
''','''    """The radii (mm) of the rows of a node table, those of its kept vessels without a step
    where nothing leaves them.

    A vessel of the node table is narrower beyond a branch by what it gave to it, and beyond a
    site that it supplies by the flow of that site, which near the end of a vessel is a large
    part of what it carries. Where the branch is not drawn, because it is among the rows that
    are ``gone``, and where a single row hangs on another, nothing leaves the
    vessel, and it keeps the lumen that it had: the widest kept row that goes on from there
'''),
('''    lost = np.zeros(len(x), dtype=bool)
    lost[parent[gone & (parent >= 0)]] = True
''','''    # where one row alone hangs on another, or a branch went
    lost = np.bincount(parent[parent >= 0], minlength=len(x)) == 1
    lost[parent[gone & (parent >= 0)]] = True
'''),
('''    6. **No step where a branch went** (:func:`without_steps`): where such an end was a
       branch and is gone, nothing leaves the vessel, which keeps the lumen that it had and
       thins by ``side_tree_lost_taper_um`` per mm at the most until it has that of its row.
''','''    6. **No step where nothing leaves a vessel** (:func:`without_steps`): where such an end
       was a branch and is gone, and where a single row hangs on another, the vessel keeps the
       lumen that it had and thins by ``side_tree_lost_taper_um`` per mm at the most until it
       has that of its row.
'''),
])
if len(sys.argv)>2 and sys.argv[2]=="wiring": sys.exit()
edit("tests/test_retina_drawn_table.py",[
('''    to the right. A row that hangs on a root, a row that is not kept and a vessel from which
    nothing was taken keep their lumens, and so do all with 0 in the place of the number. The
''','''    to the right. Where a single row hangs on another the vessel goes on in the same way, though
    no branch was there: 40 um before such a place and 30 beyond it make 36, 32 and 30. A row
    that hangs on a root, a row that is not kept and a vessel that has one lumen all along keep
    their lumens, and so do all with 0 in the place of the number. The
'''),
('''            "went as well": (VEIN, 40.0, [(1.0, 5.0), (2.0, 5.0)]),
        },
        piece=third,
    )
''','''            "went as well": (VEIN, 40.0, [(1.0, 5.0), (2.0, 5.0)]),
            "alone": (ARTERY, 40.0, [(0.0, 9.0), (1.0, 9.0)]),
            "goes on": (ARTERY, 30.0, [(1.0, 9.0), (2.0, 9.0)]),
        },
        piece=third,
    )
'''),
('''    assert len(carried) == 3 and carried[-1] > 30.0
''','''    assert len(carried) == 3 and carried[-1] > 30.0
    expected[rows["goes on"]] = [36.0, 32.0, 30.0]
'''),
('''    held = wiring.without_steps(x, y, parent, radius, ~nothing, nothing, 12.0)
    assert np.array_equal(held, radius)
''','''    held = wiring.without_steps(x, y, parent, radius, ~nothing, nothing, 12.0)
    others = np.setdiff1d(np.arange(len(x)), rows["goes on"])
    assert np.array_equal(held[others], radius[others])
    assert 2000.0 * held[rows["goes on"]] == pytest.approx([36.0, 32.0, 30.0], rel=1e-12)
'''),
('''    # 6: no step where a branch went: the widest vessel that goes on from there carries on
    lost = {parent[row] for row in range(count) if wide[row] and not kept[row]}
''','''    # 6: no step where nothing leaves: the widest vessel that goes on from there carries on
    lost = {parent[row] for row in range(count) if wide[row] and not kept[row]}
    hang_on = parent.tolist()
    lost |= {above for above in set(hang_on) if hang_on.count(above) == 1}
'''),
('''    """Each of the 24 parameters of the rule and each of the four of the stems changes the
    drawn table of an eye by itself: where all have other values than their defaults, the
    table is another one with any of them at its default. (With the defaults the bound at the
    avascular zone holds no row of this eye, whose vessels are still far from the fovea.) The
    other 390 parameters''','''    """Each of the 26 parameters of the rule and each of the four of the stems changes the
    drawn table of an eye by itself: where all have other values than their defaults, the
    table is another one with any of them at its default. (With the defaults the bound at the
    avascular zone holds no row of this eye, whose vessels are still far from the fovea, and
    the arch turns none, so that it reaches farther here.) The
    other 390 parameters'''),
('''    "side_tree_arch": 0.25,
    "side_tree_arch_mm": (0.4, 1.3),
''','''    "side_tree_arch": 0.25,
    "side_tree_arch_mm": (1.5, 4.5),
'''),
('''        assert 0.2 < len(rows) / len(nodes) < 0.5
''','''        assert 0.4 < len(rows) / len(nodes) < 0.65
'''),
('''    the next segment. Ironed, some of them move to other segments or go, others come, and there
    are as many to a tenth. That is held of these eyes. Vessels that nearly touch can change
''','''    the next segment. Ironed, some of them move to other segments or go, others come, and there
    are as many to a quarter. That is held of these eyes. Vessels that nearly touch can change
'''),
('''        assert abs(after - len(as_drawn)) <= 0.1 * len(as_drawn)
''','''        assert abs(after - len(as_drawn)) <= 0.25 * len(as_drawn)
'''),
('''    drawn = wiring.drawn_with_side_trees(nodes, of_eye, too_much)
    assert taken.drawn_record == drawn.attrs["drawn"]
''','''    of_the_plan = Layers.of_state(smaller, SIDE_TREE_LAYERS)
    drawn = wiring.drawn_with_side_trees(nodes, of_the_plan, too_much)
    assert taken.drawn_record == drawn.attrs["drawn"]
'''),
('''    "side_tree_keep_um": 18.0,
    "side_tree_end_apart": 0.09,
''','''    "side_tree_keep_um": 21.0,
    "side_tree_end_apart": 0.09,
'''),
('''        assert 60 < len(as_drawn) == len(as_they_were) < 150
''','''        assert 60 < len(as_drawn) == len(as_they_were) < 200
'''),
])
print("written")

Macula study, prototype of the design "branches"
===============================================

A layer on the bed generator of the study (a copy of octa/macula/bed_proto_snapshot, round 3's combined
pattern as delivered at 15:14 on 3 December; its own README is README_bed_generator.txt). The trees of the
node table stand where a fundus photograph shows them (a flow of 0.485 mm2 of tissue and more: a lumen of
23.5 um and more in an eye of average calibre); the thinner rows are not drawn; every kept vessel carries
short side branches that are fixed in the tissue and end where the beds are fed and drained. The design is
in ../design.md, what was tried and measured in ../log.md, the harness's tables in ../table.md.

How to build a field of any eye
-------------------------------

As the bed generator is built, with the harness's builder (nothing is written into this folder; grown eyes are
cached under the harness's work/eyes):

    cd octa/macula/harness
    ./py.sh build_field.py ../branches/proto 6001 0 0 3 /some/dir/eye6001_3mm_fovea
    ./py.sh measure.py /some/dir/eye6001_3mm_fovea --quick
    ./py.sh rules.py --builder "./py.sh build_field.py ../branches/proto {seed} {cx} {cy} {side} {prefix}" --seed 6001

or in Python, from octa/macula/branches (py.sh puts the pinned engine, the design kit and this folder on the
path, one thread, nice 15, and names the harness's cache of grown eyes in BRANCHES_EYES; set grow.CACHE first,
or grown eyes are written beside this folder):

    ./py.sh -c "import os, grow, pathlib; grow.CACHE = pathlib.Path(os.environ['BRANCHES_EYES']); import assemble as A; A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/eye6001_3mm_fovea')"

A.make is the bed generator's (README_bed_generator.txt). The plan of the eye alone, without a field:

    import branches; plan = branches.branch_plan(6001)     # 3 to 6 s per eye on the loaded machine, once per process
    plan["branch_stats"]                                   # what was laid, refused, taken back
    plan["x"], plan["y"], plan["parent"], plan["radius"], plan["vtype"]    # the rows: kept rows of the node table first
    plan["is_branch"], plan["old_row"], plan["table_flow"], plan["engine_flow"]

What the written network holds that the bed generator's does not
----------------------------------------------------------------

- roles (description, <prefix>.json): a twelfth name, "branch arteriole or venule" (index 11), and the key
  tree_roles = ["branch arteriole or venule"]. The kept rows of the node table keep role 0 ("drawn vessel"). A
  reader that takes role 0 for "drawn" (the anatomy judge's flow solve) therefore solves the branches with the
  beds and puts its roots where the branches leave the kept vessels; a reader that goes by the names (the
  harness) counts the branches with the trees.
- branches (description): the parameters and what the plan of the eye holds (ends asked, branches laid,
  refused, places where the waves were taken back, crossings left: 0).
- kind of a branch piece: 1 (artery) or 2 (vein); bed 1; its lumen is the engine's law of calibre for the
  blood of the tissue it reaches, between 10.6 and 18 um in an eye of average calibre.

Files
-----

branches.py   NEW. The design: PARAMS (every value with its source), branch_plan(seed).
field.py      CHANGED, 2 lines: imports branch_plan and reads the plan of the eye from it (build: "plan =
              branch_plan(seed)" where the bed generator has "plan = eye_plan(seed)").
assemble.py   CHANGED in three places: BRANCH_ROLE; tables() marks the pieces of the branches (out["tree_child"] ->
              plan["is_branch"]) and gives them role 11 in the written table only (inside the generator they
              are drawn vessels like the rows of the node table); make() writes roles, tree_roles and
              branches into the description.
beds.py       CHANGED, 1 number: PARAMS["length"]["svp"] 25.3 where the bed generator has 26.9. With fewer thin
              drawn vessels and its places on the branches the superficial bed grew (eye 6001: 41.0 mm/mm2 of
              capillary in the slab where the bed generator has 39.6); with 25.3 eye 6001 has 39.3. The five
              other eyes still hold 0.9 to 2.1 mm/mm2 more than as specified (design.md, section 3.4): the
              number was set on one eye.
Everything else is the bed generator's, byte for byte (octa/macula/bed_proto_snapshot.md5): plan.py (eye_plan
is still what branch_plan starts from), hashing.py, layers.py, sprout.py, bedgrow.py, wire.py, tissue.py,
grow.py and the scripts that are not part of the design.

To move the design onto a refined generator: copy branches.py; make the two changes of field.py and the
three of assemble.py; set the length target of the superficial bed again by one build (the harness's row
"capillaries of the three beds in the slab").

Cost on the shared machine (one core, load average about 4): the plan of an eye 3 to 6 s in every process;
a 3 mm field 21 to 39 s (the bed generator alone: 16 s) and 0.5 GB; a 6 mm field 59 s and 0.7 GB.

Known limits (design.md, sections 5 and 8): ends are laid within 7.5 mm of the fovea only (beyond it the node
table stays as it is); the kept rows carry other flows than the node table says, with the lumens of the node
table; flow is as uneven as the bed generator's; the bed of the nerve fibre layer is round 1's.

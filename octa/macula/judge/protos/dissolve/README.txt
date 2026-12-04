Macula study, design "dissolve": prototype
==========================================

What this is. A copy of the bed generator of the study (octa/macula/bed_proto_snapshot, the round 3 pattern
"combined" as delivered at 15:14 on 3 December; its own README is README_bed_generator.txt) with one layer on
top: the thin vessels of the node table are not drawn as long pipes. Below a cut by flow a vessel becomes a
short stem that hands its blood to the beds and tapers with the blood it still carries; what the node table
has beyond the stem is supplied by the beds. The node table of the eye is read and never changed. The design
is in ../design.md, the measurements in ../table.md, the log in ../log.md.

How to build a field of any eye
-------------------------------

    ../py.sh build.py SEED CX CY SIDE PREFIX            # e.g. ../py.sh build.py 6001 0 0 3 /some/dir/eye6001_3mm
    ../py.sh build.py SEED CX CY SIDE PREFIX --set cut_um=23.5 --set give_per_mm=0.6     # an experiment
    ../py.sh build.py SEED CX CY SIDE PREFIX --set cut_um=1 --set cut_inner_um=1 --plain-beds   # the bed generator as it was

or, in Python (py.sh puts the pinned engine, the interchange kit and this folder on the path, one thread,
low priority):

    import assemble as A
    A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix="/some/dir/eye6001_3mm")

It writes PREFIX_nodes.parquet, PREFIX_segments.parquet, PREFIX.json, PREFIX_layers.npz (the exchange format of
round 2; interchange.py of the kit reads them) and, with build.py, PREFIX.build.json (seconds, memory, the
parameters). An eye is grown with the pinned engine on first use (6 to 10 s) and kept in ../eyes/eye<seed>.pkl
(grow.CACHE). A 3 mm field takes 16 to 26 s on the shared machine and 0.37 to 0.45 GB in a process of its own; a 6 mm field 56 s and 0.64 GB.

As a builder for the harness's rule test:

    cd octa/macula/harness
    ./py.sh rules.py --builder "DISSOLVE/py.sh DISSOLVE/proto/build.py {seed} {cx} {cy} {side} {prefix}" --seed 6001

What a network of this design carries beyond the generator's
-------------------------------------------------------------

- Role index 11, "dissolving stem" (the last name of meta["roles"]; also listed in meta["tree_roles"], which the
  harness reads): the pieces of a stem. kind is 1 (arterial) or 2 (venous). Role 0, "drawn vessel", is now only
  what the node table has at or above the cut: course and lumen unchanged.
- meta["dissolve"]: the parameters of the design, the number of stems of the eye, and the design's changes to
  the parameters of the beds.
- Labels (design.md, section 4): an arteriole or venule of the labels is a piece of role 0 or 11 whose lumen
  in an eye of average calibre is 15 um or more (radius x 2000 / caliber, a vein's also / vein_to_artery); the
  thinner part of a stem is a pathway vessel; everything else is a capillary or a vessel of the beds.
- A flow solve that treats role 0 as given and solves the rest (the judge's flow_solve.py) solves the stems:
  the beds are fed and drained where stems leave kept vessels.

Files
-----

dissolve.py    NEW. The design: PARAMS (cut, handing over, tip), apply(node table, traits) -> the drawn table
               of the eye; BED_PARAMS, the design's changes to the parameters of the beds, and bed_params().
               Two options are in the code and off (wave_um, floor_lumens): tried, not taken (../design.md, 3.3
               and 3.4); with both off the code builds ../networks again bit for bit.
build.py       NEW. The command above.
plan.py        CHANGED, 3 places: the drawn table takes the place of the node table (one call of
               dissolve.apply after the traits are read); the plan also returns the node table itself
               (node_table) and, per row of the drawn table, stem, origin, stem_base_um.
assemble.py    CHANGED, 5 places: the role of the pieces of a stem (make), a stem counts as a drawn vessel where
               loose ends of the beds are taken out (tables), the names in the description (roles, tree_roles,
               dissolve), the design's bed parameters are laid under the caller's (make).
grow.py        CHANGED, 1 line: the cache of grown eyes is ../eyes.
everything else is the bed generator's, byte for byte (../work/md5_start.txt has the checksums of the copy as
taken; `md5sum -c` on it shows the three changed files).

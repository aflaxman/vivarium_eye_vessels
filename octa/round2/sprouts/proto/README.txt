Round 2, design "sprouts": prototype
====================================

A copy of the round-1 prototype "units" in which the superficial, intermediate and deep bed and the
terminal ring are grown by sprouts. The layer model, the outline of the avascular zone, the drawn
vessels in depth, the units (places where the beds meet the trees), the bed of the nerve fibre layer
and the exchange format with the layer file are those of "units". The design is in ../design.md.

How to build a field
--------------------

From the folder above this one (py.sh puts the pinned engine, the interchange kit and this folder on
the path and limits the numeric libraries to one thread):

    ./py.sh -c "import assemble as A; A.make(6001, (0.0, 0.0), 3.0, 0.4, prefix='/some/dir/eye6001_3mm')"

    A.make(seed, centre, side, margin=0.4, prefix=None, params=None, flow=False, halo=None)

seed    the eye (a whole number; the eye is grown with the pinned engine on first use and cached in
        ../cache/eye<seed>.pkl by grow.py)
centre  (x, y) in mm, fovea at the origin, disc at positive x
side    side of the field in mm; what is saved is the field and a margin (0.4 mm) around it
params  changes to beds.PARAMS, e.g. {"grow": {"svp": {"life": (8, 20)}}}; an unknown name is refused
halo    tissue beyond the margin that is built and not saved (default beds.PARAMS["halo"], 1.0 mm)
flow    False: flow, speed and pressure are NaN (flow is not solved in this round; nothing of the
        geometry or of the lumens depends on it)

It writes <prefix>_nodes.parquet, <prefix>_segments.parquet, <prefix>.json and <prefix>_layers.npz, as
"units" does (interchange.py of the kit reads them), and returns the tables. The column `link` of the
segments numbers the vessels between junctions. A 3 mm field takes 9 to 13 seconds and 0.45 GB on one
core; a 6 mm field 25 to 28 seconds and under 0.9 GB.

    ./py.sh proto/make_networks.py OUT_DIR [--force]      the nine networks of ../networks and the
                                                          comparison of the 3 mm with the 6 mm field
    /opt/vev/bin/python -B proto/check_network.py PREFIX [...] [OUT.json]
                                                          blind ends, islands, junctions, lumens
    ./py.sh proto/same_tissue.py SMALL_PREFIX LARGE_PREFIX   every piece of the small field looked up
                                                             in the large one

Files of the design
-------------------

hashing.py    randomness as a hash of whole-number names (splitmix64); smooth fields from hashed waves
sprout.py     the growth of one bed (seeds, rounds of tips, fusion, branches, second wave, the rules at
              the inner edge) and the cleaning of the graph (crossings, regression, junctions, meshes)
bedgrow.py    one bed of a field: what growth is driven by, seeds, growth, regression, lumens, the ring
field.py      the field: barriers, axes, places on the trees, the three beds in turn, the ties
beds.py       parameters (PARAMS; every value with its source in a comment) and the graph of a field
assemble.py   courses in depth, tables, description
same_tissue.py, make_networks.py, check_network.py   as above
layers.py, plan.py, tissue.py, grow.py               unchanged from "units"

Not part of the design: compare.py, draw.py, eyes.py, fit_layers.py, look.py, measure.py, overlap.py,
rose_sheet.py, rose_tiles.py, sheets.py, write_measured.py are scripts of "units" that came with the
copy and are not used (a removal was refused by the shell's safety check; they can be deleted).

The scripts that measured and drew (../work) are not needed to build a field. ../work/renderlib.py
holds the crude loss of capillaries that was applied for comparison pictures; it is not part of the
generator, which always gives the complete bed.

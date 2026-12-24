#!/bin/bash
# Everything that the documents and the evidence say of plex_3mm_matched and that was MEASURED on it, once more: one process after the other, about half an hour
# at a load of 6. Run it when the numbers of the preset and the vessels are final:   measure_all.sh > SOMEWHERE.log
# Fields: 3 mm at the fovea with side trees of the eyes 2001 to 2008, 11, 12, 6001, and without them of 12 and 2001 (nets/ on /dev/shm/larger_f/camera). grow.py leaves
# a network that is there alone: remove nets/ first where the vessels changed. common.py and run.sh name the folders.
W=$(dirname "$0"); R="$W/../run.sh wt"; N=/dev/shm/larger_f/camera/nets
E=${EYES:-"2001 2002 2003 2004 2005 2006 2007 2008 11 12 6001"}   # EYES="11 12 2001 6001" measure_all.sh: a rehearsal on four eyes
date -u; mkdir -p $N
$R $W/grow.py $N $(for e in $E; do echo $e:f3:0:0:3; done) 12:f3_without:0:0:3 2001:f3_without:0:0:3
echo "== what_shows: NOT_CLAIMED (presets.py), docs/model.md 13.10 with its two tables and the offsets, CHANGELOG.rst (with --write TREE it writes them there)"
$R $W/what_shows.py --short $(for e in $E; do echo $N/${e}_f3; done)
echo "== no_slab_in_the_pit: docs/model.md 13.10, below its two tables"; $R $W/no_slab_in_the_pit.py $(for e in $E; do echo ${e}_f3; done)
echo "== parts_by_cut: docs/model.md 13.7, What lies between two slabs"; $R $W/parts_by_cut.py 12 2001 6001
echo "== m3_parts: docs/model.md 13.7, What two rows both read"; $R $W/m3_parts.py 12
echo "== m10_middle: docs/model.md 13.10, The dark middle"; $R $W/m10_middle.py plex_3mm,plex_3mm_matched $E
echo "== costs: docs/model.md 13.11, With the looks and the slabs"; for s in "" "looks_max=8" "plex_3mm"; do $R $W/cost_of_a_scan.py $N/12_f3 $s; done
echo "== m1_events: _UNDER_THE_DRIFT (presets.py), docs/model.md 13.10 (a test holds the two together)"; $R $W/m1_events.py 12 12 2001 6001 11
echo "== m1_limit: docs/model.md 13.10"; $R $W/m1_limit.py 4 12 2001 6001 11
echo "== m2_black: docs/model.md 13.7, Bright lines and what the software takes away"; $R $W/m2_black.py 2 plex_3mm,plex_3mm_matched 12 2001 6001
echo "== m6_wander: _OF_THE_DRIFT (presets.py), docs/validation.md 7.1 with its table (a test holds the two together)"; $R $W/m6_wander.py 4 12 2001 6001 11
echo "== m6_rest: docs/validation.md 7.1 (at rest, and a row of the table), the docstring of octa_measures.line_wander"; $R $W/m6_rest.py 4 12_f3 2001_f3 6001_f3 11_f3; $R $W/m6_rest.py 4 12_f3_without 2001_f3_without
echo "== m9_gaps: docs/model.md 13.7 (How often a thin vessel is dark) and 13.10, which name the numbers of the gaps; the shares in an eye are of the vessels"; $R $W/m9_gaps.py 12 2001 6001
echo "== a_whole_command: docs/model.md 13.11, README.rst"; $R $W/a_whole_command.py
date -u

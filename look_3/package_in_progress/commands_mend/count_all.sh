#!/bin/bash
# count_all.sh [NETS] [more arguments of count_the_slabs.py]: builds the networks that the text of docs/model.md, 13.10, names, those that are not there yet (11 fields of 3 mm at the
# fovea and one about the nerve head of eye 12, with the defaults of the tree; about 100 s each and 0.8 GB), and counts what the two slabs hold of them. With --write TREE the numbers go into the
# module, the document and the changelog. The networks are of the numbers with which they were built: take NETS away when a number of the vessels has changed.
H=$(dirname "$(realpath "$0")")
N=${1:-/dev/shm/mend_i/nets}; shift
W=(); F=()
for e in 2001 2002 2003 2004 2005 2006 2007 2008 11 12 6001; do W+=("$e:fovea3mm:0:0:3"); F+=("$N/${e}_fovea3mm"); done
"$H/run.sh" wt "$H/grow_fields.py" "$N" "${W[@]}" 12:disc3mm:4.6980885016376535:0.7719972559992747:3 &&
"$H/run.sh" wt "$H/count_the_slabs.py" --disc "$N/12_disc3mm" "$@" "${F[@]}"

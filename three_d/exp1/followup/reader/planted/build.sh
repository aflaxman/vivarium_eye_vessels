#!/bin/sh
# One copy of the maker's and the harness's code for one planted fault, laid out as the
# experiment is (NAME/three_d/exp1/{volumes,harness,...}; NAME/octa a link to the prototype
# networks' parent), so that every path the code forms from its own place still holds.
# The code and table files are copies; truth, instrument, protocol, the copy of the old
# maker, the cache of a few volumes and the record of PyTorch processes are links.
# Never copied or linked: harness/runs_trial, harness/rules_trial.log, harness/kept_for_the_record.
# Usage: build.sh NAME
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
E=$(cd "$HERE/../../.." && pwd)
SCR=$(cd "$E/../.." && pwd)
M=$HERE/$1
[ -e "$M" ] && { echo "$M exists"; exit 1; }
mkdir -p "$M/three_d/exp1/volumes" "$M/three_d/exp1/harness" "$M/three_d/exp1/gate"
ln -s "$SCR/octa" "$M/octa"
cd "$M/three_d/exp1"
for name in src_octa truth protocol volumes_before_addendum_1 torch_processes.log; do
    ln -s "$E/$name" "$name"
done
cp "$E"/volumes/*.py "$E"/volumes/families.json "$E"/volumes/*.md volumes/
for f in "$E"/harness/*.py "$E"/harness/*.json "$E"/harness/*.sh "$E"/harness/*.md; do
    cp "$f" harness/
done
ln -s "$E/harness/cache_few" harness/cache_few
echo "$M"
# After the runs of 5 December 2026 the link NAME/octa of every copy was taken away again,
# so that no path into the folders of the 2D experiments lies under the experiment. To run
# a copy again: ln -s <scratchpad>/octa NAME/octa

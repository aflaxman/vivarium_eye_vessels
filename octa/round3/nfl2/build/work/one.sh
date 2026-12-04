#!/bin/bash
# one.sh DIR NAME SEED SIDE [arguments of make.py ...]: one network into DIR/NAME with the copy of the prototype $PROTO, skipped when
# it is there; one line for the log. HASHSEED from the environment (default: the seed).
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
D=$1; name=$2; seed=$3; side=$4; shift 4
mkdir -p $D
if [ -f "$D/$name.build.json" ] && { [ -f "$D/${name}_segments.parquet" ] || [ -f "$D/$name.measured" ]; }; then exit 0; fi
HASHSEED=${HASHSEED:-$seed} $B/work/run.sh $B/work/make.py $D/$name $seed $side "$@" --print > $D/$name.out 2> $D/$name.err
echo "$(date -u +%H:%M:%S) $(basename $D) $name exit $? load $(cut -d' ' -f1 /proc/loadavg) $(head -1 $D/$name.out | grep -o '"seconds_make[^,]*,[^,]*,[^,]*')"

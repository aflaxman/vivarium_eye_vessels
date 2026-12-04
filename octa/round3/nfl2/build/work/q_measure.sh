#!/bin/bash
# q_measure.sh TAG KIND [KIND ...]: measurements of the networks under work/nets/TAG with the judges' code (build/jcode, unchanged),
# one process at a time, into work/m/TAG; what is there is skipped. NETS="name name" chooses networks (default: all).
#   wiring  judge B's wiring rows on the field proper (jm_wiring3.py)        saved   the same over what is saved (jm_saved_wiring.py)
#   bed     the second judge's rows of the bed (jm_bed.py)                    ends    ends and walls (jm_ends.py)
#   head    the nerve head (jm_head.py; disc fields)                          through lumens in space (jm_through.py)
#   nasal   judge B's window at (2, 0) and strands (measure_net.py --parts nasal,strands; fields that hold it)
#   basic   judge B's rings and strands at the fovea (measure_net.py --parts basic,strands)
#   flow    judge B's solve with the specification's boundary conditions (flow_solve.py; 3 mm fields at the fovea)
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
tag=$1; shift; D=$B/work/nets/$tag; M=$B/work/m/$tag; mkdir -p $M
names=${NETS:-$(cd $D && ls *.build.json 2>/dev/null | sed 's/.build.json$//')}
run() { out=$1; shift; [ -f "$out" ] && return; MEM_KB=${MEM_KB:-3500000} $B/work/run.sh "$@" > "${out%.json}.out" 2>&1; echo "$(date -u +%H:%M:%S) $tag $(basename $out) exit $? load $(cut -d' ' -f1 /proc/loadavg)"; }
for kind in "$@"; do
  for name in $names; do
    [ -f "$D/${name}_segments.parquet" ] || continue
    case $kind in
      wiring) run $M/wiring_$name.json $B/jcode/jm_wiring3.py $name $D/$name $M/wiring_$name.json;;
      saved) run $M/saved_$name.json $B/jcode/jm_saved_wiring.py $name $D/$name $M/saved_$name.json;;
      bed) case $name in *disc*) ;; *) run $M/bed_$name.json $B/jcode/jm_bed.py $D/$name $M/bed_$name.json;; esac;;
      ends) case $name in *disc*) ;; *) run $M/ends_$name.json $B/jcode/jm_ends.py $D/$name $M/ends_$name.json;; esac;;
      head) case $name in *disc*) run $M/head_$name.json $B/jcode/jm_head.py $D/$name $M/head_$name.json;; esac;;
      through) run $M/through_$name.json $B/jcode/jm_through.py $D/$name $M/through_$name.json;;
      nasal) case $name in *4mm*|*6mm*) run $M/nasal_$name.json $B/jcode/measure_net.py nfl $name $D/$name $M/nasal_$name.json --parts nasal,strands;; esac;;
      basic) case $name in *3mm_fovea*) run $M/basic_$name.json $B/jcode/measure_net.py nfl $name $D/$name $M/basic_$name.json --parts basic,strands;; esac;;
      flow) case $name in *3mm_fovea*) run $M/flow_$name.json $B/jcode/flow_solve.py nfl $name $D/$name $M/flow_$name.json --eye-cache $B/cache;; esac;;
    esac
  done
done
echo "$(date -u +%H:%M:%S) q_measure $tag $* done"

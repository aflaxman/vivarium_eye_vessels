#!/bin/bash
# reach0.sh : the reach measured as the round 3 anatomy judge measured it for v1: a field built with no halo at all (the built box is what is
# saved) against the default build of the same field (halo 1.0 mm); the farthest piece or lumen that differs then lies as far from the edge
# of a built box as the rules reach. Eyes 6001 (the judge's farthest in v1), 6102 (the smallest zone), 6201. One process at a time.
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R; N=networks; O=rules; T=work/tr0
mkdir -p $T
say() { echo "$(date -u +%H:%M:%S) $*"; }
b() { local name=$1 hs=$2; shift 2; [ -f $T/$name.json ] || PYTHONHASHSEED=$hs ./py.sh work/b.py "$@" > $T/$name.build.txt 2>&1 || { say "BUILD FAILED $name"; tail -3 $T/$name.build.txt; }; }
gone() { rm -f $T/$1.json $T/$1_nodes.parquet $T/$1_segments.parquet $T/$1_layers.npz; }
st() { for region in field saved; do
    [ -f "$3_$region.json" ] || ./work/ja.sh same_tissue.py "$1" "$2" "$3_$region.json" --region $region > "$3_$region.out" 2>&1
    echo "$(basename $3) [$region] $(cut -c1-300 "$3_$region.out" | tr '\n' ' ')"
  done; }
b 6001_halo0.0 0 6001 3.0 $T/6001_halo0.0 --halo 0.0; st $T/6001_halo0.0 $N/eye6001_3mm_fovea $O/halo0.0_6001; gone 6001_halo0.0
for s in 6102 6201; do
  b ${s}_f3 0 $s 3.0 $T/${s}_f3
  b ${s}_halo0.0 0 $s 3.0 $T/${s}_halo0.0 --halo 0.0; st $T/${s}_halo0.0 $T/${s}_f3 $O/halo0.0_${s}
  gone ${s}_halo0.0; gone ${s}_f3
done
say "REACH0 DONE"

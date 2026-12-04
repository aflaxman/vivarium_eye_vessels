#!/bin/bash
# Phase C1: the short tests of the rules. (1) the text against the code: three fields that the builder delivered, built
# here by the copy as it is and with the pieces that go decided by my function written from the text (both readings),
# held against the delivered bytes; the prototype's own function with the bound 1.0 against the copy. (2) the same
# bytes from fresh processes with other hash seeds. (3) the reach: smaller halos, a larger halo, and the removal alone
# on graphs cut inside a box built with a halo of 1.5 mm.
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
source "$HERE/env.sh"; source "$HERE/qlib.sh"
D=$W/octa/round3/dead/build/networks
say "C1 begins"
# ---- (1) the text against the code, on the three fields delivered
for spec in "6001 f3 0 0 3.0 eye6001_3mm_fovea" "6002 f3 0 0 3.0 eye6002_3mm_fovea" "6001 f6 0 0 6.0 eye6001_6mm_fovea"; do
  set -- $spec; eye=$1; name=$2; cx=$3; cy=$4; side=$5; given=$6
  stop_asked && exit 0
  HASHSEED=7 one copy proto_m $eye $name --centre $cx $cy --side $side --check-text
  cols delivered_vs_copy_e${eye}_$name $D/$given $J/nets/c/copy_e${eye}_$name
  one textedge proto_m $eye $name --centre $cx $cy --side $side --rule edge
  cols delivered_vs_textedge_e${eye}_$name $D/$given $J/nets/c/textedge_e${eye}_$name
  dropc textedge_e${eye}_$name
  one textalone proto_m $eye $name --centre $cx $cy --side $side --rule alone
  cols delivered_vs_textalone_e${eye}_$name $D/$given $J/nets/c/textalone_e${eye}_$name
  dropc textalone_e${eye}_$name
  one p10 proto_0 $eye $name --centre $cx $cy --side $side --probe nobed0 --params '{"prune_reach": 1.0}'
  cols copy_vs_prototype_bound1_e${eye}_$name $J/nets/c/copy_e${eye}_$name $J/nets/c/p10_e${eye}_$name
  dropc p10_e${eye}_$name
  one orderalone proto_m $eye $name --centre $cx $cy --side $side --params '{"dead_wide": "leave"}'
  one probe05 proto_0 $eye $name --centre $cx $cy --side $side --probe nobed0
  cols copy_leave_vs_prototype_probe_e${eye}_$name $J/nets/c/orderalone_e${eye}_$name $J/nets/c/probe05_e${eye}_$name
  dropc orderalone_e${eye}_$name; dropc probe05_e${eye}_$name
  dropc copy_e${eye}_$name
done
# the copy with its two switches back against the prototype as delivered (one field)
one switched proto_m 6002 f3 --centre 0 0 --side 3.0 --params '{"bed0": "before", "dead_wide": "leave"}'
one asis0 proto_0 6002 f3 --centre 0 0 --side 3.0
cols copy_switched_back_vs_prototype_e6002_f3 $J/nets/c/switched_e6002_f3 $J/nets/c/asis0_e6002_f3
dropc switched_e6002_f3; dropc asis0_e6002_f3
say "C1 part 1 done"
# ---- (2) the same bytes, fresh processes, hash seeds 1 and 4242 (the queues of phases A and B run with 0)
for spec in "6803 m4 0.5 0 4.0" "6801 m4 0.5 0 4.0" "6701 f3 0 0 3.0" "6921 f3 0 0 3.0" "6702 f6 0 0 6.0"; do
  set -- $spec; eye=$1; name=$2; cx=$3; cy=$4; side=$5
  stop_asked && exit 0
  HASHSEED=1 one h1 proto_m $eye $name --centre $cx $cy --side $side
  HASHSEED=4242 one h4242 proto_m $eye $name --centre $cx $cy --side $side
  cols bytes_e${eye}_$name $J/nets/c/h1_e${eye}_$name $J/nets/c/h4242_e${eye}_$name
  dropc h4242_e${eye}_$name
done
HASHSEED=1 one h1 proto_m 6802 d45 --at-disc --side 4.5
HASHSEED=4242 one h4242 proto_m 6802 d45 --at-disc --side 4.5
cols bytes_e6802_d45 $J/nets/c/h1_e6802_d45 $J/nets/c/h4242_e6802_d45
dropc h4242_e6802_d45; dropc h1_e6802_d45
say "C1 part 2 done"
# ---- (3) the reach. The fields h1_* of part 2 are the default builds (halo 1.0 mm).
for spec in "6803 m4 0.5 0 4.0" "6801 m4 0.5 0 4.0" "6701 f3 0 0 3.0" "6921 f3 0 0 3.0"; do
  set -- $spec; eye=$1; name=$2; cx=$3; cy=$4; side=$5
  for halo in 0.6 0.8 1.5; do
    stop_asked && exit 0
    extra=""
    [ "$halo" = "1.5" ] && extra='--params {"prune_check_shrink":[0.3,0.5,0.7,0.9,1.1]}'
    one halo$halo proto_m $eye $name --centre $cx $cy --side $side --halo $halo $extra
    st halo${halo}_e${eye}_$name $J/nets/c/halo${halo}_e${eye}_$name $J/nets/c/h1_e${eye}_$name
    dropc halo${halo}_e${eye}_$name
  done
done
say "C1 part 3 done"

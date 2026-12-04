#!/bin/bash
# item 7: what rule 2.2 asks (the second judge's code, the prototype's layer model and the package's) and PROBES of the walls
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
export PROTO=$B/work/steps/proto_final2
mkdir -p work/m/expect
[ -f work/m/expect/prototype.json ] || MEM_KB=3500000 ./work/run.sh jcode/jm_expect.py work/m/expect/prototype.json 6001 6002 6003 6004 6005 6006 6007 6008 > work/m/expect/prototype.out 2>&1
echo "$(date -u +%H:%M:%S) expect prototype exit $?"
for v in 12 15; do
  EYES="6001 6002 6005" FIELDS=f3 ./work/q_dev.sh p2_walls$v "{\"walls_from_um\": $v}"
  rm -f work/nets/p2_walls$v/*.parquet work/nets/p2_walls$v/*.npz
done
echo "$(date -u +%H:%M:%S) q_amount done"

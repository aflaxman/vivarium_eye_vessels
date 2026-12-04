#!/bin/bash
# One variant of the design on one eye: build, the harness's quick table, network and flow rows; the network is deleted unless KEEP=1.
#   work/variant.sh NAME SEED [--set name=value ...]
# Results: work/out/NAME.json, .md (quick) and work/out/NAME_flow.json, .md (network and flow, no pictures). Resumable: a result that exists is not made again.
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
D=$O/macula/dissolve
H=$O/macula/harness
name=$1; seed=$2; shift 2
cd $D
mkdir -p work/out work/nets
if [ -f work/out/$name.json ] && [ -f work/out/${name}_flow.json ]; then echo "$(date -u +%H:%M:%S) $name: done before"; exit 0; fi
echo "$(date -u +%H:%M:%S) $name: build ($*)"
./py.sh proto/build.py $seed 0 0 3 work/nets/$name "$@" > work/out/$name.build.log 2>&1 || { echo "$name: build failed"; tail -5 work/out/$name.build.log; exit 1; }
echo "$(date -u +%H:%M:%S) $name: quick"
(cd $H && ./py.sh measure.py $D/work/nets/$name --quick --name $name --out $D/work/out ${PICS:+--keep-pictures}) > work/out/$name.quick.log 2>&1 || { echo "$name: quick failed"; tail -5 work/out/$name.quick.log; }
echo "$(date -u +%H:%M:%S) $name: flow"
(cd $H && ./py.sh measure.py $D/work/nets/$name --no-pictures --name ${name}_flow --out $D/work/out) > work/out/$name.flow.log 2>&1 || { echo "$name: flow failed"; tail -5 work/out/$name.flow.log; }
cp work/nets/$name.build.json work/out/$name.build.json 2>/dev/null
if [ -z "$KEEP" ]; then rm -f work/nets/${name}_nodes.parquet work/nets/${name}_segments.parquet work/nets/${name}.json work/nets/${name}_layers.npz work/nets/${name}.build.json; fi
echo "$(date -u +%H:%M:%S) $name: done"

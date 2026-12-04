#!/bin/bash
# A variant measured without pictures: build, the harness's network and flow rows (about half a minute).
#   work/flowonly.sh NAME SEED [--set ...] [--bed ...]     -> work/out/NAME_flow.json
O=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa
D=$O/macula/dissolve; H=$O/macula/harness
name=$1; seed=$2; shift 2
cd $D; mkdir -p work/out work/nets
[ -f work/out/${name}_flow.json ] && { echo "$name: done before"; exit 0; }
./py.sh proto/build.py $seed 0 0 3 work/nets/$name "$@" > work/out/$name.build.log 2>&1 || { echo "$name: build failed"; tail -5 work/out/$name.build.log; exit 1; }
(cd $H && ./py.sh measure.py $D/work/nets/$name --no-pictures --name ${name}_flow --out $D/work/out) > work/out/$name.flow.log 2>&1 || { echo "$name: flow failed"; tail -5 work/out/$name.flow.log; }
cp work/nets/$name.build.json work/out/$name.build.json 2>/dev/null
[ -z "$KEEP" ] && rm -f work/nets/${name}_nodes.parquet work/nets/${name}_segments.parquet work/nets/${name}.json work/nets/${name}_layers.npz work/nets/${name}.build.json
echo "$(date -u +%H:%M:%S) $name: done"

#!/bin/bash
# finish_b.sh : after the second queue (SUF=_b): the first delivery (superficial bed with the longer strands) is moved to variant_longer_strands/,
# the second set of folders takes the delivered names, and what follows a queue is run: the delivered prototype against the delivered bytes, flow=True,
# the ring directions, the looks, the note of 14:21, the judge's table, measured.json. Nothing is deleted.
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R || exit 1
V=variant_longer_strands
if [ ! -d $V ]; then
  mkdir -p $V/sheets
  mv networks $V/networks; mv rules $V/rules; mv measured $V/measured; mv measured.json $V/measured.json
  mv judge/work/m/combined $V/judge_m_combined; mv judge/work/flow/combined_6001_fovea3.json $V/flow_combined_6001_fovea3.json; mv judge/work/flow/combined_6001_fovea3.out $V/flow_combined_6001_fovea3.out
  mv sheets/look2_lines_eye6001.png sheets/look3_rendered_eyes_6001_6002.png sheets/look4_probe_eye6001_triton.png $V/sheets/
  cp work/beds_with_longer_strands.py $V/beds_py_of_this_variant.py; cp work/final.out $V/final_queue.out; cp work/final_networks.out $V/final_networks.out
  mv networks_b networks; mv rules_b rules; mv measured_b measured; mv judge/work/m_b/combined judge/work/m/combined; mv judge/work/flow_b/combined_6001_fovea3.json judge/work/flow/; mv judge/work/flow_b/combined_6001_fovea3.out judge/work/flow/
  echo "$(date -u +%H:%M:%S) folders swapped"
fi
mkdir -p work/ty
PYTHONHASHSEED=11 ./py.sh work/b.py 6001 3.0 work/ty/6001_again > work/ty/6001_again.build.txt 2>&1
echo "prototype as delivered against the delivered files of eye 6001 (md5 of segments, nodes; hash seed 11 against 0): $(md5sum < work/ty/6001_again_segments.parquet | cut -c1-32) $(md5sum < networks/eye6001_3mm_fovea_segments.parquet | cut -c1-32) | $(md5sum < work/ty/6001_again_nodes.parquet | cut -c1-32) $(md5sum < networks/eye6001_3mm_fovea_nodes.parquet | cut -c1-32)" | tee rules/delivered_again_6001.txt
PYTHONHASHSEED=5 ./py.sh -c "
import assemble as A, json, time, resource
import numpy as np
t=time.time(); r=A.make(6001,(0.0,0.0),3.0,0.4,prefix='work/ty/6001_flow',flow=True)
s=r['segments']; print(json.dumps(dict(seconds=round(time.time()-t,1), peak_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024), pieces=len(s), with_flow=int(np.isfinite(s['flow']).sum()), unsolved_units=len(r['meta']['unsolved_units']), flow_seconds=r['meta']['seconds']['flow'])))
" 2>&1 | tail -1 | tee rules/flowtrue_6001.txt
./work/st.sh work/ty/6001_flow networks/eye6001_3mm_fovea rules/flowtrue_6001
./py.sh work/ringdir_final.py > measured/ringdir.out 2>&1; tail -1 measured/ringdir.out | cut -c1-500
./py.sh measure/sheet_lines.py networks/eye6001_3mm_fovea sheets/look2_lines_eye6001.png 2>&1 | tail -1
./py.sh work/look.py sheets/look3_rendered_eyes_6001_6002.png measured/deep_centres.json networks/eye6001_3mm_fovea networks/eye6002_3mm_fovea > work/look3_b.out 2>&1; tail -2 work/look3_b.out | cut -c1-300
./py.sh work/probe.py $R/work/probe/eye6001 > work/probe_b.out 2>&1; tail -3 work/probe_b.out | cut -c1-200
./py.sh work/probe_look.py > work/probe_look_b.out 2>&1; tail -2 work/probe_look_b.out | cut -c1-300
./work/collect.sh
./py.sh work/write_measured.py > measured/verdicts.txt 2>&1; cat measured/verdicts.txt
./py.sh work/design_tables.py > work/design_tables.md 2>&1
echo "$(date -u +%H:%M:%S) FINISH_DONE"

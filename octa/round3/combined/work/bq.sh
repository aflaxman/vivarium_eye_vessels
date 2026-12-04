#!/bin/bash
# bq.sh SEED NAME PARTS [SIDE CX CY] : build a field into work/r and measure it with the judge's code (copy under round3/judging/anatomy_a/code is the same as judge/code but for env)
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
SIDE=${4:-3.0}; CX=${5:-0.0}; CY=${6:-0.0}
./py.sh work/b.py $1 $SIDE work/r/$2 $CX $CY > work/r/$2.build.txt 2>&1 || { tail -5 work/r/$2.build.txt; exit 1; }
/opt/vev/bin/python -c "
import json; d=json.loads(open('work/r/$2.build.txt').read().strip().splitlines()[-1]); s=d['stats']; w=s['wiring']
print('BUILD', d['seconds'], 's', d['peak_mb'], 'MB', d['segments'], 'pieces | mm svp/icp/dcp', [round(s[k]['length_mm']) for k in ('svp','icp','dcp')], '| unfused', [s[k]['unfused'] for k in ('svp','icp','dcp')], 'of sprouts', [s[k]['sprouts'] for k in ('svp','icp','dcp')], '| left the plane', [s[k]['left_the_plane'] for k in ('svp','icp')])
print('   wiring:', {k: (round(v,4) if isinstance(v,float) else v) for k,v in w.items() if k not in ('by_bed_mm',)})
"
if [ -n "$3" ] && [ "$3" != none ]; then ./work/m.sh work/r/$2 work/r/$2.m.json $3 > work/r/$2.m.log 2>&1 || tail -3 work/r/$2.m.log; fi

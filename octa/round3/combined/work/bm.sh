#!/bin/bash
# bm.sh SEED NAME PARTS : build a 3 mm field and measure it with the judge's code; short output
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
./py.sh work/b.py $1 3.0 work/n/$2 > work/n/$2.build.txt 2>&1 || { tail -5 work/n/$2.build.txt; exit 1; }
/opt/vev/bin/python -c "
import json; d=json.loads(open('work/n/$2.build.txt').read().strip().splitlines()[-1]); s=d['stats']; w=s['wiring']
print('BUILD', d['seconds'], 's', d['peak_mb'], 'MB', d['segments'], 'pieces | mm svp/icp/icq/dcp', [round(s[k]['length_mm']) for k in ('svp','icp','icq','dcp')], '| left the plane', [s[k]['left_the_plane'] for k in ('svp','icp','icq')], '| barred', s['svp']['barred'], '| icp links', s.get('icp_links'))
print('   tips', w['tips'], 'bare', w['tips_bare'], 'tied', w['tips_tied'], 'left', w['tips_left_bare'], '| pruned vessels', w['vessels_on_no_way_taken_out'], round(w['their_length_mm'],1), 'mm, share', round(w['share_of_the_length_not_drawn'],4), '| from what is saved mm', round(w.get('taken_out_of_what_is_saved_mm',0),2), 'widest part there', round(w.get('widest_such_part_mm_across',0),2), '| smaller box decides otherwise:', w.get('what_is_saved_decided_otherwise_with_a_box_smaller_by_mm'), '| s', w.get('seconds'))
"
./work/m.sh work/n/$2 work/n/$2.m.json $3 > work/n/$2.m.log 2>&1 || tail -3 work/n/$2.m.log
./py.sh work/show.py work/n/$2.m.json

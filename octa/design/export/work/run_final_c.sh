#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
P=/opt/vev/bin/python
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/summarise.py real_part0.json real_part1.json --out real_summary.json > summarise.log 2>&1
for p in angiovue_3mm triton_3mm plex_3mm; do $P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py $p render_$p.json 4 2 >> final_c.log 2>&1; done
for p in angiovue_6mm triton_6mm; do $P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py $p render_$p.json 4 2 >> final_c.log 2>&1; done
echo done > final_c_done.txt

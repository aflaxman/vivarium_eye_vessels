#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
P=/opt/vev/bin/python
for p in angiovue_3mm triton_3mm plex_3mm; do $P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py $p render_$p.json 4 2 >> final_d.log 2>&1; done
echo done > final_d_done.txt

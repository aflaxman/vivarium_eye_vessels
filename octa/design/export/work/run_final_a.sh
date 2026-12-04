#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
P=/opt/vev/bin/python
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py angiovue_3mm render_angiovue_3mm.json 4 30 > final_a.log 2>&1
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py triton_3mm render_triton_3mm.json 4 30 >> final_a.log 2>&1
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_lines_render.py angiovue_3mm lines_angiovue_3mm.json 30 >> final_a.log 2>&1
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_lines_render.py triton_3mm lines_triton_3mm.json 30 >> final_a.log 2>&1
echo done > final_a_done.txt

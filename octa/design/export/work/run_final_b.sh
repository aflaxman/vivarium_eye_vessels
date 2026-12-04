#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
P=/opt/vev/bin/python
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py angiovue_6mm render_angiovue_6mm.json 4 20 > final_b.log 2>&1
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py triton_6mm render_triton_6mm.json 4 20 >> final_b.log 2>&1
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_lines_render.py angiovue_6mm lines_angiovue_6mm.json 20 >> final_b.log 2>&1
$P -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_lines_render.py triton_6mm lines_triton_6mm.json 20 >> final_b.log 2>&1
echo done > final_b_done.txt

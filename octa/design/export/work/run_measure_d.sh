#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
/opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py triton_3mm render_triton_3mm.json 4 30 > measure_d.log 2>&1
/opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py triton_6mm render_triton_6mm.json 4 20 >> measure_d.log 2>&1
echo done > measure_done_d.txt

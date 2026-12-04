#!/bin/bash
P="/opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_render.py"
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
$P angiovue_6mm render_angiovue_6mm.json 4 20 > measure_b.log 2>&1
$P triton_6mm render_triton_6mm.json 4 20 >> measure_b.log 2>&1
$P plex_6mm render_plex_6mm.json 4 20 >> measure_b.log 2>&1
echo done > measure_done_b.txt

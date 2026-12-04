#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
for p in angiovue_3mm triton_3mm plex_3mm; do /opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_lines_render.py $p lines_$p.json 30 >> lines.log 2>&1; done
for p in angiovue_6mm triton_6mm plex_6mm; do /opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/measure_lines_render.py $p lines_$p.json 20 >> lines.log 2>&1; done
echo done > lines_done.txt

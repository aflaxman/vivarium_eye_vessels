#!/bin/bash
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
: > timing.jsonl
for p in angiovue_3mm triton_3mm plex_3mm angiovue_6mm triton_6mm plex_6mm; do /opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/timing.py $p 2>/dev/null | tail -n 1 >> timing.jsonl; done
echo done > timing_done.txt

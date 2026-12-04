#!/bin/bash
P="/opt/vev/bin/python -I -B /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/proto/fit_levels.py"
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/export/work
$P angiovue_3mm --rounds 5 --save angiovue_3mm > fit_angiovue_3mm.log 2>&1
$P triton_3mm --rounds 5 --save triton_3mm > fit_triton_3mm.log 2>&1
$P plex_3mm --rounds 5 --save plex_3mm > fit_plex_3mm.log 2>&1
$P angiovue_6mm --rounds 5 --save angiovue_6mm > fit_angiovue_6mm.log 2>&1
$P triton_6mm --rounds 5 --save triton_6mm > fit_triton_6mm.log 2>&1
$P plex_6mm --rounds 5 --save plex_6mm > fit_plex_6mm.log 2>&1
echo done > fits_done.txt

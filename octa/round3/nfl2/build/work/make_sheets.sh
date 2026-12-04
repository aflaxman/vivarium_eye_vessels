#!/bin/bash
# The sheets of the stage. A sheet named for_the_owner_* holds simulated panels only; one named with_real_* holds real scans too
# (OCTAGON healthy eyes on the Triton, AROMA scans graded Good on the PLEX Elite; no ROSE picture is opened). pictures/look_sheet.py
# refuses a name that does not say which.
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
S=$B/sheets; mkdir -p $S
cd $B/pictures
sheet() { PYTHONPATH=$B/pictures flock $B/work/.lock nice -n 15 /opt/vev/bin/python look_sheet.py "$@" 2>&1 | tail -1 | sed "s#$B/##"; }
COLS=(--cols "round1=before: round 1's bed" "first=after the first rebuild" "mended=now: the mended bed")
for device in triton_3mm plex_3mm; do
  for group in 6001,6002,6003,6004 6005,6006,6007,6008; do
    name=eyes_${group:0:4}_to_${group: -4}
    sheet $S/for_the_owner_superficial_${device}_${name}_nasal_edge_enlarged.png $device --eyes $group --crop 0.45 1.45 -0.5 0.5 "${COLS[@]}"
    sheet $S/for_the_owner_superficial_${device}_${name}_whole.png $device --eyes $group "${COLS[@]}"
  done
  sheet $S/with_real_superficial_${device}_eyes_6001_to_6004_nasal_edge_enlarged.png $device --eyes 6001,6002,6003,6004 --crop 0.45 1.45 -0.5 0.5 --real "${COLS[@]}"
done
sheet $S/with_real_triton_3mm_densest_corner_enlarged.png triton_3mm --eyes 6001,6002 --crop 0.85 1.45 -0.1 0.5 --real "${COLS[@]}"
sheet $S/for_the_owner_triton_3mm_densest_corner_enlarged.png triton_3mm --eyes 6001,6002,6005,6006 --crop 0.85 1.45 -0.1 0.5 "${COLS[@]}"
sheet $S/with_real_probes_of_the_wander_triton_3mm_eye_6001.png triton_3mm --eyes 6001 --crop 0.85 1.45 -0.1 0.5 --real --cols "L_base=mended bed, straight courses" "L_a6=wander 6 um" "L_a12=wander 12 um" "mended=now: the mended bed (wander 12 um, joins moved)"

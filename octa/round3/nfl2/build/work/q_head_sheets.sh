#!/bin/bash
# drawings of the networks about the nerve head (simulated only): for_the_owner_nerve_head_*
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
S=$B/sheets; mkdir -p $S
draw() { MEM_KB=4500000 $B/work/run.sh $B/work/look.py "$@" > /dev/null 2>&1; echo "$(date -u +%H:%M:%S) $(basename $2) exit $?"; }
draw $B/networks/eye6001_4p5mm_disc $S/for_the_owner_nerve_head_eye6001_now.png 4.379850336481855 0.5168442525091866 1.15 --title "eye 6001, nerve head, now: the mended bed (black), its ties to drawn vessels (red arterial, dark red venous), links (blue)"
draw /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build/networks/eye6001_4p5mm_disc $S/for_the_owner_nerve_head_eye6001_after_the_first_rebuild.png 4.379850336481855 0.5168442525091866 1.15 --title "eye 6001, nerve head, after the first rebuild"
draw $B/networks/eye6002_4p5mm_disc $S/for_the_owner_nerve_head_eye6002_now.png 4.583872236645949 0.6728996794113589 1.15 --title "eye 6002, nerve head, now"
draw $B/networks/eye6003_4p5mm_disc $S/for_the_owner_nerve_head_eye6003_now.png 4.499662133820238 0.1583319890965607 1.15 --title "eye 6003, nerve head, now"
draw $B/networks/eye6004_4p5mm_disc $S/for_the_owner_nerve_head_eye6004_now.png 5.151671635863851 1.02 1.15 --title "eye 6004, nerve head, now"
draw $B/networks/eye6002_4p5mm_disc $S/for_the_owner_nerve_head_eye6002_now_enlarged.png 5.05 0.95 0.40 --title "eye 6002, a part of the nerve head enlarged, now"
draw $B/networks/eye6001_4p5mm_disc $S/for_the_owner_nerve_head_eye6001_now_enlarged.png 4.85 0.80 0.40 --title "eye 6001, a part of the nerve head enlarged, now"
draw /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/build/networks/eye6001_4p5mm_disc $S/for_the_owner_nerve_head_eye6001_after_the_first_rebuild_enlarged.png 4.85 0.80 0.40 --title "eye 6001, the same part after the first rebuild"
echo "$(date -u +%H:%M:%S) q_head_sheets done"

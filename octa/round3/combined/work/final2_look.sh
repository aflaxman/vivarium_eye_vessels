#!/bin/bash
# final2_look.sh : the pictures of what is delivered (after final2.sh): eyes 6001 to 6004 through octa/round3/render_v1, the measures on pictures, the sheets
R=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/combined
cd $R
say() { echo "$(date -u +%H:%M:%S) $*"; }
./py.sh work/lookr.py render final networks/eye6001_3mm_fovea networks/eye6002_3mm_fovea networks/eye6003_3mm_fovea networks/eye6004_3mm_fovea
./py.sh work/lookr.py measure final
./py.sh work/lookr.py sheet sheets/look_final_triton_eyes6001_to_6004.png triton_3mm final --eyes 6001,6002,6003,6004
./py.sh work/lookr.py sheet sheets/look_final_plex_eyes6001_to_6004.png plex_3mm final --eyes 6001,6002,6003,6004
./py.sh work/lookr.py sheet sheets/v1_and_now_eye6001_triton.png triton_3mm v1 final --eyes 6001
./py.sh work/lookr.py sheet sheets/v1_and_now_eye6001_plex.png plex_3mm v1 final --eyes 6001
./py.sh work/lines_sheet.py sheets/v1_and_now_eye6001_beds_as_drawings_beside_tracings.png "v1=v1/networks_eye6001/eye6001_3mm_fovea" "now=networks/eye6001_3mm_fovea" "now, eye 6002=networks/eye6002_3mm_fovea"
say "FINAL2 LOOK DONE"

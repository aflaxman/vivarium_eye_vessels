#!/bin/bash
# The pictures of the delivered networks: render_v1 (unchanged), Triton and PLEX Elite, two acquisitions; judge B's picture measures.
# "mended": the networks of build/networks (eyes 6001 to 6008); "round1" and "first": the delivered networks of round 1's bed
# and of the first rebuild for eyes 6005 to 6008 (read through links; eyes 6001 to 6004 were rendered by the second judge).
B=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl2/build
cd $B
while pgrep -f "q_final.sh nets" > /dev/null && [ ! -f networks/eye6005_6mm_fovea.of_this_freeze ]; do sleep 10; done
MEM_KB=6000000 ./work/run.sh pictures/render_queue.py mended 6001 6002 6003 6004 >> work/q_pictures_render.log 2>&1
echo "$(date -u +%H:%M:%S) mended 6001 to 6004 rendered exit $?"
(cd pictures && MEM_KB=6000000 PYTHONPATH=$B/pictures $B/work/run.sh pic_measure.py rendered >> $B/work/pic_measure.log 2>&1)
echo "$(date -u +%H:%M:%S) measured exit $?"
MEM_KB=6000000 ./work/run.sh pictures/render_queue.py mended 6005 6006 6007 6008 >> work/q_pictures_render.log 2>&1
for d in round1 first; do MEM_KB=6000000 ./work/run.sh pictures/render_queue.py $d 6005 6006 6007 6008 >> work/q_pictures_render.log 2>&1; echo "$(date -u +%H:%M:%S) $d rendered exit $?"; done
(cd pictures && MEM_KB=6000000 PYTHONPATH=$B/pictures $B/work/run.sh pic_measure.py rendered >> $B/work/pic_measure.log 2>&1)
echo "$(date -u +%H:%M:%S) q_pictures done"

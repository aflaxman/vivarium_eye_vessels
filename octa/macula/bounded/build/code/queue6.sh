#!/bin/bash
# Queue 6 (one process at a time, in this order): the sheets; the choices of the development eyes as a file;
# the territories; then queue 7 (reports), the OCTA step, queue 8 (two processes).
cd /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build
./py.sh code/draw.py 0 2001 2007 2011 2004 107 103 6001 6008 --variants U,S,Bm,B0,Bs --looking > work/logs/draw.log 2>&1
./py.sh code/draw.py 2001 2004 --variants U,S,Bm,Bs --pole >> work/logs/draw.log 2>&1
echo "sheets $(date -u +%H:%M:%S)"
./py.sh code/summary.py dev U S S0 Bm1 Bm2 B01 B02 Xm2_s10 Xm2_s20 Xm2_s30 Xm2_s50 X02_s10 X02_s20 X02_s30 X02_s50 Y_g3 Y_q10 Y_g3q10 Y_r120 Y_g6_b1 > tables/dev_choices.txt 2>&1
rm -f work/territories.json; ./py.sh code/territories.py 6001 6002 6003 6004 6005 6006 6007 6008 > work/logs/territories.log 2>&1
./code/queue7.sh
echo "reports $(date -u +%H:%M:%S)"
./code/octa_step.sh "6001 2001 6002 101" U S Bs Bm
echo "octa $(date -u +%H:%M:%S)"
./code/queue8.sh
./py.sh code/two_processes.py > work/logs/two_processes.log 2>&1
echo "two processes $(date -u +%H:%M:%S)"

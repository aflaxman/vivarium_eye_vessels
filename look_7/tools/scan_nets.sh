#!/bin/bash
# scan_nets.sh DIR OUT EYES SCANS NAME... : scans of the networks DIR/NAME/pk_EYE.pkl by the camera of plex_3mm_export -> OUT/NAME/pk_EYE_SCAN{,_deep}.png
D=$1; O=$2; E=$3; N=$4; shift 4; cd SCRATCH; mkdir -p $O
for v in "$@"; do TREE=${TREE:-$PWD/wt} OMP_NUM_THREADS=1 JOBS=${JOBS:-3} setsid -w /opt/vev/bin/python -B tools_real/drawn_random.py ${PRESET:-plex_3mm_export} "$D/$v/pk_*.pkl" $O $E $N $v=$CAMERA > $O/log_$v.txt 2>&1 || { echo $v FAILED; tail -n 3 $O/log_$v.txt; }; done

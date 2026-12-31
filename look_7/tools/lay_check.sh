#!/bin/bash
# lay_check.sh TAG EYES SCANS NAME ... : scans the networks /dev/shm/d/lay/NAME/pk_EYE.pkl with the camera of the package (random settings, no blink), measures the lines and prints the table; files under /dev/shm/d/lay/m_TAG
cd SCRATCH; export OMP_NUM_THREADS=1; T=/dev/shm/d/lay/m_$1; EYES=$2; N=$3; shift 3; mkdir -p $T
for v in "$@"; do TREE=$PWD/wt JOBS=${JOBS:-4} setsid -w /opt/vev/bin/python -B tools_real/drawn_random.py plex_3mm_export "/dev/shm/d/lay/$v/pk_*.pkl" $T/scan $EYES $N $v= > /dev/null 2> $T/err_$v.txt || tail -n 3 $T/err_$v.txt; done
A=""; for v in "$@"; do A="$A $v=$T/scan/$v/pk_*_deep.png"; done
JOBS=${JOBS:-4} setsid -w /opt/vml/bin/python -B tools_real/shape.py $T/shape.json $A > $T/shape.log 2>&1; JOBS=${JOBS:-4} setsid -w /opt/vml/bin/python -B tools_real/stars.py $T/stars.json $A > $T/stars.log 2>&1
/opt/vml/bin/python -B tools_real/lay_table.py $T/shape.json $T/stars.json | tee $T/table.txt

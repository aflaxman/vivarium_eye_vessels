#!/bin/sh
# The numbers of the second pass (addendum 1 of the protocol), as they were made on
# 5 December 2026: C1 to C4 on made volumes of the eyes 6001 to 6006, the corners of the
# new ranges, and time, memory and digests of a scan from two processes a family.
# One process at a time, two threads, nice 15; the test eyes are never opened.
#
# Usage: ./run_second_pass.sh [three_eyes] [eye_6006] [corners] [measure]   (default: all)
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
EXP=$(dirname "$HERE")
OUT=$HERE/numbers_addendum_1
mkdir -p "$OUT"
export OMP_NUM_THREADS=2 PYTHONPATH="$EXP/src_octa/src"
cd "$HERE" || exit 1

run() {  # run SECONDS NAME SCRIPT ARGUMENTS...
    limit=$1; name=$2; shift 2
    ( ulimit -v 6000000; timeout "$limit" nice -n 15 /opt/vev/bin/python -B "$@" ) > "$OUT/$name.log" 2>&1
    echo "exit $?" >> "$OUT/$name.log"
    date -u >> "$OUT/$name.log"
}

parts=${*:-three_eyes eye_6006 corners measure}
for part in $parts; do
    case $part in
    three_eyes)
        run 1700 checks_eyes_6001_6003_6005_q0_q1 run_checks.py \
            "$OUT/checks_eyes_6001_6003_6005_q0_q1.json" 6001,6003,6005 0,1 ;;
    eye_6006)
        run 1700 checks_eye_6006_q0_to_q5 run_checks.py \
            "$OUT/checks_eye_6006_q0_to_q5.json" 6006 0,1,2,3,4,5 ;;
    corners)
        run 900 corners_eye6001_q0 corners.py "$OUT/corners_eye6001_q0.json" 6001 0 ;;
    measure)
        : > "$OUT/measure_eye6001.jsonl"
        for turn in 1 2; do
            for family in as_built fixed random held random_notail; do
                ( ulimit -v 6000000; timeout 300 nice -n 15 /opt/vev/bin/python -B \
                    measure.py eye6001_3mm_fovea "$family" 0,1 ) \
                    >> "$OUT/measure_eye6001.jsonl" 2>> "$OUT/measure_eye6001.err"
            done
        done
        date -u >> "$OUT/measure_eye6001.err" ;;
    esac
done

#!/bin/bash
# task 4: the whole pattern again on the shaping eyes with the mended copy as frozen; eyes 6001 to 6004 keep their 3 mm and 6 mm networks (task 6)
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
for s in 6001 6002 6003 6004; do $B/code/full_eye.sh $s $B/networks; done
for s in 6911 6904 6906 6912 6005 6006 6007 6008 6901 6902 6903 6905 6907 6908 6909 6910 6913 6914 6915 6916; do $B/code/full_eye.sh $s; done
echo "$(date -u +%H:%M:%S) full queue done" >> $B/work/full.log
